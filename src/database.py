import psycopg
import psycopg.abc

class Database:
    def __init__(self, host="localhost", port=5432, user=None, dbname="infoh303"):
        """
        Creates a database connection. By default, this tries connecting to a local database.
        """
        self._connection = psycopg.connect(host=host, port=port, user=user, dbname=dbname)
    
    def __enter__(self):
        return self
    
    def __exit__(self, type, value, traceback):
        self._connection.close()

    def info(self) -> psycopg.ConnectionInfo:
        """
        Return info on the connection
        """
        return self._connection.info