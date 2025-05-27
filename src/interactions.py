from database import Database
from typing import List, Tuple, Union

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

# === Achat/Vente d'objets ===

def buy_item_from_pnj(db: Database, player_id: int, pnj_id: int, item_id: int) -> Union[bool, str]:
    
    try:
        with db._connection.cursor() as cur:
            # Vérifier la disponibilité et le prix
            cur.execute(
                """
                SELECT prix, quantite FROM InventairePNJ
                WHERE id_pnj = %s AND id_objet = %s
                """,
                (pnj_id, item_id)
            )
            result = cur.fetchone()
            
            if not result:
                return "Objet non disponible chez ce PNJ"
            
            price, quantity = result
            
            if quantity <= 0:
                return "Rupture de stock"
            
            # Vérifier les fonds du joueur
            cur.execute(
                "SELECT or_jeu FROM Joueur WHERE id_joueur = %s",
                (player_id,)
            )
            player_gold = cur.fetchone()[0]
            
            if player_gold < price:
                return "Fonds insuffisants"
            
            # Démarrer la transaction
            db._connection.autocommit = False
            
            try:
                # Débiter le joueur
                cur.execute(
                    "UPDATE Joueur SET or_jeu = or_jeu - %s WHERE id_joueur = %s",
                    (price, player_id)
                )
                
                # Ajouter l'objet au joueur
                cur.execute(
                    """
                    INSERT INTO InventaireJoueur (id_joueur, id_objet, quantite)
                    VALUES (%s, %s, 1)
                    ON CONFLICT (id_joueur, id_objet) DO UPDATE
                    SET quantite = InventaireJoueur.quantite + 1
                    """,
                    (player_id, item_id)
                )
                
                # Retirer l'objet du PNJ
                cur.execute(
                    "UPDATE InventairePNJ SET quantite = quantite - 1 WHERE id_pnj = %s AND id_objet = %s",
                    (pnj_id, item_id)
                )
                
                db._connection.commit()
                return True
            except Exception as e:
                db._connection.rollback()
                return f"Erreur lors de la transaction: {e}"
            finally:
                db._connection.autocommit = True
    except Exception as e:
        return f"Erreur lors de l'achat: {e}"

def sell_item_to_pnj(db: Database, player_id: int, pnj_id: int, item_id: int) -> Union[bool, str]:
    
    try:
        with db._connection.cursor() as cur:
            # Vérifier que le joueur possède l'objet
            cur.execute(
                """
                SELECT quantite FROM InventaireJoueur
                WHERE id_joueur = %s AND id_objet = %s
                """,
                (player_id, item_id)
            )
            result = cur.fetchone()
            
            if not result or result[0] <= 0:
                return "Objet non possédé ou quantité insuffisante"
            
            # Récupérer le prix de base de l'objet
            cur.execute(
                "SELECT prix FROM Objet WHERE id_objet = %s",
                (item_id,)
            )
            base_price = cur.fetchone()[0]
            
            # Le PNJ achète à 75% du prix de base
            sell_price = int(base_price * 0.75)
            
            # Démarrer la transaction
            db._connection.autocommit = False
            
            try:
                # Créditer le joueur
                cur.execute(
                    "UPDATE Joueur SET or_jeu = or_jeu + %s WHERE id_joueur = %s",
                    (sell_price, player_id)
                )
                
                # Retirer l'objet du joueur
                cur.execute(
                    """
                    UPDATE InventaireJoueur SET quantite = quantite - 1
                    WHERE id_joueur = %s AND id_objet = %s
                    """,
                    (player_id, item_id)
                )
                
                # Ajouter l'objet au PNJ
                cur.execute(
                    """
                    INSERT INTO InventairePNJ (id_pnj, id_objet, quantite, prix)
                    VALUES (%s, %s, 1, %s)
                    ON CONFLICT (id_pnj, id_objet) DO UPDATE
                    SET quantite = InventairePNJ.quantite + 1
                    """,
                    (pnj_id, item_id, base_price)
                )
                
                # Supprimer l'entrée si la quantité tombe à 0
                cur.execute(
                    """
                    DELETE FROM InventaireJoueur 
                    WHERE id_joueur = %s AND id_objet = %s AND quantite <= 0
                    """,
                    (player_id, item_id)
                )
                
                db._connection.commit()
                return True
            except Exception as e:
                db._connection.rollback()
                return f"Erreur lors de la transaction: {e}"
            finally:
                db._connection.autocommit = True
    except Exception as e:
        return f"Erreur lors de la vente: {e}"