## Async Twitter-like Backend API

A high-performance asynchronous REST API service (similar to Twitter) with support for real-time interactions, 
media files, and containerization. 
The project is designed with high availability and efficient database performance under heavy load in mind.

## 🛠 Technology Stack
* ** Framework: FastAPI (Asyncio)
* ** ORM & Database: SQLAlchemy 2.0 (Asynchronous), PostgreSQL (asyncpg driver)
* ** Migrations: Alembic (Asynchronous templates)
* ** Testing: Pytest (Asynchronous client, pytest-asyncio)
* ** Containerization: Docker, Docker Compose


## 🏗 Architecture & Optimization
* ** Asynchronous Core: The entire request processing pipeline, from the router to the database driver, 
is implemented using non-blocking asynchronous operations.
* ** PostgreSQL Query Optimization: Advanced SQLAlchemy relationship loading strategies (joinedload / selectinload)
are used to completely eliminate N+1 query problems when generating tweet feeds and user profiles.
* ** Data Integrity: Composite unique constraints (UniqueConstraint) 
are configured at the database level to prevent duplicate likes and repeated follow relationships.
* ** Validation & Security: API Key-based authentication is implemented using custom Dependency Injection in FastAPI. 
All incoming data is fully validated using Pydantic v2.


## 🚦 API Endpoints
### Users & Relationships
*   "GET /api/users/me" — Get the current user's profile
*   "GET /api/users/{id} — View detailed user information
*   "POST/DELETE /api/users/{id}/follow" — Follow/unfollow a user asynchronously

### Tweets & Interactions
*   "POST /api/tweets" — Create a tweet with support for attached media files
*   "GET /api/tweets" — Get an optimized feed with flexible sorting (popular, newest)
*   "DELETE /api/tweets/{id}" — Delete a tweet with custom access control
*   "POST/DELETE /api/tweets/{id}/likes" — Like/unlike a tweet

### Media
*  "POST /api/medias" — Asynchronously upload files (.jpg, .png, .mp4) with extension validation


## 🚀 Quick Start (Docker)
1.  Clone the repository:
'''bash
git clone <your_repo_url>
cd twitter-backend'''

2.  Create a .env configuration file:
'''env
DATABASE_URL=postgresql+asyncpg://user:password@db:5432/dbname
'''

3.  Start the project in the background:
'''bash
docker-compose up -d --build'''

## 🧪 Testing & Code Quality

The project is covered by integration and unit tests using an isolated PostgreSQL test database.

Run tests and generate coverage metrics:
'''bash
pytest --cov=routes
'''