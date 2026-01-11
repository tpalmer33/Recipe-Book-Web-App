# DB/models/response_models.py
from pydantic import BaseModel
from typing import Optional

#
class UserInfoOut(BaseModel):
    email: str
    username: str
    fname: Optional[str]
    lname: Optional[str]
    middle_init: Optional[str]

    model_config = {"from_attributes": True}

#
class SavedRecipeOut(BaseModel):
    username: str
    recipe_id: int
    title: str
    thumbnail_url: Optional[str]
    rating: Optional[float]

    model_config = {"from_attributes": True}

#
class CreatedRecipeOut(BaseModel):
    username: str
    recipe_id: int
    title: str
    thumbnail_url: Optional[str]
    rating: Optional[float]

    model_config = {"from_attributes": True}

#
class RecipeRatingOut(BaseModel):
    recipe_id: int
    title: str
    avg_rating: float

    model_config = {"from_attributes": True}

#
class PantryOut(BaseModel):
    username: str
    ingredient_id: int
    name: str
    category: Optional[str]
    calories: Optional[int]

    model_config = {"from_attributes": True}
