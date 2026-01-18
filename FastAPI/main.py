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

# ============================================================================
# MIDDLEWARE FOR LOGGING AND REQUEST TRACKING
# ============================================================================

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
    return {"response" : "Hello World!"}

# Use User ORM to structure request body for making new user.
@app.post("/signup/")
async def new_user(user: pm.CreateUser, db: db_dependency):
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
    # Returns validation message and user_id if successful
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
    result = await run_in_threadpool(queries.fetch_recipe_feed, db, username)
    return result

# Fetch the recommended recipes
@app.get("/user/{username}", response_model= rm.UserInfoOut)
async def user_info(username: str, db: db_dependency):
    result = await run_in_threadpool(queries.get_user_info, db, username)
    return result

# Get search results based on user search term
@app.get("/search/{search_term}/order/{sort_by}")
async def search_results(search_term: str, sort_by: str, db: db_dependency):
    result = await run_in_threadpool(queries.search_recipes, db, search_term, sort_by)
    return result if result else []

# Request full recipe details from db
@app.get("/recipe/{title}")
async def recipe_page(title: str, db: db_dependency):
    full_recipe = await run_in_threadpool(queries.full_recipe, db, title)
    rating = await run_in_threadpool(queries.get_recipe_with_rating, db, title)
    
    return {
        "recipe_details": full_recipe,
        "rating_info": rating
    }

@app.get("/saved/{username}", response_model=List[rm.SavedRecipeOut])
async def saved_recipes(username: str, db: db_dependency):
    result = await run_in_threadpool(queries.get_saved_recipes, db, username)
    return result.all() if result else []

@app.get("/pantry/{username}", response_model=List[rm.PantryOut])
async def pantry(username: str, db: db_dependency):
    return await run_in_threadpool(queries.get_pantry, db, username)

@app.put("/recipe/")
async def rate(payload: pm.RateRecipe, db: db_dependency):
    result = await run_in_threadpool(queries.rate_recipe, db, payload)

    return {
        "message": "Recipe rated successfully",
        "rating": str(payload.rating)
    }

@app.post("/recipe/")
async def save(payload: pm.SaveRecipe, db: db_dependency):
    result = await run_in_threadpool(queries.save_recipe, db, payload)

    return {
        "message": "Recipe saved successfully"
    }

# -- Insert unsave recipe proc

@app.post("/recipeform/")
async def create_recipe(payload: pm.RecipeInfo, db: db_dependency):
    # !! Figure out how to query recipe table for id and use it in proc !!
    result = await run_in_threadpool(queries.create_or_update_recipe, db, payload)

    return {
        "message": "Recipe created successfully",
        "recipe_id": payload.recipe_id
    }

@app.put("/recipeform/")
async def update_recipe(payload: pm.RecipeInfo, db: db_dependency):
    result = await run_in_threadpool(queries.create_or_update_recipe, db, payload)

    return {
        "message": "Recipe updated successfully",
        "recipe_id": payload.recipe_id
    }

@app.delete("/recipeform/")
async def remove_recipe(payload: pm.DeleteRecipe, db: db_dependency):
    result = await run_in_threadpool(queries.delete_recipe, db, payload)

    return {
        "message": "Recipe deleted successfully"
    }

@app.post("/pantry/")
async def add_ingredient(payload: pm.AddOrRemoveIngredient, db: db_dependency):
    result = await run_in_threadpool(queries.add_ingredient_to_pantry, db, payload)

    return {
        "message": "Ingredient added to pantry"
    }

@app.delete("/pantry/")
async def remove_ingredient(payload: pm.AddOrRemoveIngredient, db: db_dependency):
    result = await run_in_threadpool(queries.remove_pantry_ingredient, db, payload)

    return {
        "message": "Ingredient removed from pantry"
    }

if __name__ == "__main__":
    uvicorn.run(app)
