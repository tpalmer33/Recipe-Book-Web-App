from sqlalchemy import Column, Integer, String, Text, Float, event
from sqlalchemy.orm import Session
from ..database import base

class UserInfo(base.Base):
    __tablename__ = "show_user_info"

    email = Column(String(255), primary_key=True)
    username = Column(String(75), primary_key=True)
    fname = Column(String(50))
    lname = Column(String(50))
    middle_init = Column(String(1))

class CreatedRecipes(base.Base):
    __tablename__ = "show_user_created_recipes"

    username = Column(String(75), primary_key=True)
    recipe_id = Column(Integer, primary_key=True)
    title = Column(String(255))
    thumbnail_url = Column(Text)
    rating = Column(Float)

class RecipeWithRating(base.Base):
    __tablename__ = "recipe_with_rating"

    recipe_id = Column(Integer, primary_key=True)
    title = Column(String(255))
    avg_rating = Column(Float)
    
class ShowPantry(base.Base):
    __tablename__ = "show_pantry"

    username = Column(String(75), primary_key=True)
    ingredient_id = Column(Integer, primary_key=True)
    name = Column(String(50))
    category = Column(String(50))
    calories = Column(Integer)
    
class SavedRecipes(base.Base):
    __tablename__ = "show_user_saved_recipes"

    username = Column(String(75), primary_key=True)
    recipe_id = Column(Integer, primary_key=True)
    title = Column(String(255))
    thumbnail_url = Column(Text)
    rating = Column(Float)
 