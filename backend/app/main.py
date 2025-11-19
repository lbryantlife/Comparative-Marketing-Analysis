"""FastAPI main application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import health, cma
import os
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Drop and recreate tables on startup (dev mode only)
# Set DROP_TABLES_ON_STARTUP=true to drop existing tables
if os.getenv("DROP_TABLES_ON_STARTUP", "false").lower() == "true":
    Base.metadata.drop_all(bind=engine)

# Create tables on startup (dev mode)
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="CMA Automation System",
    description="Comparative Market Analysis Automation for Texas Real Estate Agents",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://frontend:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(cma.router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "CMA Automation System API",
        "version": "1.0.0",
        "docs": "/docs"
    }

