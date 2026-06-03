#!/bin/bash
# API Test Script for Luxury Travel Consultant AI

API_BASE="${API_BASE:-http://localhost:8000}"

echo "Testing API at $API_BASE"
echo "================================"

# Health check
echo -e "\n1. Health Check"
curl -s "$API_BASE/health" | jq

# Prompts
echo -e "\n2. Get Prompts"
curl -s "$API_BASE/api/prompts" | jq '.id, .system_prompt[:50]'

# Examples
echo -e "\n3. List Examples"
curl -s "$API_BASE/api/examples" | jq 'length'

# Conversations
echo -e "\n4. List Conversations"
curl -s "$API_BASE/api/conversations" | jq 'length'

# Evaluations
echo -e "\n5. List Evaluations"
curl -s "$API_BASE/api/evaluations" | jq 'length'

# Security Attacks
echo -e "\n6. List Security Attacks"
curl -s "$API_BASE/api/security/attacks" | jq 'length'

# Chat (non-streaming)
echo -e "\n7. Chat Test"
curl -s -X POST "$API_BASE/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message":"Plan a luxury trip to Paris"}' | jq '.conversation_id, .evaluation.overall'

echo -e "\nAPI tests complete!"
