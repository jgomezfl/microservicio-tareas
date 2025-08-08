from db.mongo import db
from bson import ObjectId

collection = db["tasks"]

def insert_task(task_data: dict):
    """
    Inserta una nueva tarea en la colección de MongoDB.

    Parámetros:
        task_data (dict): Datos de la tarea en formato diccionario.

    Retorna:
        dict: Documento recién insertado en MongoDB.
    """
    result = collection.insert_one(task_data)
    return collection.find_one({"_id": result.inserted_id})

def get_all_tasks():
    """
    Inserta una nueva tarea en la colección de MongoDB.

    Parámetros:
        No Aplicla

    Retorna:
        La lista de toda la colección de tareas
    """
    return list(collection.find())

def get_task_by_id(task_id: ObjectId):
    """
    Inserta una nueva tarea en la colección de MongoDB.

    Parámetros:
        task_id (ObjectId): ID de la tarea a consultar.

    Retorna:
        dict: La tarea consultada, incluyendo su ID en formato string.
    """
    return collection.find_one({"_id": task_id})

def update_task_by_id(task_id: ObjectId, new_data: dict) -> bool:
    """
    Reemplaza completamente la tarea con el ID dado.

    Parámetros:
        task_id (ObjectId): ID de la tarea a consultar.
        new_data (dict): Datos de la tarea en formato diccionario.

    Retorna:
        True si se actualizó algo, False si no se encontró.
    """
    result = collection.replace_one({"_id": task_id}, new_data)
    return result.modified_count == 1

def patch_task_by_id(task_id: ObjectId, update_fields: dict) -> bool:
    """
    Aplica un $set con los campos especificados a la tarea indicada.

    Parámetros:
        task_id (ObjectId): ID de la tarea a consultar.
        update_fields (dict): Datos de la tarea en formato diccionario.

    Retorna:
        True si se actualizó algo, False si no se encontró.
    """
    result = collection.update_one({"_id": task_id}, {"$set": update_fields})
    return result.modified_count == 1

def get_tasks_by_status(status: str) -> list[dict]:
    """
    Devuelve todas las tareas con el estado especificado.

    Parámetros:
        status (str): Estado a filtrar (ej. 'pending', 'in_progress', 'completed').

    Retorna:
        List[dict]: Lista de documentos Mongo para las tareas encontradas.
    """
    return list(collection.find({"status": status}))