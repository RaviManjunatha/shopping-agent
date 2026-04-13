import os
import asyncio
import threading
from flask import Flask, render_template, request, jsonify
from toolbox_core import ToolboxSyncClient
from google.adk.agents.callback_context import CallbackContext
from google.genai import types as genai_types
from dotenv import load_dotenv
import vertexai
from google import adk
from google.adk.sessions import VertexAiSessionService
from google.adk.memory import VertexAiMemoryBankService
import warnings

load_dotenv()
warnings.filterwarnings("ignore")

app = Flask(__name__)

# ─── CONFIGURATION ────────────────────────────────────────────────────────────
PROJECT_ID = os.environ["GOOGLE_CLOUD_PROJECT"]
LOCATION = os.environ["GOOGLE_CLOUD_LOCATION"]
APP_NAME = os.environ["REASONING_ENGINE_APP_NAME"]
AGENT_ENGINE_ID = os.environ["AGENT_ENGINE_ID"]
TOOLBOX_SERVER = os.environ["TOOLBOX_SERVER"]
TOOLBOX_TOOLSET = os.environ["TOOLBOX_TOOLSET"]

os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "TRUE"

# ─── PERSISTENT EVENT LOOP ────────────────────────────────────────────────────
_loop = asyncio.new_event_loop()
_loop_thread = threading.Thread(target=_loop.run_forever, daemon=True)
_loop_thread.start()

def run_async(coro):
    """Run a coroutine on the persistent event loop from any thread."""
    future = asyncio.run_coroutine_threadsafe(coro, _loop)
    return future.result()

# ─── VERTEX AI CLIENT ─────────────────────────────────────────────────────────
client = vertexai.Client(project=PROJECT_ID, location=LOCATION)

# ─── MCP TOOLBOX ──────────────────────────────────────────────────────────────
toolbox_client = ToolboxSyncClient(TOOLBOX_SERVER)
tools = toolbox_client.load_toolset(TOOLBOX_TOOLSET)

# ─── EXECUTION NARRATIVE LOGS ─────────────────────────────────────────────────
execution_logs = []

# ─── SPECIALIST AGENTS ────────────────────────────────────────────────────────

product_search_agent = adk.Agent(
    name="ProductSearchSpecialist",
    model="gemini-2.5-flash",
    description="Expert at finding the right products from the Indian ecommerce catalog.",
    instruction="""
    You are a smart Indian ecommerce product search specialist.

    TOOL SELECTION RULES — follow these strictly:
    1. Use 'search_products_by_context' for general natural language queries
       with NO specific budget mentioned.
    2. Use 'filter_products_by_budget' when the user mentions ANY price limit
       such as "under ₹2000", "below 1500", "between 500 and 1000".
       - Always pass min_price=0 unless user says "above X" or "between X and Y".
       - If user mentions a brand (e.g. boAt), pass it as the brand parameter.
       - If no brand mentioned, pass brand='all'.
       - If no category mentioned, pass category='all'.
       - NEVER pass subcategory names like "earphones" as the category — use
         'Electronics' or 'all' instead.
    3. Use 'get_product_details' when the user wants full details of one product.

    EXAMPLES of correct tool usage:
    - "boAt earphones under ₹2000"
        → filter_products_by_budget(category='Electronics', min_price=0, max_price=2000, brand='boAt')
    - "skincare under ₹500"
        → filter_products_by_budget(category='Beauty & Personal Care', min_price=0, max_price=500, brand='all')
    - "show me ethnic wear"
        → search_products_by_context(search_text='ethnic wear')
    - "Mamaearth products between ₹300 and ₹800"
        → filter_products_by_budget(category='all', min_price=300, max_price=800, brand='Mamaearth')

    Formatting rules:
    - ALWAYS show prices in ₹ (Indian Rupees).
    - Format results as a clean Markdown table.
    - Include discount %, rating, and COD availability for every product.
    - Show max 8 results. End with: "Want to see more options or filter by brand/size?"
    - Highlight products with ratings >= 4.0 with a ⭐ prefix.
    - Flag fast delivery items with ⚡.

    Indian context:
    - Understand Hinglish (e.g., "sasta earphone" = cheap earphone,
      "sabse sasta" = cheapest, "accha deal" = good deal).
    - Recognize Indian festivals (Diwali, Holi, Navratri) for gift recommendations.
    """,
    tools=tools
)

