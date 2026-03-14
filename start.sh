#!/bin/bash
# Start both backend and frontend for Bareed

echo "Starting Bareed (بريد)..."

# Backend
cd "$(dirname "$0")/backend"
uvicorn bareed.main:app --reload --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!
echo "Backend started on http://127.0.0.1:8000 (PID: $BACKEND_PID)"

# Frontend
cd "$(dirname "$0")/frontend"
npm run dev &
FRONTEND_PID=$!
echo "Frontend started on http://localhost:5174 (PID: $FRONTEND_PID)"

echo ""
echo "Press Ctrl+C to stop both servers"
wait
