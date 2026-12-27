"""Says that the API answers. Also an example: `web/` learns the fields from the type that a path returns."""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class Health(BaseModel):
    status: str


@router.get("/health")
def read_health() -> Health:
    return Health(status="ok")
