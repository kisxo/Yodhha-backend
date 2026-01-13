from fastapi import FastAPI, APIRouter
from app.db.supabase import supabase
from datetime import datetime

router = APIRouter(prefix="/health",tags=["Health check"])

@router.get("/")
def healthcheck():
    return "Backend is running"

@router.get("/db_check")
def full_health_check():
    checks = {
        "api": "ok",
        "database": "unknown",
        "storage": "unknown",
    }

    try:
        supabase.table("projects").select("id").limit(1).execute()
        checks["database"] = "ok"
    except:
        checks["database"] = "down"

    try:
        supabase.storage.list_buckets()
        checks["storage"] = "ok"
    except:
        checks["storage"] = "down"

    return {
        "status": "healthy" if "down" not in checks.values() else "degraded",
        "checks": checks
        # "timestamp": datetime.utcnow()
    }
