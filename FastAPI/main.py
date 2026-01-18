from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from typing import Annotated, List, Callable
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from DB.database import session
from DB.models import tables, pydantic_models as pm, response_models as rm
from DB import queries
import uvicorn
import logging
import time
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# ============================================================================
# CUSTOM EXCEPTIONS
# ============================================================================

class DatabaseError(Exception):
    """Raised when database operations fail"""
    pass

class NotFoundError(Exception):
    """Raised when a resource is not found"""
    pass

class ValidationError(Exception):
    """Raised when input validation fails"""
    pass

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(NotFoundError)
async def not_found_exception_handler(request: Request, exc: NotFoundError):
    logger.warning(f"Resource not found: {exc}")
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)},
    )

@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    logger.warning(f"Validation error: {exc}")
    return JSONResponse(
        status_code=422,
        content={"detail": str(exc)},
    )

@app.exception_handler(DatabaseError)
async def database_exception_handler(request: Request, exc: DatabaseError):
    logger.error(f"Database error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Database operation failed. Please try again later."},
    )

@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    logger.error(f"Integrity error: {exc}")
    return JSONResponse(
        status_code=409,
        content={"detail": "Data conflict detected. Please check your input and try again."},
    )

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    logger.error(f"SQLAlchemy error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "A database error occurred. Please try again later."},
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again later."},
    )

# MIDDLEWARE FOR LOGGING AND REQUEST TRACKING
class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log HTTP requests and responses with timing information"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> JSONResponse:
        # Generate unique request ID for tracking
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Log incoming request
        logger.info(
            f"[{request_id}] Incoming {request.method} {request.url.path}",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "query_params": dict(request.query_params) if request.query_params else None
            }
        )
        
        # Track execution time
        start_time = time.time()
        
        try:
            response = await call_next(request)
        except Exception as exc:
            # Log exception and re-raise
            execution_time = time.time() - start_time
            logger.error(
                f"[{request_id}] Exception in {request.method} {request.url.path}: {exc}",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "execution_time": execution_time,
                    "error": str(exc)
                },
                exc_info=True
            )
            raise
        
        # Log response
        execution_time = time.time() - start_time
        logger.info(
            f"[{request_id}] {request.method} {request.url.path} - Status: {response.status_code} - Time: {execution_time:.3f}s",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "execution_time": execution_time
            }
        )
        
        return response

# Add logging middleware to the app
app.add_middleware(LoggingMiddleware)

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
    """
    Health check endpoint.
    
    Returns:
        200: Server is running
    """
    return {"response" : "Hello World!"}

# Use User ORM to structure request body for making new user.
@app.post("/signup/")
async def new_user(user: pm.CreateUser, db: db_dependency):
    """
    Create a new user account.
    
    Args:
        user: CreateUser model with email, username, password, name info
        
    Returns:
        200: User created successfully
        409: Username or email already exists (IntegrityError)
        422: Invalid input data
        500: Database error
    """
    result = await run_in_threadpool(
        queries.create_user,
        db, 
        user.email, 
        user.username, 
        user.pword_hash,
        user.fname,
        user.lname,
        user.middle_init
    )
    return result

# Confirm login credentials
@app.post("/login/")
async def login(credentials: pm.Login, db: db_dependency):
    """
    Authenticate user with username and password.
    
    Args:
        credentials: Login model with username and password_hash
        
    Returns:
        200: Login successful, returns user_id and validation message
        404: User not found
        422: Invalid input data
        500: Database error
    """
    result = await run_in_threadpool(
        queries.user_login,
        db,
        credentials.username,
        credentials.password_hash
    )
    return result

# Fetch the recommended recipes
@app.get("/home/{username}")
async def recipe_feed(username: str, db: db_dependency):
    """
    Fetch recommended recipes for a user.
    
    Args:
        username: Username to fetch feed for
        
    Returns:
        200: List of recommended recipes
        404: User not found
        422: Invalid input data
        500: Database error
    """
    result = await run_in_threadpool(queries.fetch_recipe_feed, db, username)
    return result

# Fetch user profile information
@app.get("/user/{username}", response_model= rm.UserInfoOut)
async def user_info(username: str, db: db_dependency):
    """
    Fetch user profile information.
    
    Args:
        username: Username to fetch info for
        
    Returns:
        200: UserInfoOut model with user details
        404: User not found
        422: Invalid input data
        500: Database error
    """
    result = await run_in_threadpool(queries.get_user_info, db, username)
    return result

# Get search results based on user search term
@app.get("/search/{search_term}/order/{sort_by}")
async def search_results(search_term: str, sort_by: str, db: db_dependency):
    """
    Search recipes by term and sort results.
    
    Args:
        search_term: Recipe name or ingredient to search for (min 1, max 100 chars)
        sort_by: Sort method - must be 'title', 'rating', or 'relevance'
        
    Returns:
        200: List of matching recipes (empty list if no results)
        422: Invalid input data or sort_by parameter
        500: Database error
    """
    result = await run_in_threadpool(queries.search_recipes, db, search_term, sort_by)
    return result if result else []

