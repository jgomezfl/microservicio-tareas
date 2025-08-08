# 🧩 Microservicio de Gestión de Tareas - FastAPI + MongoDB

Este microservicio permite crear, consultar y administrar tareas utilizando una API RESTful construida con **FastAPI** y una base de datos **MongoDB**, todo orquestado con **Docker**.

---

## 🚀 Tecnologías Utilizadas

- **Lenguaje:** Python 3.11
- **Framework:** FastAPI
- **Base de Datos:** MongoDB
- **ORM / Driver:** PyMongo
- **Cola de trabajos:** RabbitMQ + Celery
- **Contenedores:** Docker + Docker Compose
- **Arquitectura:** Modular basada en capas (routes, services, repositories, models)

---

## 📁 Estructura del Proyecto

```plaintext
project/
├── app/
│ ├── main.py # Punto de entrada FastAPI
│ ├── worker.py # Celery app + tasks registradas
│ ├── core/
│ │ └── config.py # Variables de entorno / configuración
│ ├── db/
│ │ └── mongo.py # Conexión a MongoDB
│ ├── models/
│ │ └── task_model.py # Modelos Pydantic para entrada/salida
│ ├── repositories/
│ │ └── task_repository.py # Lógica de acceso a datos
│ ├── services/
│ │ └── task_service.py # Lógica de negocio
│ └── routes/
│ └── task_routes.py # Endpoints de la API
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

---

## 🛠 Dependencias

Archivo **requirements.txt**

```txt
fastapi
uvicorn[standard]
pymongo
python-dotenv
```

---

## ⚙️ Instalación y Uso

### 1. Clona el repositorio

```bash
git clone https://github.com/jgomezfl/microservicio-tareas.git
cd microservicio-tareas
```

### 2. Ejecuta los contenedores
```bash
docker-compose up --build
```
Si es necesario es posible bajar los contenedores
```bash
docker-compose down
```
Y si se busca hacer un barrido completo
```bash
docker-compose down -v
docker image prune -a
```

---

## 🔌 Endpoints Disponibles

### POST /tasks

Crear una nueva tarea

```json
{
  "title": "Configurar CI/CD",
  "description": "Integrar GitHub Actions",
  "status": "pending",
  "assigned_to": "juan@example.com",
  "due_date": "2025-08-10T12:00:00"
}
```
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Configurar CI/CD","description":"Integrar GitHub Actions","status":"pending","assigned_to":"juan@example.com","due_date":"2025-08-10T12:00:00Z"}'
```

*respuestas*
- 201 Created → TaskOut
- 422 Unprocessable Entity → datos inválidos

### GET /tasks

Obtener todas las tarea

```bash
curl http://localhost:8000/tasks
```

### GET /tasks/{task_id}

Obtener una tarea según su ID

```bash
curl http://localhost:8000/tasks/66b3a9e9d7c2b1a1c0d1f2e3
```

*parametros*
- task_id (string, ObjectId de Mongo)

*respuestas*
- 200 OK → TaskOut
- 400 Bad Request → ID inválido
- 404 Not Found → no existe

### PUT /tasks/{task_id}

Reemplazar completamente una tarea

```json
{
  "title": "Nuevo título",
  "description": "... Nueva descripción",
  "status": "in_progress",
  "assigned_to": "ana@example.com",
  "due_date": "2025-08-15T09:00:00Z"
}
```

```bash
curl -X PUT http://localhost:8000/tasks/66b3a9e9d7c2b1a1c0d1f2e3 \
  -H "Content-Type: application/json" \
  -d '{"title":"Nuevo título","description":"...","status":"in_progress","assigned_to":"ana@example.com","due_date":"2025-08-15T09:00:00Z"}'
```

*parametros*
- task_id (string, ObjectId de Mongo)

*respuestas*
- 200 OK → TaskOut
- 400 Bad Request → ID inválido
- 404 Not Found → no existe
- 422 Unprocessable Entity → body inválido

### PATCH /tasks/{task_id}

Actualización Parcial de una tarea

```json
{ "status": "completed" }
```

```bash
curl -X PATCH http://localhost:8000/tasks/66b3a9e9d7c2b1a1c0d1f2e3 \
  -H "Content-Type: application/json" \
  -d '{"status":"completed"}'
```

*parametros*
- task_id (string, ObjectId de Mongo)

*respuestas*
- 200 OK → TaskOut
- 400 Bad Request → ID inválido
- 404 Not Found → no existe
- 422 Unprocessable Entity → body inválido

### GET /tasks/status/{status}

Filtrado de tareas según su estado

```bash
curl http://localhost:8000/tasks/status/pending
```

*parametros*
- task_id (string, ObjectId de Mongo)

*respuestas*
- 200 OK → TaskOut[]
- 400 Bad Request → ID inválido
- 404 Not Found → no existe

### POST /tasks/{task_id}/enqueue

Encolado y programación de tareas asincrónicas

```json
{
  "task_name": "nombreTareaAsinc",
  "run_at": "2025-08-10T15:30:00Z"
}
```

```bash
curl -X POST http://localhost:8000/tasks/66b3a9e9d7c2b1a1c0d1f2e3/schedule \
  -H "Content-Type: application/json" \
  -d '{"task_name":"due_date_reminder","run_at":"2025-08-10T15:30:00Z"}'
```
```bash
curl -X POST http://localhost:8000/tasks/66b3a9e9d7c2b1a1c0d1f2e3/schedule \
  -H "Content-Type: application/json" \
  -d '{"task_name":"due_date_reminder"}'
```

*parametros*
- task_id (string, ObjectId de Mongo)

*respuestas*
- 200 OK → TaskOut
- 400 Bad Request → ID inválido o task_name vacío
- 404 Not Found → no existe
- 422 Unprocessable Entity → body inválido

---

## 🔧 Cola de trabajos asíncronos (Celery + RabbitMQ)
Este servicio usa Celery como orquestador de trabajos y RabbitMQ como broker. Se registran dos tareas:

- queuedTasks: ejecuta trabajos inmediatos.
- scheduledTasks: ejecuta trabajos programados (ETA).

Las dos usan la misma cola por defecto (sin colas dinámicas).

---

## 📌 Notas Técnicas

- La conexión a MongoDB está separada en **db/mongo.py**.
- Todos los endpoints están definidos en **routes/task_routes.py** y delegan la lógica a **services/**.
- Los identificadores de Mongo (ObjectId) se serializan como str.
- UTC siempre: compara y agenda con datetime.now(timezone.utc) para evitar el error can't compare offset-naive and offset-aware datetimes.

---

## 🧪 Probar la API

Una vez que esté corriendo, puedes acceder a la documentación interactiva:

- Swagger: http://localhost:8000/docs
- Redoc: http://localhost:8000/redoc