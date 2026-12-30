from typing import get_args

from fastapi import APIRouter

from api.schemas.categories import CategoryResponse
from src.agents.models.structure.analyser import ProjectCategory

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get(
    "/", response_model=CategoryResponse, summary="List supported project categories"
)
async def get_categories() -> CategoryResponse:
    return CategoryResponse(category=list(get_args(ProjectCategory)))
