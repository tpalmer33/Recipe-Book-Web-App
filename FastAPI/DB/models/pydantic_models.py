from sqlalchemy import Column, Integer, String, Text, Date
from enum import Enum
from ..database import base
from typing import List
from pydantic import BaseModel, ConfigDict, Json

class IsUpdateEnum(str, Enum):
    yes = "Y"
    no = "N"

class DifficultyEnum(str, Enum):
    easy = "Easy"
    medium = "Medium"
    hard = "Hard"

class MealTypeEnum(str, Enum):
    breakfast = 'breakfast'
    lunch = 'lunch'
    dinner = 'dinner'
    appetizers = 'appetizers/starters'
    soups = 'soups'
    salads = 'salads'
    sides = 'side dishes'
    mains = 'main courses'
    desserts = 'desserts'
    beverages = 'beverages'

class CuisineEnum(str, Enum):
    italian = 'Italian'
    chinese = 'Chinese'
    thai = 'Thai'
    indian = 'Indian'
    french = 'French'
    japanese = 'Japanese'
    mexican = 'Mexican'
    american = 'American'
    greek = 'Greek'
    mediterranean = 'Mediterranean'
    korean = 'Korean'
    vietnamese = 'Vietnamese'
    spanish = 'Spanish'
    middle_eastern = 'Middle Eastern'

class IngredientIn(BaseModel):
    name: str
    quantity: str

class InstructionIn(BaseModel):
    instruction: str


class Login(BaseModel):
    username: str
    password_hash: str

    # model_config = ConfigDict()

class AddOrRemoveIngredient(BaseModel):
    username: str
    ingredient: str

    # model_config = ConfigDict()

class DeleteRecipe(BaseModel):
    title: str

class RateRecipe(BaseModel):
    username: str
    title: str
    rating: int

class SaveRecipe(BaseModel):
    username: str
    title: str

class UnsaveRecipe(BaseModel):
    username: str
    title: str

class RecipeInfo(BaseModel):
    username: str
    recipe_id: int | None = None
    title: str
    description: str
    thumbnail_url: str
    cook_time_amount: int
    cook_time_unit: str
    difficulty: DifficultyEnum
    servings: int
    meal_type: MealTypeEnum | None = None
    cuisine: CuisineEnum | None = None
    ingredients: List[IngredientIn]
    instructions: List[InstructionIn]

    # model_config = ConfigDict()

class CreateUser(BaseModel):
    email: str
    username: str
    pword_hash: str
    fname: str
    lname: str
    middle_init: str | None = None

'''
class Login(BaseModel):
    username: str
    password_hash: str

    # model_config = ConfigDict()

class Login(BaseModel):
    username: str
    password_hash: str

    # model_config = ConfigDict()
'''