# Request full recipe details from db
@app.get("/recipe/{title}")
async def recipe_page(title: str, db: db_dependency):
    """
    Fetch full recipe details including rating information.
    
    Args:
        title: Recipe title
        
    Returns:
        200: Object with recipe_details and rating_info
        404: Recipe not found
        422: Invalid input data
        500: Database error
    """
    full_recipe = await run_in_threadpool(queries.full_recipe, db, title)
    rating = await run_in_threadpool(queries.get_recipe_with_rating, db, title)
    
    return {
        "recipe_details": full_recipe,
        "rating_info": rating
    }

@app.get("/saved/{username}", response_model=List[rm.SavedRecipeOut])
async def saved_recipes(username: str, db: db_dependency):
    """
    Fetch all recipes saved by a user.
    
    Args:
        username: Username to fetch saved recipes for
        
    Returns:
        200: List of SavedRecipeOut models (empty list if none saved)
        404: User not found
        422: Invalid input data
        500: Database error
    """
    result = await run_in_threadpool(queries.get_saved_recipes, db, username)
    return result.all() if result else []

@app.get("/pantry/{username}", response_model=List[rm.PantryOut])
async def pantry(username: str, db: db_dependency):
    """
    Fetch user's pantry ingredients.
    
    Args:
        username: Username to fetch pantry for
        
    Returns:
        200: List of PantryOut models (empty list if no ingredients)
        404: User not found
        422: Invalid input data
        500: Database error
    """
    return await run_in_threadpool(queries.get_pantry, db, username)

@app.put("/recipe/")
async def rate(payload: pm.RateRecipe, db: db_dependency):
    """
    Rate a recipe.
    
    Args:
        payload: RateRecipe model with username, recipe title, and rating
        
    Returns:
        200: Recipe rated successfully
        404: Recipe or user not found
        409: Data conflict
        422: Invalid input data
        500: Database error
    """
    result = await run_in_threadpool(queries.rate_recipe, db, payload)

    return {
        "message": "Recipe rated successfully",
        "rating": str(payload.rating)
    }

@app.post("/recipe/")
async def save(payload: pm.SaveRecipe, db: db_dependency):
    """
    Save a recipe to user's collection.
    
    Args:
        payload: SaveRecipe model with username and recipe title
        
    Returns:
        200: Recipe saved successfully
        404: Recipe or user not found
        409: Recipe already saved by this user
        422: Invalid input data
        500: Database error
    """
    result = await run_in_threadpool(queries.save_recipe, db, payload)

    return {
        "message": "Recipe saved successfully"
    }

# -- Insert unsave recipe proc

@app.post("/recipeform/")
async def create_recipe(payload: pm.RecipeInfo, db: db_dependency):
    """
    Create a new recipe.
    
    Args:
        payload: RecipeInfo model with recipe details
        
    Returns:
        201: Recipe created successfully
        404: User not found
        409: Recipe with same title already exists
        422: Invalid input data
        500: Database error
    """
    # !! Figure out how to query recipe table for id and use it in proc !!
    result = await run_in_threadpool(queries.create_or_update_recipe, db, payload)

    return {
        "message": "Recipe created successfully",
        "recipe_id": payload.recipe_id
    }

@app.put("/recipeform/")
async def update_recipe(payload: pm.RecipeInfo, db: db_dependency):
    """
    Update an existing recipe.
    
    Args:
        payload: RecipeInfo model with updated recipe details
        
    Returns:
        200: Recipe updated successfully
        404: Recipe or user not found
        422: Invalid input data
        500: Database error
    """
    result = await run_in_threadpool(queries.create_or_update_recipe, db, payload)

    return {
        "message": "Recipe updated successfully",
        "recipe_id": payload.recipe_id
    }

@app.delete("/recipeform/")
async def remove_recipe(payload: pm.DeleteRecipe, db: db_dependency):
    """
    Delete a recipe.
    
    Args:
        payload: DeleteRecipe model with username and recipe title
        
    Returns:
        200: Recipe deleted successfully
        404: Recipe or user not found
        422: Invalid input data
        500: Database error
    """
    result = await run_in_threadpool(queries.delete_recipe, db, payload)

    return {
        "message": "Recipe deleted successfully"
    }

@app.post("/pantry/")
async def add_ingredient(payload: pm.AddOrRemoveIngredient, db: db_dependency):
    """
    Add an ingredient to user's pantry.
    
    Args:
        payload: AddOrRemoveIngredient model with username and ingredient
        
    Returns:
        200: Ingredient added successfully
        404: User not found
        409: Ingredient already in pantry
        422: Invalid input data
        500: Database error
    """
    result = await run_in_threadpool(queries.add_ingredient_to_pantry, db, payload)

    return {
        "message": "Ingredient added to pantry"
    }

@app.delete("/pantry/")
async def remove_ingredient(payload: pm.AddOrRemoveIngredient, db: db_dependency):
    """
    Remove an ingredient from user's pantry.
    
    Args:
        payload: AddOrRemoveIngredient model with username and ingredient
        
    Returns:
        200: Ingredient removed successfully
        404: User or ingredient not found
        422: Invalid input data
        500: Database error
    """
    result = await run_in_threadpool(queries.remove_pantry_ingredient, db, payload)

    return {
        "message": "Ingredient removed from pantry"
    }

if __name__ == "__main__":
    uvicorn.run(app)
