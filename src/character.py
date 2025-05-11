# character.py
from database import Database

def add_character(db: Database, name, classe, vie, mana, force, intelligence, agilite, utilisateur):
    """
    Adds a new character with specified attributes.
    """
    with db._connection.cursor() as cur:
        cur.execute("""
        INSERT INTO Personnage (nom, classe, vie, mana, force, intelligence, agilite, utilisateur)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
        """, (name, classe, vie, mana, force, intelligence, agilite, utilisateur))
        db._connection.commit()
        return cur.fetchone()[0]

def get_character_info(db: Database, username):
    """
    Retrieves full details of characters by username.
    """
    with db._connection.cursor() as cur:
        cur.execute("""
        SELECT id, nom, classe, vie, mana, force, intelligence, agilite 
        FROM Personnage
        WHERE utilisateur = %s
        """, (username,))
        return cur.fetchall()

def update_character(db: Database, character_id, vie=None, mana=None, force=None, intelligence=None, agilite=None):
    """
    Updates character attributes.
    """
    with db._connection.cursor() as cur:
        if vie is not None:
            cur.execute("UPDATE Personnage SET vie = %s WHERE id = %s", (vie, character_id))
        if mana is not None:
            cur.execute("UPDATE Personnage SET mana = %s WHERE id = %s", (mana, character_id))
        if force is not None:
            cur.execute("UPDATE Personnage SET force = %s WHERE id = %s", (force, character_id))
        if intelligence is not None:
            cur.execute("UPDATE Personnage SET intelligence = %s WHERE id = %s", (intelligence, character_id))
        if agilite is not None:
            cur.execute("UPDATE Personnage SET agilite = %s WHERE id = %s", (agilite, character_id))
        db._connection.commit()


def get_characters_for_player(db: Database, username):
    """
    Retrieves all characters linked to the player's username.
    """
    with db._connection.cursor() as cur:
        cur.execute("""
        SELECT id, nom, classe, vie, mana, force, intelligence, agilite
        FROM Personnage
        WHERE utilisateur = %s
        """, (username,))
        return cur.fetchall()



