# quests.py
from database import Database

def add_quest(db: Database, name, description, reward_gold, difficulty):
    with db._connection.cursor() as cur:
        cur.execute("""
        INSERT INTO Quete (nom, description, recompense_or, niveau_difficulte)
        VALUES (%s, %s, %s, %s)
        """, (name, description, reward_gold, difficulty))
        db._connection.commit()

def list_quests(db):
    with db._connection.cursor() as cur:
        cur.execute("""
            SELECT 
                q.id_quete, q.nom, q.description, q.recompense_or,
                q.recompense_xp, q.niveau_difficulte,
                STRING_AGG(o.nom, ', ') AS objets
            FROM Quete q
            LEFT JOIN Quete_Objet qo ON q.id_quete = qo.id_quete
            LEFT JOIN Objet o ON qo.id_objet = o.id_objet
            GROUP BY q.id_quete
            ORDER BY q.id_quete
        """)
        return cur.fetchall()




def update_quest(db: Database, quest_id, new_name):
    with db._connection.cursor() as cur:
        cur.execute("""
        UPDATE Quete
        SET nom = %s
        WHERE id_quete = %s
        """, (new_name, quest_id))
        db._connection.commit()

def delete_quest(db: Database, quest_id):
    with db._connection.cursor() as cur:

        cur.execute("DELETE FROM Quete WHERE id_quete = %s", (quest_id,))
        db._connection.commit()
