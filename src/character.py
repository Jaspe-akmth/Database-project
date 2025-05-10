# character.py
from database import Database

def add_character(db: Database, name, class_name, force, agility, intelligence, hp, mana, player_id):
    with db._connection.cursor() as cur:
        cur.execute("""
        INSERT INTO Personnage (nom, classe, force, agilite, intelligence, pv, mana, id_joueur)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (name, class_name, force, agility, intelligence, hp, mana, player_id))
        db._connection.commit()

def list_characters(db: Database, player_id):
    with db._connection.cursor() as cur:
        cur.execute("SELECT id_personnage, nom, classe FROM Personnage WHERE id_joueur = %s", (player_id,))
        return cur.fetchall()

def update_character(db: Database, character_id, new_name):
    with db._connection.cursor() as cur:
        cur.execute("""
        UPDATE Personnage
        SET nom = %s
        WHERE id_personnage = %s
        """, (new_name, character_id))
        db._connection.commit()

def delete_character(db: Database, character_id):
    with db._connection.cursor() as cur:
        cur.execute("DELETE FROM Personnage WHERE id_personnage = %s", (character_id,))
        db._connection.commit()


