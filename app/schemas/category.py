from pydantic import BaseModel


class LeafCategory(BaseModel):
    id: int
    name: str
