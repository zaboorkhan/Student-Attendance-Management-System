
import mysql.connector


def get_connection():

    conn = mysql.connector.connect(

        host="localhost",

        user="root",

        password="system1",

        database="attendance_db"

    )

    return conn
