
---

# Recipe Book Backend API

A scalable backend service for a recipe-sharing web application, built with **FastAPI**, **SQLAlchemy**, and **MySQL**. This API supports user authentication, recipe discovery, pantry management, and recipe creation using a **hybrid database access model** that combines stored procedures, views, and ORM-based reads.

---

## Features

* **User Authentication**

  * User signup and login with credential validation
* **Recipe Discovery**

  * Personalized recipe feed
  * Search and sorting functionality
  * Full recipe detail retrieval with ratings
* **Recipe Management**

  * Create, update, delete recipes
  * Rate and save recipes
* **Pantry Management**

  * Add and remove ingredients
  * Fetch user pantry contents
* **Optimized Database Access**

  * Stored procedures for write-heavy operations
  * Read-only database views mapped to ORM models
  * JSON-based payloads for batch operations

---

## Tech Stack

| Layer           | Technology                                 |
| --------------- | ------------------------------------------ |
| API Framework   | FastAPI                                    |
| Language        | Python                                     |
| Database        | MySQL                                      |
| ORM             | SQLAlchemy                                 |
| Data Validation | Pydantic                                   |
| Server          | Uvicorn                                    |
| Concurrency     | Threadpool execution for blocking DB calls |

---

## Environment Configuration

This project uses environment variables for sensitive configuration.

### `.env` (not committed)

```env
DB_HOST=localhost
DB_USER=your_user
DB_PASSWORD=your_password
DB_NAME=recipebook
```

### `.env.example`

```env
DB_HOST=
DB_USER=
DB_PASSWORD=
DB_NAME=
```

Load environment variables using `python-dotenv`.

---

## Running the Application

### Install dependencies

```bash
pip install -r requirements.txt
```

### Start the server

```bash
uvicorn FastAPI.main:app --reload
```

### Access API docs

* Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
* ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## API Endpoints (Overview)

### Authentication

* `POST /signup/` – Create a new user
* `POST /login/` – Authenticate user credentials

### User & Feed

* `GET /home/{username}` – Personalized recipe feed
* `GET /user/{username}` – Fetch user profile info

### Recipes

* `GET /recipe/{title}` – Full recipe details
* `PUT /recipe/` – Rate a recipe
* `POST /recipe/` – Save a recipe
* `POST /recipeform/` – Create recipe
* `PUT /recipeform/` – Update recipe
* `DELETE /recipeform/` – Delete recipe

### Pantry

* `GET /pantry/{username}` – View pantry contents
* `POST /pantry/` – Add ingredient
* `DELETE /pantry/` – Remove ingredient

---

## Database Design Philosophy

This backend uses a **hybrid database architecture**:

* **Stored Procedures**

  * All writes (create, update, delete)
  * Enforce business logic at the database layer
  * Reduce application-side complexity
* **Database Views**

  * Pre-joined, read-only representations
  * Optimized for fast API reads
* **ORM Models**

  * Used for validation and serialization
  * Mapped to both tables and views

This approach improves performance, consistency, and scalability.

---

## Async Safety

* FastAPI routes are asynchronous
* SQLAlchemy ORM is synchronous
* Blocking database operations are executed safely using:

  ```python
  fastapi.concurrency.run_in_threadpool
  ```

This prevents event loop blocking while maintaining ORM stability.

---

## Error Handling & Validation

* Request and response validation via **Pydantic**
* Strict response models to prevent silent API bugs
* Clear HTTP error responses using FastAPI exceptions

---

## Future Improvements

* JWT-based authentication & authorization
* Pagination for feeds and searches
* Rate limiting on auth routes
* Cloud deployment (AWS/GCP)
* CI/CD pipeline with automated tests

---

## 👨‍💻 Author

**Trey Palmer**
Computer Science (B.S.) – Georgia State University
Backend / Software Engineering Focus

---