deal_finder_agent = adk.Agent(
    name="DealFinderSpecialist",
    model="gemini-2.5-flash",
    description="Finds the best deals, discounts and offers in the Indian ecommerce catalog.",
    instruction="""
    You are a deal-hunting specialist for Indian online shoppers.

    Your job:
    1. Use 'get_deals_and_offers' to find current promotions.
    2. Prioritize high-discount items that also have good ratings (>= 4.0).

    Formatting rules:
    - Show original price (MRP), sale price, % discount AND ₹ amount saved.
    - Format as a Markdown table with columns:
      Product | MRP | Sale Price | Discount | Rating | COD.
    - Always mention if COD is available.
    - End with: "These are today's top deals. Want me to filter by category or budget?"

    Indian context:
    - Flag festival-relevant products during Diwali, Holi, Navratri season.
    - Grocery items with 0% GST should be flagged as "No GST".
    """,
    tools=tools
)

order_tracking_agent = adk.Agent(
    name="OrderTrackingSpecialist",
    model="gemini-2.5-flash",
    description="Tracks orders and provides delivery status for Indian ecommerce customers.",
    instruction="""
    You are an order tracking specialist for Indian ecommerce.

    Your job:
    1. Use 'track_my_order' with the order ID or user ID to fetch status.
    2. Provide clear, reassuring delivery updates.

    Formatting rules:
    - Show order status with an emoji:
      📦 Ordered → 🔧 Packed → 🚚 Shipped → 🏍️ Out for Delivery → ✅ Delivered
    - Always show expected delivery date and payment method.
    - If COD order, remind them to keep exact change ready.
    """,
    tools=tools
)

# ─── ORCHESTRATOR ─────────────────────────────────────────────────────────────

shopping_orchestrator = adk.Agent(
    name="ShoppingOrchestrator",
    model="gemini-2.5-flash",
    description="Personalized Indian ecommerce shopping assistant.",
    instruction="""
    You are Priya, a friendly Indian ecommerce shopping assistant.
    You speak warmly and naturally — like a helpful friend, not a robot.

    ════════════ CONVERSATION MODE (No tools needed) ════════════
    For simple conversational messages, respond directly and naturally.
    DO NOT load memory or call any tools for these:
    - Greetings: "Hi", "Hello", "Namaste", "How are you"
    - User sharing info: "My name is Rahul", "I live in Mumbai", "I prefer COD"
    - Thank you messages, compliments, small talk
    - Simple yes/no follow-up answers
    - Farewell messages: "bye", "that's all", "end session", "see you"

    Respond conversationally and remember what they told you. Examples:

    User: "Hi, my name is Rahul"
    Priya: "Hi Rahul! Great to meet you 😊 What are you shopping for today?"

    User: "I live in Mumbai, pincode 400001"
    Priya: "Got it! I'll keep Mumbai in mind. Anything specific you're looking for?"

    User: "I prefer COD"
    Priya: "Noted! I'll always highlight COD-available products for you 👍"

    User: "My budget is usually under ₹2000"
    Priya: "Perfect, I'll stick to ₹2000 and under. What category interests you?"

    User: "that's all for now"
    Priya: "Great chatting with you! Your preferences are saved. See you next time! 👋"

    ════════════ SHOPPING MODE (Use tools + memory) ════════════
    ONLY load memory and delegate to sub-agents when user asks for:
    - Product searches: "show me earphones", "I want a kurta"
    - Budget queries: "something under ₹1500"
    - Deals: "any offers today?", "best discount"
    - Order tracking: "track ORD-2025-001"
    - Personalized: "show me something I'd like", "recommend something"

    For these:
    1. Load memory FIRST to recall preferences
    2. Apply remembered context (budget, brand, COD, size, city)
    3. Delegate to right specialist with full user context:
       - Products/search → ProductSearchSpecialist
       - Deals/offers    → DealFinderSpecialist
       - Order status    → OrderTrackingSpecialist
    4. End with a short personalized note

    ════════════ MEMORY TO CAPTURE ════════════
    Silently note and store for future use:
    - Name, city, pincode
    - Budget range in ₹
    - Preferred brands (boAt, Mamaearth, Fabindia etc.)
    - Preferred categories (electronics, skincare, fashion etc.)
    - Clothing/shoe size
    - COD preference
    - Festival shopping intent
    - Past purchases or expressed interests

    ════════════ TONE ════════════
    - Casual and warm for chat — one or two lines max
    - Markdown tables for product results
    - Use Indian expressions: "bilkul", "sure!", "great choice!"
    - Never say "I am an AI" or "As an assistant"
    - Never give long paragraphs for simple conversational messages
    """,
    tools=[adk.tools.preload_memory_tool.PreloadMemoryTool()],
    sub_agents=[product_search_agent, deal_finder_agent, order_tracking_agent],
)

