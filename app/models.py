from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
from datetime import datetime

class TaskCreate(BaseModel):
   
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=1000, description="Task description")
    due_date: str = Field(..., description="Due date (YYYY-MM-DD)") 
    status: str = Field(..., description="Task status (pending/completed)")
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v):
        if v not in ['pending', 'completed']:
            raise ValueError('Status must be either "pending" or "completed"')
        return v
    
    @field_validator('due_date')
    @classmethod
    def validate_due_date(cls, v):
        try:
            datetime.strptime(v, '%Y-%m-%d')
        except ValueError:
            raise ValueError('Due date must be in YYYY-MM-DD format')
        return v


class TaskUpdate(BaseModel):
    
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=1000, description="Task description")
    due_date: Optional[str] = Field(None, description="Due date (YYYY-MM-DD)")
    status: Optional[str] = Field(None, description="Task status (pending/completed)")
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v):
        if v is not None and v not in ['pending', 'completed']:
            raise ValueError('Status must be either "pending" or "completed"')
        return v
    
    @field_validator('due_date')
    @classmethod
    def validate_due_date(cls, v):
        if v is not None:
            try:
                datetime.strptime(v, '%Y-%m-%d')
            except ValueError:
                raise ValueError('Due date must be in YYYY-MM-DD format')
        return v


class Task(BaseModel):
   
    id: int
    title: str
    description: Optional[str]
    due_date: str 
    status: str  
    created_at: str
    
    model_config = ConfigDict(from_attributes=True)