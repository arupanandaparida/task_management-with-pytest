import sqlite3
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.models import Task, TaskCreate, TaskUpdate
from app.logger import logger

class Database:
    def __init__(self, db_name: str = "tasks.db"):
        self.db_name = db_name
        self._init_db()
    
    def _get_connection(self):
     
        try:
            conn = sqlite3.connect(self.db_name, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as e:
            logger.error(f"Database connection error: {str(e)}")
            raise
    
    def _init_db(self):
   
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    due_date TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('pending', 'completed')),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
            conn.close()
            logger.info("Database initialized successfully")
        except sqlite3.Error as e:
            logger.error(f"Database initialization error: {str(e)}")
            raise
    
    def create_task(self, task: TaskCreate) -> int:
    
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO tasks (title, description, due_date, status)
                VALUES (?, ?, ?, ?)
            """, (task.title, task.description, task.due_date, task.status))
            
            task_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            logger.info(f"Task created with ID: {task_id}")
            return task_id
        except sqlite3.Error as e:
            logger.error(f"Error creating task: {str(e)}")
            if conn:
                conn.close()
            raise
    
    def get_all_tasks(self, status_filter: Optional[str] = None) -> List[Task]:

        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if status_filter:
                cursor.execute(
                    "SELECT * FROM tasks WHERE status = ? ORDER BY created_at DESC",
                    (status_filter,)
                )
            else:
                cursor.execute("SELECT * FROM tasks ORDER BY created_at DESC")
            
            rows = cursor.fetchall()
            conn.close()
            
            tasks = [Task(**dict(row)) for row in rows]
            return tasks
        except sqlite3.Error as e:
            logger.error(f"Error retrieving tasks: {str(e)}")
            if conn:
                conn.close()
            raise
    
    def get_task_by_id(self, task_id: int) -> Optional[Task]:
 
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return Task(**dict(row))
            return None
        except sqlite3.Error as e:
            logger.error(f"Error retrieving task {task_id}: {str(e)}")
            if conn:
                conn.close()
            raise
    
    def update_task(self, task_id: int, task: TaskUpdate) -> bool:
        """Update an existing task with partial update support"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
     
            cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
            existing = cursor.fetchone()
            
            if not existing:
                conn.close()
                return False
            
  
            existing_dict = dict(existing)
            
          
            updated_title = task.title if task.title is not None else existing_dict['title']
            updated_description = task.description if task.description is not None else existing_dict['description']
            updated_due_date = task.due_date if task.due_date is not None else existing_dict['due_date']
            updated_status = task.status if task.status is not None else existing_dict['status']
            
            cursor.execute("""
                UPDATE tasks
                SET title = ?, description = ?, due_date = ?, status = ?
                WHERE id = ?
            """, (updated_title, updated_description, updated_due_date, updated_status, task_id))
            
            rows_affected = cursor.rowcount
            conn.commit()
            conn.close()
            
            if rows_affected > 0:
                logger.info(f"Task {task_id} updated successfully")
                return True
            return False
        except sqlite3.Error as e:
            logger.error(f"Error updating task {task_id}: {str(e)}")
            if conn:
                conn.close()
            raise
    
    def delete_task(self, task_id: int) -> bool:
  
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            
            rows_affected = cursor.rowcount
            conn.commit()
            conn.close()
            
            if rows_affected > 0:
                logger.info(f"Task {task_id} deleted successfully")
                return True
            return False
        except sqlite3.Error as e:
            logger.error(f"Error deleting task {task_id}: {str(e)}")
            if conn:
                conn.close()
            raise