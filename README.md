# FastAPI Blog

FastAPI Blog is a small backend API for users and blog posts.

It supports:

- User registration and login
- JWT access tokens
- Reading, updating, and deleting users
- Creating posts as the authenticated user
- Reading posts by ID
- Updating and soft-deleting posts owned by the authenticated user
- Swagger UI testing through FastAPI's built-in `/docs` page

## Technologies Used

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- JWT tokens through PyJWT
- Password hashing through `pwdlib`

## Project Structure

```text
.
├── crud/
│   ├── post.py
│   └── user.py
├── models/
│   ├── post.py
│   └── user.py
├── routers/
│   ├── auth.py
│   ├── post.py
│   ├── user.py
│   └── web.py
├── schemas/
│   ├── post.py
│   └── user.py
├── services/
│   ├── auth.py
│   └── slug.py
├── tests/
├── config.py
├── database.py
├── main.py
├── .env.example
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Important Files

- `main.py`: Creates the FastAPI app and registers routers.
- `database.py`: Configures the SQLite database and database session.
- `models/user.py`: SQLAlchemy user table model.
- `models/post.py`: SQLAlchemy post table model.
- `schemas/user.py`: Pydantic request and response schemas for users and auth.
- `schemas/post.py`: Pydantic request and response schemas for posts.
- `crud/user.py`: Database functions for users.
- `crud/post.py`: Database functions for posts.
- `routers/auth.py`: Register and login endpoints.
- `routers/user.py`: User API endpoints.
- `routers/post.py`: Post API endpoints.
- `services/auth.py`: Password hashing, JWT creation, and current-user authentication.
- `services/slug.py`: Slug generation for post titles.

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

## Environment Variables

Settings are read from environment variables or a `.env` file (see `config.py`).

```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(32))"  # paste the result as SECRET_KEY
```

| Variable | Required | Default | Description |
|---|---|---|---|
| `SECRET_KEY` | yes | - | Key used to sign JWT tokens |
| `DATABASE_URL` | no | `sqlite:///./blog.db` | SQLAlchemy database URL |
| `ALGORITHM` | no | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_DAYS` | no | `14` | Token lifetime |

The `.env` file and `blog.db` are git-ignored and must never be committed.

## Running Tests

```bash
pip install -r requirements-dev.txt
pytest
```

Tests use an in-memory SQLite database, so they never touch `blog.db`.

## Database Configuration

The project uses SQLite by default (`DATABASE_URL=sqlite:///./blog.db`). The `blog.db` file is created locally and is not stored in git.

Tables are created automatically when the app starts:

```python
Base.metadata.create_all(bind=engine)
```

This is useful for development. In a production app, database migrations are usually handled with a migration tool such as Alembic.

## Running The Project

Start the app with Uvicorn:

```bash
uvicorn main:app --reload
```

Then open:

```text
http://localhost:8000/docs
```

FastAPI also provides ReDoc:

```text
http://localhost:8000/redoc
```

## Authentication Flow

The project uses JWT bearer authentication.

The flow is:

1. Register a user with `POST /auth/register`.
2. Login with `POST /auth/login`.
3. The backend returns an `access_token`.
4. Send the token in the `Authorization` header.
5. Protected endpoints decode the JWT.
6. The JWT `sub` value is used as the current user's ID.
7. The backend loads that user from the database.
8. Protected actions use the authenticated user's ID.

Authorization header format:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

For post creation, the client does not send `author_id`. The backend gets the author from the JWT:

```python
author_id = current_user.id
```

This prevents clients from creating posts as another user.

## Testing Authentication In Swagger UI

Use this exact flow in Swagger UI:

1. Open `http://localhost:8000/docs`.
2. Run `POST /auth/register` if you do not already have a user.
3. Run `POST /auth/login` with your email and password.
4. Copy the `access_token` from the login response.
5. Click the `Authorize` button near the top of Swagger UI.
6. Paste the token into the bearer token field.
7. Confirm authorization.
8. Run `POST /posts`.

You only need to paste the token value. Swagger UI will send it as a bearer token in the `Authorization` header.

## API Endpoints

### Register User

```http
POST /auth/register
```

Creates a new user account.

Request body:

```json
{
  "full_name": "John Doe",
  "username": "johndoe",
  "email": "john@example.com",
  "profile_image": null,
  "password": "secret123"
}
```

Success:

```http
201 Created
```

Possible errors:

- `400 Bad Request`: Email already registered.
- `400 Bad Request`: Username already taken.
- `422 Unprocessable Entity`: Request body validation failed.

### Login User

```http
POST /auth/login
```

Logs in a user and returns a JWT access token.

Request body:

```json
{
  "email": "john@example.com",
  "password": "secret123"
}
```

Success:

```http
200 OK
```

Response body:

```json
{
  "access_token": "jwt-token-here",
  "token_type": "bearer"
}
```

Possible errors:

- `401 Unauthorized`: Invalid email.
- `401 Unauthorized`: Password is incorrect.
- `403 Forbidden`: User account is inactive.
- `422 Unprocessable Entity`: Request body validation failed.

### Get All Users

```http
GET /users/
```

Returns all users. Authentication is not currently required.

### Get User By ID

```http
GET /users/{user_id}
```

Returns one user by UUID. Authentication is not currently required.

Possible errors:

- `404 Not Found`: User not found.
- `422 Unprocessable Entity`: Invalid UUID.

### Get User By Email

```http
GET /users/email/{email}
```

Returns one user by email. Authentication is not currently required.

Possible errors:

- `404 Not Found`: User not found.

### Get User By Username

```http
GET /users/username/{username}
```

Returns one user by username. Authentication is not currently required.

Possible errors:

- `404 Not Found`: User not found.

### Update User

```http
PATCH /users/{user_id}
```

Partially updates a user. Only fields sent in the request body are changed.

Authentication is not currently required.

Request body:

```json
{
  "full_name": "John Updated",
  "username": "johnupdated",
  "email": "john.updated@example.com",
  "profile_image": "/static/profile_pics/default.jpeg"
}
```

All fields are optional.

Possible errors:

- `400 Bad Request`: Email already registered.
- `400 Bad Request`: Username already taken.
- `404 Not Found`: User not found.
- `422 Unprocessable Entity`: Request body validation failed.

### Delete User

```http
DELETE /users/{user_id}
```

Deletes a user from the database. Authentication is not currently required.

Success:

```http
200 OK
```

The response body contains the deleted user data.

Possible errors:

- `404 Not Found`: User not found.
- `422 Unprocessable Entity`: Invalid UUID.

## Post Endpoints

### Create Post

```http
POST /posts
```

Creates a post for the authenticated user.

Authentication is required.

Request header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Request body:

```json
{
  "title": "My First Blog Post",
  "content": "This is the full content of my first blog post.",
  "image_url": null
}
```

Important behavior:

- The client does not send `author_id`.
- The backend reads the current user from the JWT.
- The new post gets `author_id = current_user.id`.
- A slug is generated from the title.
- If the slug already exists, the backend adds a number to keep it unique.

Success:

```http
201 Created
```

Possible errors:

- `401 Unauthorized`: Missing or invalid bearer token.
- `403 Forbidden`: Authenticated user account is inactive.
- `422 Unprocessable Entity`: Request body validation failed.

### Read Post By ID

```http
GET /posts/{post_id}
```

Returns one post by UUID. Authentication is not required.

Soft-deleted posts are not returned.

Possible errors:

- `404 Not Found`: Post not found.
- `422 Unprocessable Entity`: Invalid UUID.

### Update Post By ID

```http
PATCH /posts/{post_id}
```

Partially updates a post. Authentication is required.

Only the owner of the post can update it.

Request header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Request body:

```json
{
  "title": "Updated Blog Post Title",
  "content": "This is the updated blog post content.",
  "image_url": "/static/images/post-cover.jpg"
}
```

All fields are optional.

Important behavior:

- Soft-deleted posts cannot be updated.
- Fields not sent in the request body stay unchanged.
- If the title is changed, the slug is regenerated.

Possible errors:

- `401 Unauthorized`: Missing or invalid bearer token.
- `403 Forbidden`: The current user does not own the post, or the account is inactive.
- `404 Not Found`: Post not found.
- `422 Unprocessable Entity`: Request body validation failed.

### Delete Post By ID

```http
DELETE /posts/{post_id}
```

Soft-deletes a post. Authentication is required.

Only the owner of the post can delete it.

Request header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Important behavior:

- The database row is not removed.
- The backend sets `post.is_deleted = True`.
- Already-deleted posts are treated as not found.

Success:

```http
204 No Content
```

Possible errors:

- `401 Unauthorized`: Missing or invalid bearer token.
- `403 Forbidden`: The current user does not own the post, or the account is inactive.
- `404 Not Found`: Post not found.
- `422 Unprocessable Entity`: Invalid UUID.

## Quick Swagger Test For Authenticated Post Creation

1. Start the server:

```bash
uvicorn main:app --reload
```

2. Open:

```text
http://localhost:8000/docs
```

3. Register a user with `POST /auth/register`.

4. Login with `POST /auth/login`.

5. Copy the `access_token`.

6. Click Swagger UI's `Authorize` button.

7. Paste the token.

8. Run `POST /posts`.

9. Confirm that the response contains the logged-in user's ID as `author_id`.

## Curl Examples

### Register

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Doe",
    "username": "johndoe",
    "email": "john@example.com",
    "profile_image": null,
    "password": "secret123"
  }'
```

### Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "secret123"
  }'
```

### Create An Authenticated Post

Replace `YOUR_ACCESS_TOKEN` with the token returned by login.

```bash
curl -X POST http://localhost:8000/posts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "title": "My First Blog Post",
    "content": "This is the full content of my first blog post.",
    "image_url": null
  }'
```

### Read A Post

```bash
curl http://localhost:8000/posts/1f9b79cc-6381-42bb-a14f-d0c8b8ad63aa
```

### Update A Post

```bash
curl -X PATCH http://localhost:8000/posts/1f9b79cc-6381-42bb-a14f-d0c8b8ad63aa \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "title": "Updated Blog Post Title"
  }'
```

### Delete A Post

```bash
curl -X DELETE http://localhost:8000/posts/1f9b79cc-6381-42bb-a14f-d0c8b8ad63aa \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Notes About Current Implementation

- Post creation, update, and delete are protected by JWT bearer authentication.
- User update and delete endpoints are currently not protected.
- Post delete is a soft delete.
- User delete is a database delete.
- The app uses SQLite by default and creates tables automatically at startup.
