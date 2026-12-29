from pydantic import BaseModel


class CategoryResponse(BaseModel):
    category: list[str]