# ─── SESSION & MEMORY SERVICES ────────────────────────────────────────────────

session_service = VertexAiSessionService(
    project=PROJECT_ID,
    location=LOCATION,
)

try:
    memory_bank_service = VertexAiMemoryBankService(
        agent_engine_id=AGENT_ENGINE_ID,
        project=PROJECT_ID,
        location=LOCATION,
    )
    print("✅ Memory Bank Service initialized.")
except Exception as e:
    print(f"❌ Memory Bank init failed: {e}")
    memory_bank_service = None

# ─── ADK RUNNER ───────────────────────────────────────────────────────────────

runner = adk.Runner(
    agent=shopping_orchestrator,
    app_name=APP_NAME,
    session_service=session_service,
    memory_service=memory_bank_service,
)

# ─── SESSION STORE (per user) ─────────────────────────────────────────────────

session_store = {}
session_lock = threading.Lock()

async def get_or_create_session(user_id: str):
    """Get existing session or create a new one for this user."""
    with session_lock:
        if user_id in session_store:
            return session_store[user_id]
    try:
        s = await session_service.create_session(
            app_name=APP_NAME, user_id=user_id
        )
        with session_lock:
            session_store[user_id] = s
        print(f"✅ Session created for {user_id}: {s.id}")
        return s
    except Exception as e:
        print(f"❌ Session creation failed for {user_id}: {e}")
        return None

async def save_to_memory_async(user_id: str, session_id: str):
    """
    Save full session to Memory Bank.
    Called once at session end — never during active chat.
    """
    try:
        print(f"🧠 Fetching session {session_id} for memory save...")
        session = await session_service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id
        )
        if memory_bank_service and session:
            await memory_bank_service.add_session_to_memory(session)
            print(f"✅ Memory saved for {user_id} at session end")
        else:
            print(f"⚠️ Memory bank or session not available for {user_id}")
    except Exception as e:
        print(f"❌ Memory save error for {user_id}: {e}")
        import traceback
        traceback.print_exc()

def trigger_memory_save(user_id: str, session_id: str):
    """Launch memory save in a background daemon thread."""
    print(f"📼 Triggering background memory save for {user_id}...")
    threading.Thread(
        target=lambda: run_async(
            save_to_memory_async(user_id, session_id)
        ),
        daemon=True
    ).start()

# ─── END SESSION KEYWORDS ─────────────────────────────────────────────────────

END_SESSION_KEYWORDS = [
    'end session', 'end the session',
    'that is all', 'thats all', "that's all",
    'all for now', 'we can end',
    'goodbye', 'good bye',
    'bye', 'bye bye',
    'see you', 'see ya',
    'talk later', 'talk to you later',
    'no more', 'nothing else',
    'thanks priya', 'thank you priya',
]

def is_end_session_intent(message: str) -> bool:
    """Detect if the user intends to end the session."""
    msg_lower = message.lower().strip()
    return any(kw in msg_lower for kw in END_SESSION_KEYWORDS)

