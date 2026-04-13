# setup_engine.py — Run ONCE, then comment out

import vertexai
import os
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.environ["GOOGLE_CLOUD_PROJECT"]
LOCATION = os.environ["GOOGLE_CLOUD_LOCATION"]

client = vertexai.Client(project=PROJECT_ID, location=LOCATION)

# Step 1: First run only — create the engine
#agent_engine = client.agent_engines.create()
#print(f"Agent Engine created: {agent_engine.api_resource.name}")
# Save this name as REASONING_ENGINE_APP_NAME in your .env

# Step 2: Second run only — update with Memory Bank config
APP_NAME = os.environ["REASONING_ENGINE_APP_NAME"]
agent_engine = client.agent_engines.update(
     name=APP_NAME,
     config={
         "context_spec": {
             "memory_bank_config": {
                 "generation_config": {
                     "model": f"projects/{PROJECT_ID}/locations/{LOCATION}/publishers/google/models/gemini-2.5-flash"
                 }
             }
         }
     }
 )
print(f"Memory Bank configured: {agent_engine.api_resource.name}")