from fastapi import APIRouter
from models.task_model import TaskCreate, TaskOut, TaskUpdate, TaskStatus
from models.schedule_model import ScheduleJob
from services import task_service
from fastapi import HTTPException, Path, Body
# from services.schedule_service import schedule_job

router = APIRouter()

@router.post("/tasks", response_model=TaskOut,
             summary="Crear una tarea",
             description="Recibe un json con la nueva tareay la almacena en MongoDB",
             responses= {
                422: {"description": "Datos inválidos en el body"}
            })
def create_task(task: TaskCreate):
    """
    Crear una nueva tarea.

    Recibe un objeto JSON con los datos de la tarea y lo almacena en la base de datos.
    Devuelve la tarea creada con su ID generado por MongoDB.

    Parámetros:
        - task (TaskCreate): Datos de la tarea a crear.

    Respuesta:
        - TaskOut: Objeto con los datos completos de la tarea creada.
    """
    return task_service.create_task(task)

@router.get("/tasks", response_model=list[TaskOut],
            summary="Obtener todas las tareas",
            description="Trae todas las tareas almacenadas en MongoDB")
def list_tasks():
    """
    Obtener todas las tareas registradas.

    Consulta la base de datos y devuelve una lista con todas las tareas existentes.

    Respuesta:
        - List[TaskOut]: Lista de tareas con sus datos completos.
    """
    return task_service.get_all_tasks()

@router.get("/tasks/{task_id}", response_model=TaskOut,
            summary="Obtener la tarea según su id",
            description="Trae la tarea según su respectivo id en MongoDB",
            responses= {
                404: {"description": "Tarea no encontrada"},
                400: {"description": "ID inválido"}
            })
def list_tasks(task_id: str = Path(..., description="ID de la tarea a consultar")):
    """
    Obtener la tarea según su id.

    Parámetros:
        - task_id (str): ID de la tarea a consultar.

    Respuesta:
        - TaskOut: Tarea con sus datos completos.
    """
    try:
        return task_service.get_task_by_id(task_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="ID inválido")
    except LookupError:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")

@router.put("/tasks/{task_id}", response_model=TaskOut, 
            summary="Actualizar completamente una tarea existente por su ID.",
            description="Reemplaza todos los campos de la tarea original con los nuevos valores.",
            responses= {
                404: {"description": "Tarea no encontrada"},
                400: {"description": "ID inválido"},
                422: {"description": "Datos inválidos en el body"}
            })
def update_task(task_id: str, updated_task: TaskCreate = Body(...)):
    """
    Actualizar la tarea completamente según su id.
    
    Parámetros:
        - task_id (str): ID de la tarea a consultar.
        - updated_task (TaskCreate): Datos nuevos de la tarea.

    Respuesta:
        - TaskOut: Tarea actualizada con sus datos completos.
    """
    try:
        return task_service.update_task(task_id, updated_task)
    except ValueError:
        raise HTTPException(status_code=400, detail="ID inválido")
    except LookupError:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
@router.patch("/tasks/{task_id}", response_model=TaskOut, 
            summary="Actualizar parcialmente una tarea existente por su ID.",
            description="Reemplaza los campos de la tarea original con los campos ingresados.",
            responses= {
                404: {"description": "Tarea no encontrada"},
                400: {"description": "ID inválido"},
                422: {"description": "Datos inválidos en el body"}
            })
def patch_task(
    task_id: str = Path(..., description="ID de la tarea a actualizar"),
    task_data: TaskUpdate = Body(..., description="Campos a actualizar")
):
    """
    Actualizamos parcialmente la tarea según su id.
    
    Parámetros:
        - task_id (str): ID de la tarea a consultar.
        - task_data (TaskUpdate): Datos nuevos de la tarea (No es necesario ingresar todos los datos).

    Respuesta:
        - TaskOut: Tarea actualizada con sus datos completos.
    """
    try:
        return task_service.patch_task(task_id, task_data)
    except ValueError:
        raise HTTPException(status_code=400, detail="ID inválido")
    except LookupError:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
@router.get(
    "/tasks/status/{status}",
    response_model=list[TaskOut],
    summary="Obtener todas las tareas con un estado específico",
    description="Obtener todas las tareas con un estado específico ('pending', 'in_progress' o 'completed')",
    responses={
        404: {"description": "No se encontraron tareas con ese estado"}
    })
def get_tasks_by_status(
    status: TaskStatus = Path(
        ...,
        description="Estado de las tareas a filtrar: 'pending', 'in_progress' o 'completed'",
        example=TaskStatus.pending.value
    )
):
    """
    Lógica para obtener las tareas por estado.

    Parámetros:
        - status (str): Estado a filtrar (ej. 'pending', 'in_progress', 'completed').

    Retorna:
        - List[TaskOut]: Lista de documentos Mongo para las tareas encontradas.
    """
    tasks = task_service.get_tasks_by_status(status)
    if not tasks:
        raise HTTPException(status_code=404, detail=f"No se encontraron tareas con estado '{status.value}'")
    return tasks

@router.post(
    "/tasks/{task_id}/schedule",
    response_model=TaskOut,
    summary="Encola tareas asincronicas",
    description="un job Celery, inmediato o programado según venga 'eta'",
    responses={
        400: {"description": "ID inválido o datos de scheduling incorrectos"},
        404: {"description": "Tarea no encontrada"},
        422: {"description": "eta en el pasado"}
    })
def schedule_task(
    task_id: str = Path(..., description="ID de la tarea existente"),
    schedule: ScheduleJob = Body(...)
):
    return task_service.schedule_job(task_id, schedule)