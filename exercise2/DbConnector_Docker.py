import os
import mysql.connector as mysql


class DbConnector:
    """
    Connects to the MySQL server.
    Supports both local development and Docker environments.
    
    For Docker usage, set environment variables:
    - DB_HOST (default: localhost)
    - DB_DATABASE (default: tdt4225_db)  
    - DB_USER (default: tdt4225_user)
    - DB_PASSWORD (default: tdt4225_password)
    - DB_PORT (default: 3306)
    
    For traditional usage, pass parameters directly.
    """

    def __init__(self,
                 HOST=None,
                 DATABASE=None,
                 USER=None,
                 PASSWORD=None,
                 PORT=None):
        
        # Use environment variables if parameters not provided
        self.host = HOST or os.getenv("DB_HOST", "localhost")
        self.database = DATABASE or os.getenv("DB_DATABASE", "tdt4225_db")
        self.user = USER or os.getenv("DB_USER", "tdt4225_user")
        self.password = PASSWORD or os.getenv("DB_PASSWORD", "tdt4225_password")
        self.port = PORT or int(os.getenv("DB_PORT", "3306"))
        
        # Connect to the database
        try:
            self.db_connection = mysql.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password,
                port=self.port,
                allow_local_infile=True
            )
        except Exception as e:
            print(f"ERROR: Failed to connect to db: {e}")
            print(f"Connection details: host={self.host}, database={self.database}, user={self.user}, port={self.port}")
            raise

        # Get the db cursor
        self.cursor = self.db_connection.cursor()

        print("Connected to:", self.db_connection.get_server_info())
        # get database information
        self.cursor.execute("select database();")
        database_name = self.cursor.fetchone()
        print("You are connected to the database:", database_name)
        print("-----------------------------------------------\n")

    def close_connection(self):
        # close the cursor
        self.cursor.close()
        # close the DB connection
        server_info = self.db_connection.get_server_info()
        self.db_connection.close()
        print("\n-----------------------------------------------")
        print(f"Connection to {server_info} is closed")