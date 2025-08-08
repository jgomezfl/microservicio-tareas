from celery import Celery
from datetime import datetime
from core.config import CELERY_BROKER_URL, CELERY_RESULT_BACKEND

celery_app = Celery(
    "worker",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
)

@celery_app.task(name="queuedTasks")
def queuedTasks(task_id: str, task_name: str):
    """
    Ejecuta inmediatamente trabajos encolados.
    Imprime el ID y el nombre de la tarea.
    """
    print(f"[queuedTasks] Ejecutando tarea {task_name} para ID={task_id}")
    return {"status": "queued_executed", "task_id": task_id}

@celery_app.task(name="scheduledTasks")
def scheduledTasks(task_id: str, task_name: str):
    """
    Ejecuta trabajos programados.
    Imprime el ID y el nombre de la tarea con timestamp.
    """
    print(f"[scheduledTasks] Ejecutando tarea programada {task_name} para ID={task_id} a las {datetime.now().isoformat()}")
    return {"status": "scheduled_executed", "task_id": task_id}