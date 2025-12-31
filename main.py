import socket
from fastapi import FastAPI, Request, HTTPException, status, Query
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
import uvicorn

from app.database import Database
from app.models import Task, TaskCreate, TaskUpdate
from app.logger import logger

app = FastAPI(
    title="To-Do List API",
    description="RESTful API for managing tasks with CRUD operations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")
db = Database()


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.error(f"HTTP error: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.critical(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )


@app.get("/health")
async def health_check():
   
    try:
        logger.info("Health check requested")
        return {
            "status": "healthy",
            "version": "1.0.0",
            "service": "To-Do List API"
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Service unhealthy")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
   
    try:
        logger.info("Rendering home page")
        tasks = db.get_all_tasks()
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "tasks": tasks}
        )
    except Exception as e:
        logger.error(f"Error rendering home page: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to load tasks")

@app.get("/add", response_class=HTMLResponse)
async def add_task_page(request: Request):
    
    try:
        logger.info("Rendering add task page")
        return templates.TemplateResponse(
            "add_task.html",
            {"request": request}
        )
    except Exception as e:
        logger.error(f"Error rendering add task page: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to load page")

@app.get("/edit", response_class=HTMLResponse)
async def edit_task_page(request: Request, id: int = Query(..., description="Task ID")):
  
    try:
        logger.info(f"Rendering edit task page for task ID: {id}")
        task = db.get_task_by_id(id)
        if not task:
            logger.warning(f"Task not found: {id}")
            raise HTTPException(status_code=404, detail="Task not found")
        
        return templates.TemplateResponse(
            "edit_task.html",
            {"request": request, "task_id": id}
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error rendering edit task page: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to load page")


@app.post("/api/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate):

    try:
        logger.info(f"Creating new task: {task.title}")
        task_id = db.create_task(task)
        created_task = db.get_task_by_id(task_id)
        
        if not created_task:
            logger.error(f"Failed to retrieve created task with ID: {task_id}")
            raise HTTPException(status_code=500, detail="Task created but failed to retrieve")
        
        logger.info(f"Task created successfully with ID: {task_id}")
        return created_task
    except ValueError as e:
        logger.warning(f"Validation error creating task: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating task: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to create task")

@app.get("/api/tasks", response_model=List[Task])
async def get_tasks(status_filter: Optional[str] = Query(None, alias="status", description="Filter by status: 'pending' or 'completed'")):

    try:
        logger.info(f"Retrieving tasks with filter: {status_filter}")
        
        if status_filter and status_filter not in ["pending", "completed"]:
            logger.warning(f"Invalid status filter: {status_filter}")
            raise HTTPException(
                status_code=400,
                detail="Status must be 'pending' or 'completed'"
            )
        
        tasks = db.get_all_tasks(status_filter)
        logger.info(f"Retrieved {len(tasks)} tasks")
        return tasks
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving tasks: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to retrieve tasks")

@app.get("/api/tasks/{task_id}", response_model=Task)
async def get_task(task_id: int):

    try:
        logger.info(f"Retrieving task with ID: {task_id}")
        task = db.get_task_by_id(task_id)
        
        if not task:
            logger.warning(f"Task not found: {task_id}")
            raise HTTPException(status_code=404, detail="Task not found")
        
        logger.info(f"Task retrieved: {task_id}")
        return task
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving task {task_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to retrieve task")

@app.put("/api/tasks/{task_id}", response_model=Task)
async def update_task(task_id: int, task: TaskUpdate):

    try:
        logger.info(f"Updating task: {task_id}")
        
        existing_task = db.get_task_by_id(task_id)
        if not existing_task:
            logger.warning(f"Task not found for update: {task_id}")
            raise HTTPException(status_code=404, detail="Task not found")
        
        success = db.update_task(task_id, task)
        if not success:
            logger.error(f"Failed to update task: {task_id}")
            raise HTTPException(status_code=500, detail="Failed to update task")
        
        updated_task = db.get_task_by_id(task_id)
        logger.info(f"Task updated successfully: {task_id}")
        return updated_task
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"Validation error updating task {task_id}: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating task {task_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to update task")

@app.delete("/api/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int):

    try:
        logger.info(f"Deleting task: {task_id}")
        
        existing_task = db.get_task_by_id(task_id)
        if not existing_task:
            logger.warning(f"Task not found for deletion: {task_id}")
            raise HTTPException(status_code=404, detail="Task not found")
        
        success = db.delete_task(task_id)
        if not success:
            logger.error(f"Failed to delete task: {task_id}")
            raise HTTPException(status_code=500, detail="Failed to delete task")
        
        logger.info(f"Task deleted successfully: {task_id}")
        return None
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting task {task_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to delete task")


if __name__ == "__main__":
    PORT = 8000
    
    
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
    except Exception:
        local_ip = "Unable to detect IP"
    
 
    logger.info(f"Local access:")
    logger.info(f"  - http://localhost:{PORT}")
    logger.info(f"  - http://127.0.0.1:{PORT}")
    logger.info("")
    logger.info(f"Network access (share this with others):")
    logger.info(f"  - http://{local_ip}:{PORT}")
    logger.info("")
    logger.info(f"API Documentation:")
    logger.info(f"  - Swagger UI: http://localhost:{PORT}/docs")
    logger.info(f"  - ReDoc: http://localhost:{PORT}/redoc")
    logger.info("")
    logger.info(f"Health Check:")
    logger.info(f"  - http://localhost:{PORT}/health")
   
    
    
    uvicorn.run(
        app, 
        host="0.0.0.0",  
        port=PORT,
        log_level="info"
    )