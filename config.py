import os

class Config:
    # Configuraciones generales
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'interfector'  # Clave secreta para sesiones y formularios

    # Configuración de la base de datos
    DB_USER = os.environ.get('DB_USER') or 'root'  # Usuario de la base de datos
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or 'miaysasha'  # Contraseña de la base de datos
    DB_HOST = os.environ.get('DB_HOST') or 'localhost'  # Dirección del servidor de base de datos
    DB_PORT = os.environ.get('DB_PORT') or '3307'  # Puerto de la base de datos
    DB_NAME = os.environ.get('DB_NAME') or 'bd_sistema'  # Nombre de la base de datos

    # Configuración adicional si es necesario
    # Ejemplo: Puedo agregar configuraciones para OpenAI o cualquier otra API
    # OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY') or 'tu-api-key-de-openai-aqui'
