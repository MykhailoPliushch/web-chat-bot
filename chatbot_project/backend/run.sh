#!/bin/bash

# Запуск Qdrant
echo "🚀 Starting Qdrant..."
docker run -d --name qdrant -p 6333:6333 qdrant/qdrant

# Запуск backend (Uvicorn)
echo "⚡ Starting backend..."
source venv/bin/activate
uvicorn app:app --host 0.0.0.0 --port 8003 --reload
