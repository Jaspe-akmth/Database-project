# account.py
from database import Database

def add_player(db: Database, name, level=1, xp=0, money=100):
    with db._connection.cursor() as cur:
        cur.execute("""
        INSERT INTO Joueur (nom_joueur, niveau, xp, argent)
        VALUES (%s, %s, %s, %s)
        """, (name, level, xp, money))
        db._connection.commit()

def list_players(db: Database):
    with db._connection.cursor() as cur:
        cur.execute("SELECT id_joueur, nom_joueur FROM Joueur")
        return cur.fetchall()

def update_player(db: Database, player_id, new_name):
    with db._connection.cursor() as cur:
        cur.execute("""
        UPDATE Joueur
        SET nom_joueur = %s
        WHERE id_joueur = %s
        """, (new_name, player_id))
        db._connection.commit()

def delete_player(db: Database, player_id):
    with db._connection.cursor() as cur:
        cur.execute("DELETE FROM Joueur WHERE id_joueur = %s", (player_id,))
        db._connection.commit()
