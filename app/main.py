from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logger import logger, setup_telemetry
from app.models.database import engine, Base
import app.models.call_log  # explicitly import models so Base.metadata knows about them

app = FastAPI(
    title="AI Voicebot Platform",
    description="Enterprise-grade voice AI system with real-time conversations.",
    version="1.0.0",
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
from app.api.endpoints import calls, agent
app.include_router(calls.router, prefix="/api/v1/calls", tags=["calls"])
app.include_router(agent.router, prefix="/api/v1/agent", tags=["agent"])

# Exception Handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.url.path}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"message": "Internal server error"}
    )

@app.on_event("startup")
async def startup_event():
    # Initialize DB schemas
    Base.metadata.create_all(bind=engine)
    logger.info(f"Starting API in {settings.environment} mode. Database initialized.")
    setup_telemetry(app)

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down API.")

@app.get("/health")
async def health_check():
    return {"status": "ok", "environment": settings.environment}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app", 
        host=settings.host, 
        port=settings.port, 
        reload=(settings.environment == "development")
    )
