# pnj.py
from database import Database

def add_pnj(db: Database, name, description, inventory_value):
    with db._connection.cursor() as cur:
        cur.execute("""
        INSERT INTO PNJ (nom, description, inventaire_valeur)
        VALUES (%s, %s, %s)
        """, (name, description, inventory_value))
        db._connection.commit()

def list_pnjs(db: Database):
    with db._connection.cursor() as cur:
        cur.execute("SELECT id_pnj, nom FROM PNJ")
        return cur.fetchall()

def update_pnj(db: Database, pnj_id, new_name):
    with db._connection.cursor() as cur:
        cur.execute("""
        UPDATE PNJ
        SET nom = %s
        WHERE id_pnj = %s
        """, (new_name, pnj_id))
        db._connection.commit()

def delete_pnj(db: Database, pnj_id):
    with db._connection.cursor() as cur:
        cur.execute("DELETE FROM PNJ WHERE id_pnj = %s", (pnj_id,))
        db._connection.commit()

