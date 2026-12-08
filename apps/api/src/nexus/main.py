from contextlib import asynccontextmanager
import redis
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from nexus.core.config import get_settings
from nexus.core.logging import configure_logging
from nexus.infrastructure.db.engine import engine
from nexus.platform.settings import DEFAULT_NOTIFICATION_AUDIO_SETTINGS
from nexus.platform.souls import SOUL_REGISTRY
from nexus.souls.vision.api import router as vision_router

settings=get_settings()
configure_logging(settings.log_level)

@asynccontextmanager
async def lifespan(app:FastAPI):
    yield
    engine.dispose()

app=FastAPI(title="BlvcEnterprise Nexus",version="2.2",lifespan=lifespan)
app.include_router(vision_router)
app.add_middleware(CORSMiddleware,allow_origins=[x.strip() for x in settings.cors_origins.split(",")],allow_credentials=True,allow_methods=["GET","POST","PUT","PATCH","DELETE"],allow_headers=["*"])

@app.get("/health/live")
def health_live()->dict[str,str]:
    return {"status":"alive"}

@app.get("/health/ready/database",response_model=None)
def health_database()->dict[str,str] | JSONResponse:
    from sqlalchemy import text
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(status_code=503,content={"status":"unavailable","dependency":"database"})
    return {"status":"ready"}

@app.get("/health/ready/redis",response_model=None)
def health_redis()->dict[str,str] | JSONResponse:
    try:
        client=redis.Redis(host=settings.redis_host,port=settings.redis_port,socket_timeout=2)
        client.ping()
    except Exception:
        return JSONResponse(status_code=503,content={"status":"unavailable","dependency":"redis"})
    return {"status":"available"}

@app.get("/health/ready",response_model=None)
def health_ready()->dict[str,str] | JSONResponse:
    database_result=health_database()
    if isinstance(database_result,JSONResponse):
        return JSONResponse(status_code=503,content={"status":"not_ready","dependency":"database"})
    return {"status":"ready","dependency_database":"ready","dependency_redis":"separate"}

@app.get("/api/v1/platform/souls")
def list_souls()->list[dict]:
    return [soul.model_dump() for soul in SOUL_REGISTRY]

@app.get("/api/v1/platform/notification-audio")
def notification_audio()->dict[str,dict]:
    return {event:value.model_dump() for event,value in DEFAULT_NOTIFICATION_AUDIO_SETTINGS.items()}
