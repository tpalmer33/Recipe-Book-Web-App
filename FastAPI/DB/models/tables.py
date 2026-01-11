from sqlalchemy import Column, Integer, String, Text, Date, Enum
from ..database import base

class User(base.Base):
    __tablename__ = "user"

    user_id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), nullable=False, unique=True)
    username = Column(String(75), nullable=False, unique=True)
    pword_hash = Column(String(255), nullable=False)
    fname = Column(String(50))
    lname = Column(String(50))
    middle_init = Column(String(1))

    def __repr__(self) -> str:
        return f"<User(id={self.user_id}, username='{self.username}')>"

class Recipe(base.Base):
    __tablename__ = "recipe"

    recipe_id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, unique=True)
    date_created = Column(Date, nullable=False)

    description = Column(Text, nullable=True)
    thumbnail_url = Column(Text, nullable=True)

    meal_type = Column(
        Enum(
            "breakfast",
            "lunch",
            "dinner",
            "appetizers/starters",
            "soups",
            "salads",
            "side dishes",
            "main courses",
            "desserts",
            "beverages",
            name="meal_type_enum",
        ),
        nullable=True,
    )

    cuisine = Column(
        Enum(
            "Italian",
            "Chinese",
            "Thai",
            "Indian",
            "French",
            "Japanese",
            "Mexican",
            "American",
            "Greek",
            "Mediterranean",
            "Korean",
            "Vietnamese",
            "Spanish",
            "Middle Eastern",
            name="cuisine_enum",
        ),
        nullable=True,
    )

    def __repr__(self) -> str:
        return f"<Recipe(id={self.recipe_id}, title='{self.title}')>"
    
class Ingredient(base.Base):
    __tablename__ = "ingredient"

    ingredient_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False, unique=True)

    category = Column(
        Enum(
            "produce",
            "protein",
            "dairy",
            "grains & starches",
            "fats",
            "sweeteners",
            "spices & herbs",
            "miscellaneous",
            "uncategorized",
            name="ingredient_category",
        ),
        nullable=False,
        default="uncategorized",
    )

    calories = Column(Integer, nullable=True)

    def __repr__(self) -> str:
        return f"<Ingredient(id={self.ingredient_id}, name='{self.name}')>"