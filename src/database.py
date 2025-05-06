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
    
    def initialize_db(self):
        """
        Initialize the database's tables.
        """
        with self._connection.cursor() as cur:
            cur.execute("""
            CREATE TABLE IF NOT EXISTS Joueur (
                id_joueur serial PRIMARY KEY,
                nom_joueur text,
                niveau integer,
                xp integer,
                argent integer
            )
            """)
            self._connection.commit()
    
    def list_players(self):
        """
        Get a list of all player IDs
        """
        with self._connection.cursor() as cur:
            cur.execute("""
            SELECT id_joueur FROM Joueur
            """)
            return [record[0] for record in cur]
    
    def add_player(self, name, level = 0, xp = 0, money = 0):
        """
        Create a new player in the database
        """
        with self._connection.cursor() as cur:
            cur.execute("""
            INSERT INTO Joueur (nom_joueur, niveau, xp, argent) values (%s, %s, %s, %s)
            """, (name, level, xp, money))
            self._connection.commit()