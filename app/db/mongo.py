from pymongo import MongoClient
from core.config import MONGO_URI, MONGO_DB_NAME

"""
Conexión a la base de datos MongoDB.
Proporciona un cliente y acceso directo a la base de datos.
"""

client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]