"""
Trust Layer Demo — FastAPI application.

This is the sample app that AI agents will submit PRs against.
It's intentionally simple: a task management API with a few endpoints.
The point is not the app — it's the pipeline that evaluates changes to it.
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException, status

from app.routes import health, tasks

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("Trust Layer Demo API starting up")
    yield
    logger.info("Trust Layer Demo API shutting down")


app = FastAPI(
    title="Trust Layer Demo",
    description="Sample app for AI code trust pipeline demonstration",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(health.router)
app.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
