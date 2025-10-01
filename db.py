import mysql.connector
from mysql.connector import Error
from config import Config

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            host=Config.DB_HOST,
            database=Config.DB_NAME,
            port=Config.DB_PORT
        )
        if connection.is_connected():
            print('se conecto a la database')
            return connection
    except Error as e:
        print("Error while connecting to database",e)
        return None