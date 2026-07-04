# Financial Risk Assessment & Process Automation Platform

Automates processing of financial data with real-time visualization, built with FastAPI (Python) and containerised with Docker & Kubernetes for zero-downtime deployments.

## Features
- Automated financial data ingestion & risk scoring
- Real-time KPI dashboard (system health + operational metrics)
- Anomaly detection on transactions
- Containerised with Docker + Kubernetes
- ELK Stack integration for log aggregation

## Tech Stack
Python · FastAPI · React · Docker · Kubernetes · ELK Stack

## Setup
```bash
# Docker Compose (local)
docker-compose up --build

# Direct
pip install -r requirements.txt
python backend/main.py
```

## API
`POST /api/process`     — ingest & score financial records  
`GET  /api/dashboard`   — live KPI metrics  
`GET  /api/risk/{id}`   — risk report for a record
