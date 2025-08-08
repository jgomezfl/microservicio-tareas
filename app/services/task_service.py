from models.task_model import TaskCreate, TaskUpdate, TaskOut
from repositories import task_repository
from worker import celery_app
from models.schedule_model import ScheduleJob
from datetime import datetime, timedelta, timezone
from bson import ObjectId
from fastapi import HTTPException

def create_task(task: TaskCreate):
    """
    Crear una tarea en la base de datos.

    Parámetros:
        task (TaskCreate): Datos de la nueva tarea.

    Retorna:
        dict: La tarea creada, incluyendo su ID en formato string.
    """
    task_data = task.dict()
    new_task = task_repository.insert_task(task_data)
    new_task["_id"] = str(new_task["_id"])
    return new_task

def get_all_tasks():
    """
    Obtener todas las tareas registradas.

    Parámetros:
        No Aplica

    Retorna:
        [dict]: Lista de tareas con sus datos completos, incluyendo su ID en formato string.
    """
    tasks = task_repository.get_all_tasks()
    for t in tasks:
        t["_id"] = str(t["_id"])
    return tasks

def get_task_by_id(task_id: str):
    """
    Obtener la tarea registrada según su respectivo ID.

    Parámetros:
        task_id (str): ID de la tarea a consultar.

    Retorna:
        dict: La tarea consultada, incluyendo su ID en formato string.
        Lanza ValueError si el ID no es un ObjectId válido.
        Lanza LookupError si la tarea no existe.
    """
    if not ObjectId.is_valid(task_id):
        raise ValueError("ID inválido")
    
    task = task_repository.get_task_by_id(ObjectId(task_id))

    if not task:
        raise LookupError("Tarea no encontrada")
    
    if task:
        task["_id"] = str(task["_id"])
    return task

def update_task(task_id: str, updated_task: TaskCreate):
    """
    Reemplaza completamente los campos de una tarea existente.

    Parámetros:
        task_id (ObjectId): ID de la tarea a consultar.
        updated_task (TaskCreate): Datos de la tarea.

    Retorna:
        La tarea actualizada si se encontró.
        Lanza ValueError si el ID no es un ObjectId válido.
        Lanza LookupError si la tarea no existe.
    """
    if not ObjectId.is_valid(task_id):
        raise ValueError("ID inválido")
    
    object_id = ObjectId(task_id)
    updated_count = task_repository.update_task_by_id(object_id, updated_task.dict())

    if not updated_count:
        raise LookupError("Tarea no encontrada")
    
    task = task_repository.get_task_by_id(object_id)
    task["_id"] = str(task["_id"])
    return task

def patch_task(task_id: str, task_data: TaskUpdate):
    """
    Lógica para actualización parcial de tarea.

    Parámetros:
        task_id (ObjectId): ID de la tarea a consultar.
        task_data (TaskUpdate): Datos de la tarea.

    Retorna:
        La tarea actualizada si se encontró.
        Lanza ValueError si el ID no es un ObjectId válido.
        Lanza LookupError si la tarea no existe.
    """

    if not ObjectId.is_valid(task_id):
        raise ValueError("ID inválido")
    oid = ObjectId(task_id)

    update_dict = {k: v for k, v in task_data.dict().items() if v is not None}
    if not update_dict:
        raise HTTPException(status_code=422, detail="No hay campos para actualizar")

    modified = task_repository.patch_task_by_id(oid, update_dict)
    if not modified:
        raise LookupError("Tarea no encontrada")
    
    task = task_repository.get_task_by_id(oid)
    task["_id"] = str(task["_id"])
    return task

def get_tasks_by_status(status: str) -> list[TaskOut]:
    """
    Lógica para obtener las tareas por estado.

    Parámetros:
        status (str): Estado a filtrar (ej. 'pending', 'in_progress', 'completed').

    Retorna:
        List[TaskOut]: Lista de documentos Mongo para las tareas encontradas.
    """

    tasks = task_repository.get_tasks_by_status(status)
    for t in tasks:
        t["_id"] = str(t["_id"])
    return tasks

def enqueue_async_task(task_id: str, schedule: ScheduleJob) -> TaskOut:
    """
    Lógica para encolar las tareas no programadas.

    Parámetros:
        task_id (ObjectId): ID de la tarea a consultar.
        schedule (ScheduleJob): Modelo de la tarea asincronica a encolar (este solo debería contar con el nombre).

    Retorna:
        TaskOut: tareas asociada a la tarea encolada.
    """
    if not ObjectId.is_valid(task_id):
        raise HTTPException(status_code=400, detail="ID inválido")
    oid = ObjectId(task_id)
    
    task = task_repository.get_task_by_id(oid)
    if not task:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")

    name = schedule.task_name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="task_name no puede estar vacío")
    
    result = celery_app.send_task(
        name = "queuedTasks", 
        args=[task_id, name],
    )

    print(result.id)

    task["_id"] = str(task["_id"])
    return TaskOut.model_validate(task)

def schedule_async_task(task_id: str, schedule: ScheduleJob) -> TaskOut:
    """
    Lógica para programas las tareas a una fecha en especifico.

    Parámetros:
        task_id (ObjectId): ID de la tarea a consultar.
        schedule (ScheduleJob): Modelo de la tarea asincronica a encolar (este si debe contar con una fecha).

    Retorna:
        TaskOut: tareas asociada a la tarea programada.
    """
    if not ObjectId.is_valid(task_id):
        raise HTTPException(status_code=400, detail="ID inválido")
    oid = ObjectId(task_id)
    
    task = task_repository.get_task_by_id(oid)
    if not task:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")

    name = schedule.task_name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="task_name no puede estar vacío")

    eta = schedule.eta
    if eta is None:
        raise HTTPException(status_code=400, detail="eta es requerido para programación futura")
    if eta < datetime.now(timezone.utc):
        raise HTTPException(status_code=422, detail="eta no puede ser en el pasado")

    result = celery_app.send_task(
        name="scheduledTasks", 
        args=[task_id, name], 
        eta=eta,
    )

    print(result.id)

    task["_id"] = str(task["_id"])
    return TaskOut.model_validate(task)

def schedule_job(task_id: str, schedule: ScheduleJob) -> TaskOut:
    """
    Lógica para separar las dos tipos de tareas asincronicas según si contiene o no el 'eta'.

    Parámetros:
        task_id (ObjectId): ID de la tarea a consultar.
        schedule (ScheduleJob): Modelo de la tarea asincronica a encolar.

    Retorna:
        TaskOut: Respuesta de cada función.
    """
    if schedule.eta is not None:
        return schedule_async_task(task_id, schedule)
    return enqueue_async_task(task_id, schedule)