import mysql.connector as mysql
from mysql.connector import Error


class DbConnector:
    """
    Connects to the MySQL server running in Docker or on a remote machine.

    Example usage:
        conn = DbConnector(
            HOST="127.0.0.1",
            PORT=3306,
            DATABASE="mydb",
            USER="root",
            PASSWORD="strong_password"
        )
    """

    def __init__(self,
                 HOST="127.0.0.1",
                 PORT=3307,
                 DATABASE="mydb",
                 USER="root",
                 PASSWORD="dsdsjfdkfk4343r2nkfdsof"):
        self.db_connection = None
        self.cursor = None

        try:
            self.db_connection = mysql.connect(
                host=HOST,
                port=PORT,
                database=DATABASE,
                user=USER,
                password=PASSWORD
            )

            if self.db_connection.is_connected():
                self.cursor = self.db_connection.cursor()
                print("Connected to:", self.db_connection.get_server_info())

                # Get current database
                self.cursor.execute("SELECT DATABASE();")
                database_name = self.cursor.fetchone()
                print("You are connected to the database:", database_name[0])
                print("-----------------------------------------------\n")

        except Error as e:
            print("ERROR: Failed to connect to db:", e)

    def close_connection(self):
        if self.cursor:
            self.cursor.close()
        if self.db_connection and self.db_connection.is_connected():
            print("\n-----------------------------------------------")
            print("Connection to %s is closed" % self.db_connection.get_server_info())
            self.db_connection.close()
