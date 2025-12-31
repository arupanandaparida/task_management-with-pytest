import pytest
from fastapi.testclient import TestClient
from main import app  
from app.database import Database
import time
import gc
import os

client = TestClient(app)


TEST_DB = "test_tasks.db"


@pytest.fixture(scope="function")
def clean_db():

    gc.collect()
    
  
    time.sleep(0.05)
    

    if os.path.exists(TEST_DB):
        try:
            os.remove(TEST_DB)
        except PermissionError:
           
            time.sleep(0.1)
            try:
                os.remove(TEST_DB)
            except PermissionError:
                pass
    
   
    db = Database(TEST_DB)
    yield db
    
  
    gc.collect()
    time.sleep(0.05)
    
   
    try:
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)
    except PermissionError:
        pass  

@pytest.fixture(autouse=True)
def setup_test_db(monkeypatch, clean_db):
    
    monkeypatch.setattr("main.db", clean_db)

def test_health_check():
 
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == "1.0.0"

def test_create_task():
   
    response = client.post(
        "/api/tasks",
        json={
            "title": "Test Task",
            "description": "Test Description",
            "due_date": "2025-12-31",
            "status": "pending"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["description"] == "Test Description"
    assert data["status"] == "pending"
    assert data["due_date"] == "2025-12-31"
    assert "id" in data
    assert "created_at" in data

def test_create_task_minimal():

    response = client.post(
        "/api/tasks",
        json={
            "title": "Minimal Task",
            "due_date": "2025-12-31",
            "status": "pending"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Minimal Task"
    assert data["description"] is None or data["description"] == ""

def test_create_task_missing_title():
  
    response = client.post(
        "/api/tasks",
        json={
            "description": "No title",
            "due_date": "2025-12-31",
            "status": "pending"
        }
    )
    assert response.status_code == 422  

def test_create_task_missing_due_date():
   
    response = client.post(
        "/api/tasks",
        json={
            "title": "No due date",
            "status": "pending"
        }
    )
    assert response.status_code == 422

def test_create_task_missing_status():

    response = client.post(
        "/api/tasks",
        json={
            "title": "No status",
            "due_date": "2025-12-31"
        }
    )
    assert response.status_code == 422

def test_create_task_invalid_status():
  
    response = client.post(
        "/api/tasks",
        json={
            "title": "Test",
            "due_date": "2025-12-31",
            "status": "invalid_status"
        }
    )
    assert response.status_code == 422 or response.status_code == 400

def test_create_task_invalid_date_format():
    
    response = client.post(
        "/api/tasks",
        json={
            "title": "Test",
            "due_date": "invalid-date",
            "status": "pending"
        }
    )
    assert response.status_code == 422 or response.status_code == 400

def test_get_all_tasks():
  
    # Create test tasks
    client.post("/api/tasks", json={
        "title": "Task 1",
        "due_date": "2025-12-31",
        "status": "pending"
    })
    client.post("/api/tasks", json={
        "title": "Task 2",
        "due_date": "2025-12-31",
        "status": "completed"
    })
    
    response = client.get("/api/tasks")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2
    assert isinstance(data, list)

def test_get_all_tasks_empty():

    response = client.get("/api/tasks")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_get_tasks_with_pending_filter():

    client.post("/api/tasks", json={
        "title": "Task 1",
        "due_date": "2025-12-31",
        "status": "pending"
    })
    client.post("/api/tasks", json={
        "title": "Task 2",
        "due_date": "2025-12-31",
        "status": "completed"
    })
    
    response = client.get("/api/tasks?status=pending")
    assert response.status_code == 200
    data = response.json()
    assert all(task["status"] == "pending" for task in data)

def test_get_tasks_with_completed_filter():
    
    client.post("/api/tasks", json={
        "title": "Task 1",
        "due_date": "2025-12-31",
        "status": "pending"
    })
    client.post("/api/tasks", json={
        "title": "Task 2",
        "due_date": "2025-12-31",
        "status": "completed"
    })
    
    response = client.get("/api/tasks?status=completed")
    assert response.status_code == 200
    data = response.json()
    assert all(task["status"] == "completed" for task in data)

def test_get_tasks_with_invalid_filter():
  
    response = client.get("/api/tasks?status=invalid")
    assert response.status_code == 400

def test_get_task_by_id():
 
    create_response = client.post(
        "/api/tasks",
        json={
            "title": "Test Task",
            "due_date": "2025-12-31",
            "status": "pending"
        }
    )
    assert create_response.status_code == 201
    task_id = create_response.json()["id"]
    
    response = client.get(f"/api/tasks/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == "Test Task"

def test_get_nonexistent_task():
 
    response = client.get("/api/tasks/99999")
    assert response.status_code == 404
    data = response.json()
    assert "error" in data

def test_get_task_invalid_id():
   
    response = client.get("/api/tasks/invalid")
    assert response.status_code == 422

def test_update_task():
    """Test updating a task"""
    create_response = client.post(
        "/api/tasks",
        json={
            "title": "Original Title",
            "due_date": "2025-12-31",
            "status": "pending"
        }
    )
    task_id = create_response.json()["id"]
    
    response = client.put(
        f"/api/tasks/{task_id}",
        json={
            "title": "Updated Title",
            "status": "completed"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["status"] == "completed"

def test_update_task_partial():
    
    create_response = client.post(
        "/api/tasks",
        json={
            "title": "Original Title",
            "description": "Original Description",
            "due_date": "2025-12-31",
            "status": "pending"
        }
    )
    task_id = create_response.json()["id"]
    
    # Update only status
    response = client.put(
        f"/api/tasks/{task_id}",
        json={"status": "completed"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Original Title" 
    assert data["status"] == "completed" 

def test_update_task_invalid_status():
   
    create_response = client.post(
        "/api/tasks",
        json={
            "title": "Test",
            "due_date": "2025-12-31",
            "status": "pending"
        }
    )
    task_id = create_response.json()["id"]
    
    response = client.put(
        f"/api/tasks/{task_id}",
        json={"status": "invalid_status"}
    )
    assert response.status_code == 422 or response.status_code == 400

def test_update_nonexistent_task():
    """Test updating non-existent task"""
    response = client.put(
        "/api/tasks/99999",
        json={"title": "Test"}
    )
    assert response.status_code == 404

def test_delete_task():
    """Test deleting a task"""
    create_response = client.post(
        "/api/tasks",
        json={
            "title": "To Delete",
            "due_date": "2025-12-31",
            "status": "pending"
        }
    )
    task_id = create_response.json()["id"]
    
    response = client.delete(f"/api/tasks/{task_id}")
    assert response.status_code == 204
    

    get_response = client.get(f"/api/tasks/{task_id}")
    assert get_response.status_code == 404

def test_delete_nonexistent_task():
   
    response = client.delete("/api/tasks/99999")
    assert response.status_code == 404

def test_delete_task_invalid_id():
    
    response = client.delete("/api/tasks/invalid")
    assert response.status_code == 422

def test_task_lifecycle():

    create_response = client.post(
        "/api/tasks",
        json={
            "title": "Lifecycle Task",
            "description": "Testing full lifecycle",
            "due_date": "2025-12-31",
            "status": "pending"
        }
    )
    assert create_response.status_code == 201
    task_id = create_response.json()["id"]
    

    read_response = client.get(f"/api/tasks/{task_id}")
    assert read_response.status_code == 200
    assert read_response.json()["title"] == "Lifecycle Task"
    

    update_response = client.put(
        f"/api/tasks/{task_id}",
        json={"status": "completed"}
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "completed"
    

    delete_response = client.delete(f"/api/tasks/{task_id}")
    assert delete_response.status_code == 204

    verify_response = client.get(f"/api/tasks/{task_id}")
    assert verify_response.status_code == 404

def test_multiple_tasks_operations():

    tasks = []
    for i in range(5):
        response = client.post(
            "/api/tasks",
            json={
                "title": f"Task {i}",
                "due_date": "2025-12-31",
                "status": "pending" if i % 2 == 0 else "completed"
            }
        )
        assert response.status_code == 201
        tasks.append(response.json()["id"])
    

    response = client.get("/api/tasks")
    assert response.status_code == 200
    assert len(response.json()) >= 5
    

    response = client.get("/api/tasks?status=pending")
    assert response.status_code == 200
    pending_tasks = response.json()
    assert all(task["status"] == "pending" for task in pending_tasks)