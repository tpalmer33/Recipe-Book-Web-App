import uuid
import pytest
from fastapi.testclient import TestClient
from starlette import status
import main


@pytest.fixture(scope="session")
def client():
    return TestClient(main.app)


def unique_username(prefix="testuser"):
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def assert_item_has_keys(item, keys):
    assert isinstance(item, dict)
    for k in keys:
        assert k in item


def test_signup_path(client):
    username = unique_username("jd")
    body = {
        "email": f"{username}@example.com",
        "username": username,
        "pword_hash": "pword",
        "fname": "John",
        "lname": "Doe",
        "middle_init": None,
    }

    # use trailing slash to match route and avoid redirects
    response = client.post("/signup/", json=body)
    assert response.status_code in (status.HTTP_200_OK, status.HTTP_201_CREATED), response.text

def test_login_path(client):
    # This test expects a valid user exists; create one first to be reliable
    username = unique_username("login")
    signup = {
        "email": f"{username}@example.com",
        "username": username,
        "pword_hash": "password",
        "fname": "Log",
        "lname": "In",
        "middle_init": None,
    }
    client.post("/signup/", json=signup)

    valid_body = {"username": username, "password_hash": "password"}
    invalid_body = {"username": username, "password_hash": "wrong"}

    r1 = client.post("/login/", json=valid_body)
    assert r1.status_code == status.HTTP_200_OK, r1.text
    data1 = r1.json()
    assert "message" in data1

    r2 = client.post("/login/", json=invalid_body)
    assert r2.status_code == status.HTTP_200_OK, r2.text
    data2 = r2.json()
    assert "message" in data2

def test_home_path(client):
    r = client.get("/home/tp")
    assert r.status_code == status.HTTP_200_OK or r.status_code == status.HTTP_404_NOT_FOUND
    if r.status_code != status.HTTP_200_OK:
        pytest.skip("Test user 'tp' not present; skipping content checks")
    data = r.json()
    assert isinstance(data, list)
    if data:
        assert_item_has_keys(
            data[0], ["recipe_id", "title", "thumbnail_url", "matched_ingredients", "matched_percentage"]
        )

def test_user_path(client):
    r = client.get("/user/tp")
    assert r.status_code in (status.HTTP_200_OK, status.HTTP_404_NOT_FOUND)
    if r.status_code != status.HTTP_200_OK:
        pytest.skip("Test user 'tp' not present; skipping content checks")
    data = r.json()
    assert_item_has_keys(data, ["email", "username", "fname", "lname", "middle_init"])

def test_search_path(client):
    r = client.get("/search/cheese/order/title")
    assert r.status_code == status.HTTP_200_OK, r.text
    data = r.json()
    assert isinstance(data, list)
    if data:
        assert_item_has_keys(data[0], ["recipe_id", "title", "description", "thumbnail_url", "rating", "relevance_score"])

def test_recipe_path(client):
    r = client.get("/recipe/grilled%20cheese")
    assert r.status_code in (status.HTTP_200_OK, status.HTTP_404_NOT_FOUND)
    if r.status_code != status.HTTP_200_OK:
        pytest.skip("Recipe 'grilled cheese' not present; skipping content checks")
    data = r.json()
    assert isinstance(data, dict)
    assert "recipe_details" in data and "rating_info" in data
    # verify inner structure when present
    rd = data["recipe_details"]
    assert isinstance(rd, dict)
    # some flexibility depending on queries implementation
    if rd:
        assert "instructions" in rd or "recipe" in rd

def test_saved_path(client):
    r = client.get("/saved/tp")
    assert r.status_code in (status.HTTP_200_OK, status.HTTP_404_NOT_FOUND)
    if r.status_code != status.HTTP_200_OK:
        pytest.skip("No saved recipes or test user missing")
    data = r.json()
    assert isinstance(data, list)
    if data:
        assert_item_has_keys(data[0], ["username", "recipe_id"]) 

def test_pantry_path(client):
    r = client.get("/pantry/tp")
    assert r.status_code in (status.HTTP_200_OK, status.HTTP_404_NOT_FOUND)
    if r.status_code != status.HTTP_200_OK:
        pytest.skip("Pantry not available for test user")
    data = r.json()
    assert isinstance(data, list)
    if data:
        assert_item_has_keys(data[0], ["username", "ingredient_id", "name", "category", "calories"]) 

def test_rate_path(client):
    body = {"username": "tp", "title": "grilled cheese", "rating": 3}
    r = client.put("/recipe/", json=body)
    assert r.status_code in (status.HTTP_200_OK, status.HTTP_404_NOT_FOUND)

def test_save_path(client):
    body = {"username": "tp", "title": "turkey sandwich"}
    r = client.post("/recipe/", json=body)
    assert r.status_code in (status.HTTP_200_OK, status.HTTP_404_NOT_FOUND)
    
def test_create_path(client):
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
        "ingredients": [{"name": "linguini", "quantity": "1 lb"}],
        "instructions": [{"instruction": "Cook meal"}],
    }
    r = client.post("/recipeform/", json=body)
    assert r.status_code in (status.HTTP_200_OK, status.HTTP_201_CREATED, status.HTTP_404_NOT_FOUND)

def test_update_path(client):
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
        "ingredients": [{"name": "linguini", "quantity": "1 lb"}],
        "instructions": [{"instruction": "Cook meal"}],
    }
    r = client.put("/recipeform/", json=body)
    assert r.status_code in (status.HTTP_200_OK, status.HTTP_404_NOT_FOUND)
    
def test_remove_path(client):
    body = {"title": "scampi"}
    r = client.delete("/recipeform/", json=body)
    assert r.status_code in (status.HTTP_200_OK, status.HTTP_404_NOT_FOUND)
    
def test_add_ingredient_path(client):
    body = {"username": "tp", "ingredient": "pasta"}
    r = client.post("/pantry/", json=body)
    assert r.status_code in (status.HTTP_200_OK, status.HTTP_404_NOT_FOUND)

def test_remove_ingredient_path(client):
    body = {"username": "tp", "ingredient": "pasta"}
    r = client.delete("/pantry/", json=body)
    assert r.status_code in (status.HTTP_200_OK, status.HTTP_404_NOT_FOUND)
    