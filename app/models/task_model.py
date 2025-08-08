from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum

"""
Modelos de datos Pydantic para validar y estructurar
las tareas de entrada/salida en la API.
"""

class TaskStatus(str, Enum):
    """Enum con los estados válidos de una tarea."""
    pending = "pending"
    in_progress = "in_progress"
    completed = "completed"

class TaskCreate(BaseModel):
    """Modelo para validar la creación de tareas."""
    title: str
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.pending
    assigned_to: Optional[str] = None
    due_date: Optional[datetime] = None

class TaskOut(TaskCreate):
    """Modelo para validar la salida de tareas, añade el campo id."""
    id: str = Field(..., alias="_id")

class TaskUpdate(BaseModel):
    """
    Modelo para actualización parcial de una tarea.
    Todos los campos son opcionales; se aplicará solo lo que venga en el body.
    """
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    assigned_to: Optional[str] = None
    due_date: Optional[datetime] = None

TaskCreate.model_rebuild()
TaskOut.model_rebuild()
TaskUpdate.model_rebuild()