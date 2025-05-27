from database import Database
from typing import Optional, List, Tuple, Union

def create_quest(db: Database, name: str, description: str, difficulty: int,
                gold_reward: int, xp_reward: int) -> Optional[int]:
    """
    Crée une nouvelle quête
    
    Args:
        db: Instance de la base de données
        name: Nom de la quête
        description: Description de la quête
        difficulty: Niveau de difficulté (1-10)
        gold_reward: Récompense en or
        xp_reward: Récompense en points d'expérience
        
    Returns:
        Optional[int]: ID de la quête créée ou None en cas d'échec
    """
    try:
        with db._connection.cursor() as cur:
            cur.execute(
                """
                INSERT INTO Quete (nom, description, difficulte, recompense_or, recompense_xp)
                VALUES (%s, %s, %s, %s, %s) RETURNING id_quete
                """,
                (name, description, difficulty, gold_reward, xp_reward)
            )
            db._connection.commit()
            result = cur.fetchone()
            return result[0] if result else None
    except Exception as e:
        db._connection.rollback()
        print(f"Erreur lors de la création de la quête: {e}")
        return None

def assign_quest_to_pnj(db: Database, pnj_id: int, quest_id: int) -> bool:
    """
    Attribue une quête à un PNJ
    
    Args:
        db: Instance de la base de données
        pnj_id: ID du PNJ
        quest_id: ID de la quête
        
    Returns:
        bool: True si l'attribution a réussi, False sinon
    """
    try:
        with db._connection.cursor() as cur:
            cur.execute(
                "INSERT INTO PNJ_Quete (id_pnj, id_quete) VALUES (%s, %s)",
                (pnj_id, quest_id)
            )
            db._connection.commit()
            return cur.rowcount > 0
    except Exception as e:
        db._connection.rollback()
        print(f"Erreur lors de l'attribution de la quête: {e}")
        return False

def get_quests_from_pnj(db: Database, pnj_id: int) -> List[Tuple[int, str, str]]:
    """
    Récupère toutes les quêtes attribuées à un PNJ
    
    Args:
        db: Instance de la base de données
        pnj_id: ID du PNJ
        
    Returns:
        List[Tuple[id, nom, description]]: Liste des quêtes avec ID, nom et description
    """
    try:
        with db._connection.cursor() as cur:
            cur.execute(
                """
                SELECT Q.id_quete, Q.nom, Q.description, Q.difficulte, 
                       Q.recompense_or, Q.recompense_xp
                FROM Quete Q
                JOIN PNJ_Quete PQ ON Q.id_quete = PQ.id_quete
                WHERE PQ.id_pnj = %s
                ORDER BY Q.difficulte
                """,
                (pnj_id,)
            )
            return cur.fetchall()
    except Exception as e:
        print(f"Erreur lors de la récupération des quêtes: {e}")
        return []

def add_item_reward_to_quest(db: Database, quest_id: int, item_id: int, quantity: int = 1) -> bool:
    """
    Ajoute un objet comme récompense à une quête
    
    Args:
        db: Instance de la base de données
        quest_id: ID de la quête
        item_id: ID de l'objet
        quantity: Quantité de l'objet à donner
        
    Returns:
        bool: True si l'ajout a réussi, False sinon
    """
    try:
        with db._connection.cursor() as cur:
            cur.execute(
                """
                INSERT INTO RecompenseQuete (id_quete, id_objet, quantite)
                VALUES (%s, %s, %s)
                """,
                (quest_id, item_id, quantity)
            )
            db._connection.commit()
            return cur.rowcount > 0
    except Exception as e:
        db._connection.rollback()
        print(f"Erreur lors de l'ajout de la récompense: {e}")
        return False

def get_quest_rewards(db: Database, quest_id: int) -> Tuple[List[Tuple[int, str, int]], int, int]:
    """
    Récupère toutes les récompenses d'une quête
    
    Args:
        db: Instance de la base de données
        quest_id: ID de la quête
        
    Returns:
        Tuple: (Liste des objets récompense, or, xp)
    """
    try:
        with db._connection.cursor() as cur:
            # Récupère les récompenses objets
            cur.execute(
                """
                SELECT O.id_objet, O.nom, R.quantite
                FROM RecompenseQuete R
                JOIN Objet O ON R.id_objet = O.id_objet
                WHERE R.id_quete = %s
                """,
                (quest_id,)
            )
            item_rewards = cur.fetchall()
            
            # Récupère les récompenses or et xp
            cur.execute(
                "SELECT recompense_or, recompense_xp FROM Quete WHERE id_quete = %s",
                (quest_id,)
            )
            gold, xp = cur.fetchone()
            
            return (item_rewards, gold, xp)
    except Exception as e:
        print(f"Erreur lors de la récupération des récompenses: {e}")
        return ([], 0, 0)

def complete_quest(db: Database, player_id: int, quest_id: int) -> Union[bool, str]:
    """
    Complète une quête pour un joueur et attribue les récompenses
    
    Args:
        db: Instance de la base de données
        player_id: ID du joueur
        quest_id: ID de la quête
        
    Returns:
        Union[bool, str]: True si réussite, False si échec, ou message d'erreur
    """
    try:
        with db._connection.cursor() as cur:
            # Vérifier si le joueur a déjà complété cette quête
            cur.execute(
                "SELECT 1 FROM QueteCompletee WHERE id_joueur = %s AND id_quete = %s",
                (player_id, quest_id)
            )
            if cur.fetchone():
                return "Quête déjà complétée"
            
            # Récupérer les récompenses
            item_rewards, gold, xp = get_quest_rewards(db, quest_id)
            
            # Démarrer une transaction
            db._connection.autocommit = False
            
            try:
                # Ajouter l'or et l'XP
                cur.execute(
                    "UPDATE Joueur SET or_jeu = or_jeu + %s, xp = xp + %s WHERE id_joueur = %s",
                    (gold, xp, player_id)
                )
                
                # Ajouter les objets
                for item_id, _, quantity in item_rewards:
                    cur.execute(
                        """
                        INSERT INTO InventaireJoueur (id_joueur, id_objet, quantite)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (id_joueur, id_objet) DO UPDATE
                        SET quantite = InventaireJoueur.quantite + EXCLUDED.quantite
                        """,
                        (player_id, item_id, quantity)
                    )
                
                # Marquer la quête comme complétée
                cur.execute(
                    "INSERT INTO QueteCompletee (id_joueur, id_quete) VALUES (%s, %s)",
                    (player_id, quest_id)
                )
                
                db._connection.commit()
                return True
            except Exception as e:
                db._connection.rollback()
                return f"Erreur lors de l'attribution des récompenses: {e}"
            finally:
                db._connection.autocommit = True
    except Exception as e:
        return f"Erreur lors de la complétion de la quête: {e}"
