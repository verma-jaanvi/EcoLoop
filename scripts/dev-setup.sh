#!/bin/bash

echo "Installing Python dependencies..."
pip install -r src/services/streamlit_dashboard/requirements.txt

echo "Creating .env from template..."
if [ ! -f .env ]; then
    cp .env.template .env
fi

echo "Building docker containers..."
docker compose build

echo "Dev setup complete."
