import mysql.connector

def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",  # sesuaikan dengan password MySQL kamu
        database="db_spk_laptop"
    )
    return conn
