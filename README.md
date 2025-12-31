# To-Do List Application

A RESTful API-based task management system built with FastAPI.

## Features

- ✅ Full CRUD operations for tasks
- ✅ RESTful API with automatic documentation
- ✅ Web interface with HTML templates
- ✅ Raw SQL queries (no ORM)
- ✅ Logging and exception handling
- ✅ Automated tests

## Requirements

- Python 3.8+
- pip

## Installation
```bash
# Clone repository
git clone <your-repo-url>
cd todo-list-app

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Running the Application
```bash
python main.py
```

Access the application:
- **Web Interface**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API Docs (ReDoc)**: http://localhost:8000/redoc

## API Endpoints

### Base URL: `/api`

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/tasks` | Create a new task |
| GET | `/tasks` | Get all tasks (supports `?status=pending` or `?status=completed` filter) |
| GET | `/tasks/{id}` | Get a specific task |
| PUT | `/tasks/{id}` | Update a task (partial updates supported) |
| DELETE | `/tasks/{id}` | Delete a task |

### Request/Response Examples

**Create Task:**
```json
POST /api/tasks
{
  "title": "Complete assignment",
  "description": "Finish Python project",
  "due_date": "2025-12-31",
  "status": "pending"
}
```

**Response (201):**
```json
{
  "id": 1,
  "title": "Complete assignment",
  "description": "Finish Python project",
  "due_date": "2025-12-31",
  "status": "pending",
  "created_at": "2025-12-31T10:30:00"
}
```

**Update Task (Partial):**
```json
PUT /api/tasks/1
{
  "status": "completed"
}
```

## Running Tests
```bash
pytest tests/test_api.py -v
```

## Project Structure
```
todo-list-app/
├── app/
│   ├── database.py       # Database operations (raw SQL)
│   ├── models.py         # Pydantic models
│   └── logger.py         # Logging configuration
├── templates/
│   ├── index.html        # Home page
│   ├── add_task.html     # Add task form
│   └── edit_task.html    # Edit task form
├── tests/
│   └── test_api.py       # API tests
├── main.py               # Application entry point
├── requirements.txt      # Dependencies
└── README.md            # This file
```

## Database Schema
```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    due_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('pending', 'completed')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Technology Stack

- **Framework**: FastAPI
- **Database**: SQLite (Raw SQL - No ORM)
- **Testing**: pytest
- **Templates**: Jinja2

## Notes

- All database operations use raw SQL queries as per requirements
- API documentation is automatically generated at `/docs`
- Logs are written to `app.log`
- Database file: `tasks.db` (auto-created)

## Author

[Your Name]  
Submission for Pelocal Fintech Pvt. Ltd. - Python Developer Assignment
