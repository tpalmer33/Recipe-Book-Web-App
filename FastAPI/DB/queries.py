from sqlalchemy import text
from sqlalchemy.orm import Session
from DB.models import tables, views, pydantic_models as pm
import json

# Views

# Query view of user info *
def get_user_info(db: Session, username: str):
    return (
        db.query(views.UserInfo)
        .filter(views.UserInfo.username == username)
        .first()
    )

# Query view of user created recipes *
def get_created_recipes(db: Session, username: str):
    return (
        db.query(views.CreatedRecipes)
        .filter(views.CreatedRecipes.username == username)
        .all()
    )

# Query view of recipe with average rating *
def get_recipe_with_rating(db: Session, title: str):
    return (
        db.query(views.RecipeWithRating)
        .filter(views.RecipeWithRating.title == title)
        .first()
    )

# Query view of user pantry ingredients *
def get_pantry(db: Session, username: str):
    return (
        db.query(views.ShowPantry)
        .filter(views.ShowPantry.username == username)
        .all()
    )

# Query view of user saved recipes *
def get_saved_recipes(db: Session, username: str):
    return (
        db.query(views.SavedRecipes)
        .filter(views.SavedRecipes.username == username)
    )


# Procedures

# Call database proc for user login *
def user_login(
    db: Session,
    username: str,
    pword_hash: str
):
    result = db.execute(
        text("CALL user_login(:u, :p)"),
        {
            "u": username,
            "p": pword_hash
        }
    ).mappings().one()

    db.commit()

    return result

# Call database proc for creating user *
def create_user(
    db: Session,
    email: str,
    username: str,
    password_hash: str,
    fname: str,
    lname: str,
    middle_init: str | None
):
    result = db.execute(
        text("CALL create_new_user(:e, :u, :p, :f, :l, :m)"),
        {
            "e": email,
            "u": username,
            "p": password_hash,
            "f": fname,
            "l": lname,
            "m": middle_init,
        }
    ).mappings().one()

    db.commit()

    return result

# Call database proc for creating or updating recipe *
def create_or_update_recipe(
    db: Session,
    payload: pm.RecipeInfo
):
    ingredients = json.dumps(
        [ing.model_dump() for ing in payload.ingredients]
    )
    instructions = json.dumps(
        [ins.model_dump() for ins in payload.instructions]
    )
    db.execute(
        text("CALL create_or_update_recipe(:u, :r, :t, :d, :th, :cta, :ctu, :d, :s, :m, :c, :ing, :ins)"),
        {
            **payload.model_dump(exclude={payload.ingredients, payload.instructions}),
            "ing": ingredients,
            "ins": instructions
        }
    )
    db.commit()

# Call database proc for adding pantry ingredients *
def add_ingredient_to_pantry(
    db: Session,
    username: str,
    ingredient_name: str
):
    db.execute(
        text("CALL add_ingredient_to_pantry(:u, :i)"),
        {
            "u": username,
            "i": ingredient_name
        }
    )
    db.commit()

# Call database proc for deleting recipes *
def delete_recipe(
    db: Session,
    title: str
):
    db.execute(
        text("CALL delete_recipe(:t)"),
        {
            "t": title
        }
    )
    db.commit()

# Call database proc for rating recipes *
def rate_recipe(
    db: Session,
    username: str,
    title: str,
    rating: int
):
    db.execute(
        text("CALL rate_recipe(:u, :t, :r)"),
        {
            "u": username,
            "t": title,
            "r": rating
        }
    )
    db.commit()

# Call database proc for generating recipe feed *
def fetch_recipe_feed(
    db: Session,
    username: str
):
    result = db.execute(
        text("CALL recipe_feed(:u)"),
        {
            "u": username
        }
    )
    return result.mappings().all()

# Call database proc for removing pantry ingredients *
def remove_pantry_ingredient(
    db: Session,
    username: str,
    ingredient_name: str
):
    db.execute(
        text("CALL remove_pantry_ingredient(:u, :i)"),
        {
            "u": username,
            "i": ingredient_name
        }
    )
    db.commit()

# Call database proc for saving recipes *
def save_recipe(
    db: Session,
    username: str,
    title: str
):
    db.execute(
        text("CALL save_recipe(:u, :t)"),
        {
            "u": username,
            "t": title
        }
    )
    db.commit()

# -- Insert unsave recipe proc
def unsave_recipe(
        db: Session,
        payload: pm.UnsaveRecipe
):
    db.execute(
        text("CALL unsave_recipe(:u, :t)"),
        {
            **payload.model_dump()
        }
    )
    db.commit()


# Call database proc for search results *
def search_recipes(
    db: Session,
    search_term: str,
    sort_by: str
):
    result = db.execute(
        text("CALL search_recipes(:s, :so)"),
        {
            "s": search_term,
            "so": sort_by
        }
    )
    return result.mappings().all()

# Call database proc for fetching recipe details *
def full_recipe(
    db: Session,
    title: str
):
    conn = db.connection().connection  # raw DBAPI connection
    cursor = conn.cursor()

    cursor.execute("CALL show_full_recipe(%s)", (title,))

    # ---- First result set (recipe info)
    recipe = cursor.fetchone()

    # ---- Move to next result set
    cursor.nextset()

    # ---- Second result set (ingredients)
    instructions = cursor.fetchall()

    cursor.nextset()

    ingredients = cursor.fetchall()

    cursor.close()

    return {
        "recipe": recipe,
        "instructions": instructions,
        "ingredients": ingredients
    }