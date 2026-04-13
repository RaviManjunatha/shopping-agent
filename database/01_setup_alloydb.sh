#!/bin/bash
# ─────────────────────────────────────────────────────────
# Step 1: Create AlloyDB Cluster and Instance
# Run this from Google Cloud Shell
# ─────────────────────────────────────────────────────────

export PROJECT_ID="your-project-id"       # ← change this
export REGION="us-central1"
export CLUSTER_NAME="shopping-cluster"
export INSTANCE_NAME="shopping-instance"
export DB_PASSWORD="shopping123"          # ← change this

gcloud config set project $PROJECT_ID

# Enable APIs
gcloud services enable \
  alloydb.googleapis.com \
  aiplatform.googleapis.com \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  secretmanager.googleapis.com \
  servicenetworking.googleapis.com

echo "✅ APIs enabled"

# Create cluster
gcloud alloydb clusters create $CLUSTER_NAME \
  --region=$REGION \
  --password=$DB_PASSWORD \
  --project=$PROJECT_ID

echo "✅ Cluster created: $CLUSTER_NAME"

# Create primary instance (takes 5-10 mins)
gcloud alloydb instances create $INSTANCE_NAME \
  --cluster=$CLUSTER_NAME \
  --region=$REGION \
  --instance-type=PRIMARY \
  --cpu-count=2

echo "✅ Instance created: $INSTANCE_NAME"

# Grant Vertex AI User role to AlloyDB service account
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:service-$(gcloud projects describe $PROJECT_ID \
  --format='value(projectNumber)')@gcp-sa-alloydb.iam.gserviceaccount.com" \
  --role="roles/aiplatform.user"

echo "✅ IAM role granted"
echo ""
echo "Next: Open AlloyDB Studio and run SQL files 02 through 06 in order"
