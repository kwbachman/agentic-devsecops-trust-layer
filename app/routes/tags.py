from fastapi import APIRouter
from typing import List  # noqa: UP035 — intentional lint error for gate demo

router = APIRouter()

# Unused import — another intentional error
import os

@router.get("/tags")
def list_tags() -> List[str]:
    x = 1  # unused variable
    return ["urgent", "low-priority", "blocked"]
