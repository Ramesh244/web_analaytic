#!/bin/bash
# Quick test: send events to the ingestion API
API_KEY="${1:-your-api-key-here}"
BASE_URL="${2:-http://localhost:8000}"

echo "Sending single event..."
curl -s -X POST "$BASE_URL/ingest/events" \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"event_name": "page_view", "properties": {"page": "/home"}}' | python3 -m json.tool

echo ""
echo "Sending batch events..."
curl -s -X POST "$BASE_URL/ingest/events/batch" \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"events": [
    {"event_name": "click", "properties": {"element": "button"}},
    {"event_name": "purchase", "properties": {"amount": 49.99, "currency": "USD"}},
    {"event_name": "signup", "properties": {"plan": "pro"}}
  ]}' | python3 -m json.tool