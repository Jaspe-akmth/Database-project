# account.py
from database import Database
import psycopg
import psycopg.abc

def add_player(db: Database, username, password, level=1, xp=0, money=100):
    """
    Adds a new player with the specified parameters.
    """
    with db._connection.cursor() as cur:
        try:
            # Récupérer le prochain ID disponible
            cur.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM Joueur")
            next_id = cur.fetchone()[0]

            # Insérer le joueur avec l'ID généré
            cur.execute("""
            INSERT INTO Joueur (id, username, password, level, xp, money)
            VALUES (%s, %s, %s, %s, %s, %s)
            """, (next_id, username, password, level, xp, money))

            db._connection.commit()
            return next_id

        except psycopg.errors.UniqueViolation:
            db._connection.rollback()  # ⬅️ indispensable pour débloquer la session
            return None



def get_player_details(db: Database, username):
    """
    Retrieves full details of a player.
    """
    with db._connection.cursor() as cur:
        cur.execute("""
        SELECT id, username, level, xp, money
        FROM Joueur
        WHERE username = %s
        """, (username,))
        return cur.fetchone()

def update_player(db: Database, player_id, new_level=None, new_xp=None, new_money=None):
    """
    Updates the player attributes.
    """
    with db._connection.cursor() as cur:
        if new_level is not None:
            cur.execute("UPDATE Joueur SET level = %s WHERE id = %s", (new_level, player_id))
        if new_xp is not None:
            cur.execute("UPDATE Joueur SET xp = %s WHERE id = %s", (new_xp, player_id))
        if new_money is not None:
            cur.execute("UPDATE Joueur SET money = %s WHERE id = %s", (new_money, player_id))
        db._connection.commit()



def delete_player(db: Database, player_id):
    """
    Deletes a player from the database.
    """
    with db._connection.cursor() as cur:
        cur.execute("DELETE FROM Joueur WHERE id = %s", (player_id,))
        db._connection.commit()

def login_player(db: Database, username, password):
    """
    Logs in a player if the username and password are correct.
    """
    with db._connection.cursor() as cur:
        cur.execute("""
        SELECT id, username, level, xp, money
        FROM Joueur
        WHERE username = %s AND password = %s
        """, (username, password))
        return cur.fetchone()

def get_all_players_from_database(self):
    with self._connection.cursor() as cur:
        cur.execute("""
            SELECT id, username, level, xp, money, inventory_slots
            FROM Joueur
            ORDER BY id
        """)
        return cur.fetchall()

