# === PNJ de base ===

def add_pnj(db: Database, name: str, description: str) -> bool:
    
    try:
        with db._connection.cursor() as cur:
            cur.execute(
                "INSERT INTO PNJ (nom, description) VALUES (%s, %s) RETURNING id_pnj",
                (name, description)
            )
            db._connection.commit()
            return cur.fetchone() is not None
    except Exception as e:
        db._connection.rollback()
        print(f"Erreur lors de l'ajout du PNJ: {e}")
        return False

def list_pnjs(db: Database) -> List[Tuple[int, str]]:
    
    try:
        with db._connection.cursor() as cur:
            cur.execute("SELECT id_pnj, nom, description FROM PNJ ORDER BY nom")
            return cur.fetchall()
    except Exception as e:
        print(f"Erreur lors de la récupération des PNJs: {e}")
        return []

def update_pnj(db: Database, pnj_id: int, new_name: str, new_description: str) -> bool:
    
    try:
        with db._connection.cursor() as cur:
            cur.execute(
                "UPDATE PNJ SET nom = %s, description = %s WHERE id_pnj = %s",
                (new_name, new_description, pnj_id)
            )
            db._connection.commit()
            return cur.rowcount > 0
    except Exception as e:
        db._connection.rollback()
        print(f"Erreur lors de la mise à jour du PNJ: {e}")
        return False

def delete_pnj(db: Database, pnj_id: int) -> bool:
    
    try:
        with db._connection.cursor() as cur:
            # D'abord supprimer les dépendances
            cur.execute("DELETE FROM DialoguePNJ WHERE id_pnj = %s", (pnj_id,))
            cur.execute("DELETE FROM PNJ_Quete WHERE id_pnj = %s", (pnj_id,))
            cur.execute("DELETE FROM InventairePNJ WHERE id_pnj = %s", (pnj_id,))
            
            # Puis supprimer le PNJ
            cur.execute("DELETE FROM PNJ WHERE id_pnj = %s", (pnj_id,))
            db._connection.commit()
            return cur.rowcount > 0
    except Exception as e:
        db._connection.rollback()
        print(f"Erreur lors de la suppression du PNJ: {e}")
        return False

# === Dialogues des PNJ ===

def add_pnj_dialogue(db: Database, pnj_id: int, texte: str) -> bool:
    
    try:
        with db._connection.cursor() as cur:
            cur.execute(
                "INSERT INTO DialoguePNJ (id_pnj, texte) VALUES (%s, %s) RETURNING id_dialogue",
                (pnj_id, texte)
            )
            db._connection.commit()
            return cur.fetchone() is not None
    except Exception as e:
        db._connection.rollback()
        print(f"Erreur lors de l'ajout du dialogue: {e}")
        return False

def get_pnj_dialogues(db: Database, pnj_id: int) -> List[str]:
    
    try:
        with db._connection.cursor() as cur:
            cur.execute(
                "SELECT texte FROM DialoguePNJ WHERE id_pnj = %s ORDER BY id_dialogue",
                (pnj_id,)
            )
            return [row[0] for row in cur.fetchall()]
    except Exception as e:
        print(f"Erreur lors de la récupération des dialogues: {e}")
        return []