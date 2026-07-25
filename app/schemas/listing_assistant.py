from pydantic import BaseModel


class ListingSuggestion(BaseModel):
    title: str
    description: str
    categoryId: int
