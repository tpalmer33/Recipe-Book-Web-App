from fastapi import FastAPI, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from typing import Annotated, List
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from DB.database import session
from DB.models import tables, pydantic_models as pm, response_models as rm
from DB import queries
import uvicorn

app = FastAPI()

origins = [
    'http://localhost:3306'
]

'''
app.add_middleware(
    CORSMiddleware,
    allow_origins='*'
)
'''
# Manage database transactions
def get_db():
    db = session.SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

@app.get("/")
async def hello_world():
    return {"response" : "Hello World!"}

# Use User ORM to structure request body for making new user.
@app.post("/signup/")
async def new_user(user: pm.CreateUser, db: db_dependency):
    return queries.create_user(
        db, 
        user.email, 
        user.username, 
        user.pword_hash,
        user.fname,
        user.lname,
        user.middle_init
        )

# Confirm login credentials
@app.post("/login/")
async def login(credentials: pm.Login, db: db_dependency):
    # Returns validation message and user_id if successful
    return queries.user_login(
        db,
        credentials.username,
        credentials.password_hash
    )

# Fetch the recommended recipes
@app.get("/home/{username}")
async def recipe_feed(username: str, db: db_dependency):
    return queries.fetch_recipe_feed(db, username)

# Fetch the recommended recipes
@app.get("/user/{username}", response_model= rm.UserInfoOut)
async def user_info(username: str, db: db_dependency):
    return queries.get_user_info(db, username)

# Get search results based on user search term
@app.get("/search/{search_term}/order/{sort_by}")
async def search_results(search_term: str, sort_by: str, db: db_dependency):
    return queries.search_recipes(db, search_term, sort_by)

# Request full recipe details from db
@app.get("/recipe/{title}")
async def recipe_page(title: str, db: db_dependency):
    return queries.full_recipe(db, title), queries.get_recipe_with_rating(db, title)

@app.get("/saved/{username}", response_model=List[rm.SavedRecipeOut])
async def saved_recipes(username: str, db: db_dependency):
    return queries.get_saved_recipes(db, username).all()

@app.get("/pantry/{username}", response_model=List[rm.PantryOut])
async def pantry(username: str, db: db_dependency):
    return await run_in_threadpool(queries.get_pantry, db, username)

@app.put("/recipe/")
async def rate(payload: pm.RateRecipe, db: db_dependency):
    queries.rate_recipe(db, payload)

    return {
        "message": "Recipe rated successfully",
        "rating": str(payload.rating)
    }

@app.post("/recipe/")
async def save(payload: pm.SaveRecipe, db: db_dependency):
    queries.save_recipe(db, payload)

    return {
        "message": "Recipe saved successfully"
    }

# -- Insert unsave recipe proc

@app.post("/recipeform/")
async def create_recipe(payload: pm.RecipeInfo, db: db_dependency):
    # !! Figure out how to query recipe table for id and use it in proc !!
    queries.create_or_update_recipe(db, payload)

    return {
        "message": "Recipe created successfully",
        "recipe_id": payload.recipe_id
    }

@app.put("/recipeform/")
async def update_recipe(payload: pm.RecipeInfo, db: db_dependency):
    queries.create_or_update_recipe(db, payload)

    return {
        "message": "Recipe updated successfully",
        "recipe_id": payload.recipe_id
    }

@app.delete("/recipeform/")
async def remove_recipe(payload: pm.DeleteRecipe, db: db_dependency):
    queries.delete_recipe(db, payload)

    return {
        "message": "Recipe deleted successfully"
    }

@app.post("/pantry/")
async def add_ingredient(payload: pm.AddOrRemoveIngredient, db: db_dependency):
    queries.add_ingredient_to_pantry(db, payload)

    return {
        "message": "Ingredient added to pantry"
    }

@app.delete("/pantry/")
async def remove_ingredient(payload: pm.AddOrRemoveIngredient, db: db_dependency):
    queries.remove_pantry_ingredient(db, payload)

    return {
        "message": "Ingredient removed from pantry"
    }

if __name__ == "__main__":
    uvicorn.run(app)
