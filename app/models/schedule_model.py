# app/models/schedule_model.py
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class ScheduleJob(BaseModel):
    task_name: str = Field(..., description="Nombre del task Celery a encolar")
    eta: Optional[datetime] = Field(
        None,
        description="Fecha/hora UTC para ejecución futura (omitido = ejecución inmediata)"
    )
