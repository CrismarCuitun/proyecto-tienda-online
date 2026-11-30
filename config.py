import mysql.connector
from mysql.connector import Error


def obtener_conexion():
    try:
        conexion = mysql.connector.connect(
            host="localhost",
            port=3307,
            user="root",          # Cambia esto si usas otro usuario
            password="contraseña",
            database="tienda_online"
        )
        if conexion.is_connected():
            print("Conexión exitosa a TIENDA_ONLINE")
            return conexion
    except Error as e:
        print(f"Error al conectar a MySQL: {e}")
        return None


# Ejemplo de uso
if __name__ == "__main__":
    conn = obtener_conexion()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT DATABASE();")
        print("Base de datos activa:", cursor.fetchone())
        cursor.close()
        conn.close()