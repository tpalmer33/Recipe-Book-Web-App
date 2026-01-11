import pytest
from fastapi.testclient import TestClient
import main

client = TestClient(main.app)

def test_signup_path():
    body = {
            "email": "jd@gmail.com",
            "username": "jd1",
            "pword_hash": "pword",
            "fname": "John",
            "lname": "Doe",
            "middle_init": None
            }

    response = client.post("/signup", json=body)

    assert response.status_code == 200

def test_login_path():
    body1 = {
            "username": "tp",
            "password_hash": "password"
            }
    
    body2 = {
            "username": "jd1",
            "password_hash": "pwor"
            }

    response1 = client.post("/login", json=body1)
    response_data1 = response1.json()

    assert response1.status_code == 200

    assert response_data1["message"] == 'Successful login'

    response2 = client.post("/login", json=body2)
    response_data2 = response2.json()

    assert response2.status_code == 200

    assert response_data2["message"] == 'Invalid credentials'

def test_home_path():
    response = client.get("/home/tp")
    response_data = response.json()[0]

    assert response.status_code == 200

    assert 'recipe_id' in response_data
    assert 'title' in response_data
    assert 'thumbnail_url' in response_data
    assert 'matched_ingredients' in response_data
    assert 'matched_percentage' in response_data

def test_user_path():
    response = client.get("/user/tp")
    response_data = response.json()

    assert response.status_code == 200

    assert "email" in response_data
    assert "username" in response_data
    assert "fname" in response_data
    assert "lname" in response_data
    assert "middle_init" in response_data

def test_search_path():
    # Your JSON data (after being parsed into a Python list)
    response = client.get("/search/cheese/order/title")
    response_data = response.json()[0]

    # Check the status code
    assert response.status_code == 200

    assert "recipe_id" in response_data
    assert "title" in response_data
    assert "description" in response_data
    assert "thumbnail_url" in response_data
    assert "rating" in response_data
    assert "relevance_score" in response_data

def test_recipe_path():
    response = client.get("/recipe/grilled%20cheese")
    response_data = response.json()

    assert response.status_code == 200

    assert 'recipe' in response_data[0]
    assert 'instructions' in response_data[0]
    assert 'ingredients' in response_data[0]

    assert 'title' in response_data[1]
    assert 'avg_rating' in response_data[1]
    assert 'recipe_id' in response_data[1]

def test_saved_path():
    response = client.get("/saved/tp")
    response_data = response.json()[0]
    

    assert response.status_code == 200

    assert "username" in response_data
    assert "recipe_id" in response_data

def test_pantry_path():
    response = client.get("/pantry/tp")
    response_data = response.json()[0]

    assert response.status_code == 200

    assert "username" in response_data
    assert "ingredient_id" in response_data
    assert "name" in response_data
    assert "category" in response_data
    assert "calories" in response_data

def test_rate_path():
    body = {
            "username": "tp",
            "title": "grilled cheese",
            "rating": 3
            }
    
    response = client.put("/recipe", json=body)

    assert response.status_code == 200

def test_save_path():
    body = {
            "username": 'tp',
            "title": 'turkey sandwich'
            }
    response = client.post("/recipe", json=body)

    assert response.status_code == 200
    
def test_create_path():
    body = {
            "username": "tp",
            "recipe_id": None,
            "title": "scampi",
            "description": "",
            "thumbnail_url": "google.com",
            "cook_time_amount": 30,
            "cook_time_unit": "mins",
            "difficulty": "Easy",
            "servings": 1,
            "meal_type": "breakfast",
            "cuisine": "Italian",
            "ingredients": [
                {
                "name": "linguini",
                "quantity": "1 lb"
                }
            ],
            "instructions": [
                {
                "instruction": "Cook meal"
                }
            ]
            }
    response = client.post("/recipeform", json=body)

    assert response.status_code == 200

def test_update_path():
    body = {
            "username": "tp",
            "recipe_id": 12,
            "title": "scampi",
            "description": "",
            "thumbnail_url": "google.com",
            "cook_time_amount": 30,
            "cook_time_unit": "mins",
            "difficulty": "Easy",
            "servings": 1,
            "meal_type": "breakfast",
            "cuisine": "Italian",
            "ingredients": [
                {
                "name": "linguini",
                "quantity": "1 lb"
                }
            ],
            "instructions": [
                {
                "instruction": "Cook meal"
                }
            ]
            }
    response = client.put("/recipeform", json=body)

    assert response.status_code == 200
    
def test_remove_path():
    body = {
            "title": "scampi"
            }    
    
    response = client.delete("/recipeform", json=body)

    assert response.status_code == 200
    
def test_add_ingredient_path():
    body = {
            "username": "tp",
            "ingredient": "pasta"
            }
    response = client.post("/pantry", json=body)

    assert response.status_code == 200

def test_remove_ingredient_path():
    body = {
            "username": "tp",
            "ingredient": "pasta"
            }
    response = client.delete("/pantry", json=body)

    assert response.status_code == 200
    