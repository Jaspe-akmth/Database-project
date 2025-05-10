import psycopg
import psycopg.abc

class Database:
    def __init__(self, host="localhost", port=5432, user=None, dbname="infoh303"):
        """
        Creates a database connection. By default, this tries connecting to a local database.
        """
        self._connection = psycopg.connect(
            host="127.0.0.1",
            port=5432,
            user="jaspe",
            password="1",  # <-- Replace with your actual password
            dbname="infoh303"
        )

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
    
    def list_player_names(self):
        """
        Get a list of all players with their ID and name
        """
        with self._connection.cursor() as cur:
            cur.execute("""
            SELECT id_joueur, nom_joueur FROM Joueur
            """)
            return [record for record in cur]
    
    def get_player_details(self, id: int):
        """
        Get the name, level, xp and money of a player
        """
        with self._connection.cursor() as cur:
            cur.execute("""
            SELECT nom_joueur, niveau, xp, argent FROM Joueur
            WHERE id_joueur = %s
            """, (id,))
            return cur.fetchone()
    
    def update_player_money(self, id: int, change: int) -> bool:
        """
        Update a player's money. Returns False if the player doesn't exist.
        """
        with self._connection.cursor() as cur:
            cur.execute("""
            SELECT argent FROM Joueur
            WHERE id_joueur = %s
            """, (id,))
            money = cur.fetchone()
            if money == None:
                return False
            else:
                new_money = money[0] + change
                # constraint: money must be non-negative
                new_money = max(new_money, 0)
                cur.execute("""
                UPDATE Joueur
                SET argent = %s
                WHERE id_joueur = %s
                """, (new_money, id))
                self._connection.commit()
                return True

    
    def add_player(self, name: str, level = 0, xp = 0, money = 0):
        """
        Create a new player in the database
        """
        with self._connection.cursor() as cur:
            cur.execute("""
            INSERT INTO Joueur (nom_joueur, niveau, xp, argent) values (%s, %s, %s, %s)
            """, (name, level, xp, money))
            self._connection.commit()