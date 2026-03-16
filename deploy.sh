#!/bin/bash
# ─────────────────────────────────────────────
# Deploy insurance-company-api to Google Cloud Run
# Run once: bash deploy.sh
# ─────────────────────────────────────────────

# ── CONFIG — change these two values ──────────
PROJECT_ID="sacred-analyst-473512-c2"
REGION="us-central1"
# ──────────────────────────────────────────────

SERVICE_NAME="insurance-company-api"
IMAGE="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

echo "▶ Setting active project..."
gcloud config set project "$PROJECT_ID"

echo "▶ Enabling required APIs..."
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  containerregistry.googleapis.com

echo "▶ Building & pushing container image..."
gcloud builds submit --tag "$IMAGE"

echo "▶ Deploying to Cloud Run..."
gcloud run deploy "$SERVICE_NAME" \
  --image "$IMAGE" \
  --platform managed \
  --region "$REGION" \
  --allow-unauthenticated \
  --port 8080

echo ""
echo "✅ Done! Your API is live at:"
gcloud run services describe "$SERVICE_NAME" \
  --platform managed \
  --region "$REGION" \
  --format "value(status.url)"