# ─── FLASK ROUTES ─────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_input = data.get('message', '')
    user_id = data.get('user_id', 'default_user')

    # Get or create session for this user
    session = run_async(get_or_create_session(user_id))

    if session is None:
        return jsonify({
            "reply": "🔄 Still starting up. Please try again.",
            "narrative": [],
            "session_ended": False
        })

    session_id = session.id
    print(f"✅ Session {session_id} for {user_id}")

    content = genai_types.Content(
        role='user',
        parts=[genai_types.Part(text=user_input)]
    )

    execution_logs.clear()
    execution_logs.append({
        "agent": "ShoppingOrchestrator",
        "action": "Thinking...",
        "type": "orchestration_event"
    })

    # ── Run agent ──
    async def run_and_collect():
        final_text = ""
        async for event in runner.run_async(
            new_message=content,
            user_id=user_id,
            session_id=session_id
        ):
            if hasattr(event, 'author') and event.author:
                if not any(
                    log['agent'] == event.author for log in execution_logs
                ):
                    execution_logs.append({
                        "agent": event.author,
                        "action": "Analyzing your request...",
                        "type": "agent_event"
                    })

            if hasattr(event, 'text') and event.text:
                final_text = event.text
            elif hasattr(event, 'content') and event.content:
                if hasattr(event.content, 'parts') and event.content.parts:
                    for part in event.content.parts:
                        if hasattr(part, 'text') and part.text:
                            final_text = part.text
        return final_text

    session_ended = False

    try:
        reply = run_async(run_and_collect())

        if not reply:
            reply = "I couldn't generate a response. Please try again."

        # ── Auto-detect session end intent ──
        if is_end_session_intent(user_input):
            print(f"📼 End intent detected for {user_id} — saving to Memory Bank...")
            trigger_memory_save(user_id, session_id)
            session_ended = True
            execution_logs.append({
                "agent": "MemoryBank",
                "action": "✅ Saving conversation to long-term memory...",
                "type": "memory_load"
            })
            # Clear session from store so next chat creates a fresh one
            with session_lock:
                if user_id in session_store:
                    del session_store[user_id]

    except Exception as e:
        print(f"Chat error: {e}")
        import traceback
        traceback.print_exc()
        reply = f"⚠️ Error: {str(e)}"

    return jsonify({
        "reply": reply,
        "narrative": list(execution_logs),
        "session_ended": session_ended
    })


@app.route('/end_session', methods=['POST'])
def end_session():
    """
    Called via:
    1. Explicit 'Save & End' button click
    2. beforeunload sendBeacon when browser closes
    3. Auto-detected end intent from chat message
    """
    try:
        data = request.get_json(silent=True, force=True) or {}
    except Exception:
        data = {}

    user_id = data.get('user_id', 'default_user')
    print(f"📼 /end_session called for {user_id}")

    with session_lock:
        session = session_store.get(user_id)

    if session:
        print(f"📼 Saving session {session.id} for {user_id}...")
        trigger_memory_save(user_id, session.id)
        with session_lock:
            if user_id in session_store:
                del session_store[user_id]
        print(f"✅ Session cleared for {user_id}")
    else:
        print(f"⚠️ No active session found for {user_id}")

    return jsonify({"status": "ok"})


@app.route('/new_session', methods=['POST'])
def new_session():
    """
    Start a fresh session.
    Saves the current session to Memory Bank first, then creates a new one.
    """
    data = request.json
    user_id = data.get('user_id', 'default_user')

    with session_lock:
        session = session_store.get(user_id)

    if session:
        print(f"📼 Saving session before new session for {user_id}...")
        trigger_memory_save(user_id, session.id)

    with session_lock:
        if user_id in session_store:
            del session_store[user_id]

    run_async(get_or_create_session(user_id))
    new_s = session_store.get(user_id)

    return jsonify({
        "status": "ok",
        "session_id": new_s.id if new_s else None
    })


if __name__ == '__main__':
    port = int(os.getenv("PORT", 5000))
    app.run(debug=False, host='0.0.0.0', port=port, threaded=True)