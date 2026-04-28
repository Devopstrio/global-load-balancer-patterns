import logging
import time
from fastapi import FastAPI, Request, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app
from pythonjsonlogger import jsonlogger

# Logger setup
logger = logging.getLogger("glb-patterns-api")
logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
logHandler.setFormatter(formatter)
logger.addHandler(logHandler)
logger.setLevel(logging.INFO)

app = FastAPI(title="Global Load Balancer Patterns API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    logger.info(f"Path: {request.url.path} Duration: {duration:.4f}s Status: {response.status_code}")
    return response

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/regions/status")
def get_regions_status():
    return [
        {"id": "us-east-1", "name": "US East (N. Virginia)", "provider": "AWS", "status": "Healthy", "latency_ms": 12},
        {"id": "westeurope", "name": "West Europe (Netherlands)", "provider": "Azure", "status": "Healthy", "latency_ms": 85},
        {"id": "asia-east1", "name": "Asia East (Taiwan)", "provider": "GCP", "status": "Warning", "latency_ms": 210},
        {"id": "australia-east", "name": "Australia East (Sydney)", "provider": "Azure", "status": "Healthy", "latency_ms": 145}
    ]

@app.post("/routes/update")
def update_route(data: dict):
    logger.info(f"Updating routing policy for target: {data.get('target')}")
    return {"status": "UPDATED", "request_id": f"REQ-{int(time.time())}"}

@app.get("/usage/summary")
def get_usage_summary():
    return {
        "total_requests_24h": 125000000,
        "avg_latency_p95": 42,
        "active_endpoints": 1450,
        "failover_events_30d": 4
    }

@app.get("/providers/status")
def get_providers_status():
    return [
        {"name": "Azure Front Door", "status": "Healthy", "propagation_sec": 45},
        {"name": "AWS Global Accelerator", "status": "Healthy", "propagation_sec": 30},
        {"name": "Cloudflare", "status": "Healthy", "propagation_sec": 15},
        {"name": "GCP Load Balancing", "status": "Healthy", "propagation_sec": 60}
    ]

@app.get("/scores/summary")
def get_scores_summary():
    return {
        "overall_availability": 0.99998,
        "latency_optimization": 0.92,
        "cost_efficiency": 0.85,
        "failover_readiness": 1.0
    }

@app.get("/dashboard/summary")
def get_dashboard_summary():
    return {
        "active_patterns": 12,
        "last_failover": "2026-04-20T10:00:00Z",
        "pending_changes": 2,
        "gtm_status": "READY"
    }
