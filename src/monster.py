# monster.py
from database import Database

def add_monster(db: Database, name, attack, defense, hp, reward_gold):
    with db._connection.cursor() as cur:
        cur.execute("""
        INSERT INTO Monstre (nom, attaque, defense, pv, recompense_or)
        VALUES (%s, %s, %s, %s, %s)
        """, (name, attack, defense, hp, reward_gold))
        db._connection.commit()

def list_monsters(db: Database):
    with db._connection.cursor() as cur:
        cur.execute("SELECT id_monstre, nom FROM Monstre")
        return cur.fetchall()

def update_monster(db: Database, monster_id, new_name):
    with db._connection.cursor() as cur:
        cur.execute("""
        UPDATE Monstre
        SET nom = %s
        WHERE id_monstre = %s
        """, (new_name, monster_id))
        db._connection.commit()

def delete_monster(db: Database, monster_id):
    with db._connection.cursor() as cur:
        cur.execute("DELETE FROM Monstre WHERE id_monstre = %s", (monster_id,))
        db._connection.commit()

