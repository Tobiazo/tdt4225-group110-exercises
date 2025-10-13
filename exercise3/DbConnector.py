import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure


class DbConnector:
    """
    Connects to a MongoDB server.
    Supports both local development and Docker environments.
    
    Environment variables:
    - DB_HOST (default: localhost)
    - DB_DATABASE (default: tdt4225_db)
    - DB_USER (default: root)
    - DB_PASSWORD (default: root_password_123)
    - DB_PORT (default: 27017)
    """

    def __init__(self, HOST=None, DATABASE=None, USER=None, PASSWORD=None, PORT=None):
        self.host = HOST or os.getenv("DB_HOST", "localhost")
        self.database_name = DATABASE or os.getenv("DB_DATABASE", "tdt4225_db")
        self.user = USER or os.getenv("DB_USER", "root")
        self.password = PASSWORD or os.getenv("DB_PASSWORD", "root_password_123")
        self.port = PORT or int(os.getenv("DB_PORT", "27017"))

        # Connection URI for MongoDB
        uri = f"mongodb://{self.user}:{self.password}@{self.host}:{self.port}/"

        try:
            self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)
            # Check the connection
            self.client.admin.command("ping")
            print("✅ Connected to MongoDB server")
        except ConnectionFailure as e:
            print(f"❌ Failed to connect to MongoDB: {e}")
            raise

        # Access database
        self.db = self.client[self.database_name]
        print(f"📂 Using database: {self.database_name}")
        print("-----------------------------------------------\n")

    def get_collection(self, name):
        """Return a collection handle (like a table)."""
        return self.db[name]

    def close_connection(self):
        self.client.close()
        print("\n-----------------------------------------------")
        print("🔒 MongoDB connection closed")
