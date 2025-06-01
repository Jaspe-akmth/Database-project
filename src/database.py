import psycopg
import psycopg.abc

class Database:
    def __init__(self, host="localhost", port=5432, user="kodi", password="", dbname="infoh303"):
        """
        Creates a database connection.
        """
        self._connection = psycopg.connect(
            host="/var/run/postgresql",  # socket UNIX par défaut
            dbname="infoh303"
        )

    def __enter__(self):
        return self

    def __exit__(self, type, value, traceback):
        self._connection.close()

    def info(self) -> psycopg.ConnectionInfo:
        """
        Return info on the connection
        """
        return self._connection.info

    def initialize_db(self):
        """
        Initialize the database's tables.
        """
        with self._connection.cursor() as cur:
            # Create the new Joueur table
            cur.execute("""
                       CREATE TABLE IF NOT EXISTS Joueur (
                            id INTEGER PRIMARY KEY,
                            username text NOT NULL UNIQUE,
                            password text NOT NULL,
                            level integer DEFAULT 1,
                            xp integer DEFAULT 0,
                            money integer DEFAULT 100,
                            inventory_slots integer DEFAULT 20
                            )
                       """)

            # Drop old tables if they exist

            # Create the new Character table
            cur.execute("""
                        CREATE TABLE IF NOT EXISTS Personnage (
                            id SERIAL PRIMARY KEY,
                            nom text NOT NULL,
                            classe text NOT NULL,
                            vie integer DEFAULT 100,
                            mana integer DEFAULT 50,
                            force integer DEFAULT 10,
                            intelligence integer DEFAULT 10,
                            agilite integer DEFAULT 10,
                            utilisateur text NOT NULL
                        )
                        """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS Objet (
                    id_objet SERIAL PRIMARY KEY,
                    nom TEXT NOT NULL,
                    type TEXT NOT NULL,
                    puissance INTEGER,
                    defense INTEGER,
                    soin INTEGER,
                    effet TEXT,
                    prix INTEGER NOT NULL
                )
            """)

            # Create Inventory table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS Inventaire (
                    id_joueur INTEGER,
                    id_objet INTEGER,
                    quantite INTEGER DEFAULT 1,
                    equipe BOOLEAN DEFAULT FALSE,
                    PRIMARY KEY (id_joueur, id_objet),
                    FOREIGN KEY (id_joueur) REFERENCES Joueur(id),
                    FOREIGN KEY (id_objet) REFERENCES Objet(id_objet)
                )
            """)

            # Table Monstre
            cur.execute("""
                CREATE TABLE IF NOT EXISTS Monstre (
                    id_monstre SERIAL PRIMARY KEY,
                    nom TEXT NOT NULL,
                    attaque INTEGER,
                    defense INTEGER,
                    vie INTEGER
                )
            """)

            # Table Butin
            cur.execute("""
                CREATE TABLE IF NOT EXISTS Butin (
                    id_monstre INTEGER,
                    id_objet INTEGER,
                    quantite INTEGER DEFAULT 1,
                    probabilite FLOAT CHECK (probabilite BETWEEN 0 AND 1),
                    PRIMARY KEY (id_monstre, id_objet),
                    FOREIGN KEY (id_monstre) REFERENCES Monstre(id_monstre),
                    FOREIGN KEY (id_objet) REFERENCES Objet(id_objet)
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS Quete (
                    id_quete SERIAL PRIMARY KEY,
                    nom TEXT NOT NULL,
                    description TEXT,
                    niveau_difficulte INTEGER,
                    recompense_or INTEGER
                )
            """)

            cur.execute("""
               CREATE TABLE IF NOT EXISTS Quete_Objet (
                    id_quete INTEGER,
                    id_objet INTEGER,
                    PRIMARY KEY (id_quete, id_objet),
                    FOREIGN KEY (id_quete) REFERENCES Quete(id_quete),
                    FOREIGN KEY (id_objet) REFERENCES Objet(id_objet)
               )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS Quete_Validation (
                    id_quete INTEGER,
                    id_joueur INTEGER,
                    valide BOOLEAN DEFAULT FALSE,
                    date_validation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (id_quete, id_joueur),
                    FOREIGN KEY (id_quete) REFERENCES Quete(id_quete),
                    FOREIGN KEY (id_joueur) REFERENCES Joueur(id)
                )
                
            """)

            # Table des PNJs
            cur.execute("""
                CREATE TABLE IF NOT EXISTS PNJ (
                    id_pnj SERIAL PRIMARY KEY,
                    nom TEXT NOT NULL UNIQUE,
                    dialogue TEXT
                )
            """)

            # Table PNJ_Quete (relation entre PNJs et Quêtes)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS PNJ_Quete (
                    id_pnj INTEGER REFERENCES PNJ(id_pnj),
                    id_quete INTEGER REFERENCES Quete(id_quete),
                    PRIMARY KEY (id_pnj, id_quete)
                )
            """)

            # Table PNJ_Inventaire (relation entre PNJs et Objets)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS PNJ_Inventaire (
                    id_pnj INTEGER REFERENCES PNJ(id_pnj),
                    id_objet INTEGER REFERENCES Objet(id_objet),
                    quantite INTEGER DEFAULT 1,
                    PRIMARY KEY (id_pnj, id_objet)
                )
            """)






            self._connection.commit()

        # CRUD Operations for Personnage

    def add_personnage(self, nom, classe, vie, mana, force, intelligence, agilite, utilisateur):
        with self._connection.cursor() as cur:
            cur.execute("""
                INSERT INTO Personnage (nom, classe, vie, mana, force, intelligence, agilite, utilisateur)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (nom, classe, vie, mana, force, intelligence, agilite, utilisateur))

            # Create Inventory table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS Inventaire (
                    id_joueur INTEGER,
                    id_objet INTEGER,
                    quantite INTEGER DEFAULT 1,
                    equipe BOOLEAN DEFAULT FALSE,
                    PRIMARY KEY (id_joueur, id_objet),
                    FOREIGN KEY (id_joueur) REFERENCES Joueur(id),
                    FOREIGN KEY (id_objet) REFERENCES Objet(id_objet)
                )
            """)

            self._connection.commit()

    def list_personnages(self, id_joueur):
        with self._connection.cursor() as cur:
            cur.execute("""
               SELECT id_personnage, nom, classe FROM Personnage
               WHERE id_joueur = %s
               """, (id_joueur,))
            return cur.fetchall()

    def get_all_characters_from_database(self):
        with self._connection.cursor() as cur:
            cur.execute("SELECT nom, classe, vie, mana, force, intelligence, agilite, utilisateur FROM Personnage")
            return cur.fetchall()

    def list_players(self):
        """
        Get a list of all player IDs
        """
        with self._connection.cursor() as cur:
            cur.execute("""
            SELECT id_joueur FROM Joueur
            """)
            return [record[0] for record in cur]

    def get_all_players_from_database(self):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT id, username, level, xp, money, inventory_slots
                FROM Joueur
                ORDER BY id
            """)
            return cur.fetchall()

    def get_player_details(self,username):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT id, username, level, xp, money
                FROM Joueur
                WHERE username = %s
            """,(username,))
            return cur.fetchone()

    def update_player_money(self, id: int, change: int) -> bool:
        """
        Update a player's money. Returns False if the player doesn't exist.
        """
        with self._connection.cursor() as cur:
            cur.execute("""
            SELECT argent FROM Joueur
            WHERE id_joueur = %s
            """, (id,))
            money = cur.fetchone()
            if money == None:
                return False
            else:
                new_money = money[0] + change
                # constraint: money must be non-negative
                new_money = max(new_money, 0)
                cur.execute("""
                UPDATE Joueur
                SET argent = %s
                WHERE id_joueur = %s
                """, (new_money, id))

            # Create Inventory table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS Inventaire (
                    id_joueur INTEGER,
                    id_objet INTEGER,
                    quantite INTEGER DEFAULT 1,
                    equipe BOOLEAN DEFAULT FALSE,
                    PRIMARY KEY (id_joueur, id_objet),
                    FOREIGN KEY (id_joueur) REFERENCES Joueur(id),
                    FOREIGN KEY (id_objet) REFERENCES Objet(id_objet)
                )
            """)

            self._connection.commit()
            return True


    def add_player(self, name: str, level=0, xp=0, money=0):
        """
        Create a new player in the database
        """
        with self._connection.cursor() as cur:
            cur.execute("""
                INSERT INTO Joueur (nom_joueur, niveau, xp, argent) values (%s, %s, %s, %s)
                """, (name, level, xp, money))

            # Create Inventory table
            cur.execute("""
                    CREATE TABLE IF NOT EXISTS Inventaire (
                        id_joueur INTEGER,
                        id_objet INTEGER,
                        quantite INTEGER DEFAULT 1,
                        equipe BOOLEAN DEFAULT FALSE,
                        PRIMARY KEY (id_joueur, id_objet),
                        FOREIGN KEY (id_joueur) REFERENCES Joueur(id),
                        FOREIGN KEY (id_objet) REFERENCES Objet(id_objet)
                    )
                """)

            self._connection.commit()


    def add_item_to_inventory(self, player_id, item_id, quantity=1):
        with self._connection.cursor() as cur:
            cur.execute("""
                    INSERT INTO Inventaire (id_joueur, id_objet, quantite)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (id_joueur, id_objet)
                    DO UPDATE SET quantite = Inventaire.quantite + %s
                """, (player_id, item_id, quantity, quantity))
            self._connection.commit()


    def get_inventory(self, player_id):
        with self._connection.cursor() as cur:
            cur.execute("""
                    SELECT o.nom, o.type, o.puissance, o.defense, o.effet, o.prix,
                           i.quantite, i.equipe
                    FROM Inventaire i
                    JOIN Objet o ON i.id_objet = o.id_objet
                    WHERE i.id_joueur = %s
                """, (player_id,))
            return cur.fetchall()


    def equip_item(self, player_id, item_id):
        with self._connection.cursor() as cur:
            cur.execute("""
                    UPDATE Inventaire
                    SET equipe = TRUE
                    WHERE id_joueur = %s AND id_objet = %s
                """, (player_id, item_id))
            self._connection.commit()


    def remove_item(self, player_id, item_id):
        with self._connection.cursor() as cur:
            cur.execute("""
                    DELETE FROM Inventaire
                    WHERE id_joueur = %s AND id_objet = %s
                """, (player_id, item_id))
            self._connection.commit()

    def import_objects_from_csv(self, filepath):
        import csv
        with open(filepath, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            with self._connection.cursor() as cur:
                for row in reader:
                    if not row['Prix'] or not row['Prix'].strip().isdigit():
                        continue

                    nom = row['Nom'].strip()
                    type_ = row['Type'].lower().strip()
                    prix = int(row['Prix'].strip())
                    prop = row['Propriétés'].strip()

                    puissance = defense = soin = effet = None

                    key_value = prop.split(':')
                    if len(key_value) != 2:
                        effet = prop
                    else:
                        key = key_value[0].strip().lower()
                        value = key_value[1].strip()

                        if key == 'puissance d\'attaque' and value.isdigit():
                            puissance = int(value)
                        elif key == 'défense' and value.isdigit():
                            defense = int(value)
                        elif key == 'soin' and value.isdigit():
                            soin = int(value)
                        else:
                            effet = value

                    cur.execute("""
                        INSERT INTO Objet (nom, type, puissance, defense, soin, effet, prix)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,(nom,type_,puissance,defense,soin,effet,prix))

            self._connection.commit()

    def add_monstre(self, nom, attaque, defense, vie):
        with self._connection.cursor() as cur:
            cur.execute("""
                INSERT INTO Monstre (nom, attaque, defense, vie)
                VALUES (%s, %s, %s, %s)
            """, (nom, attaque, defense, vie))
            self._connection.commit()

    def list_monstres(self):
        with self._connection.cursor() as cur:
            cur.execute("SELECT id_monstre, nom, attaque, defense, vie FROM Monstre")
            return cur.fetchall()

    def add_butin(self, id_monstre, id_objet, quantite, probabilite):
        with self._connection.cursor() as cur:
            cur.execute("""
                INSERT INTO Butin (id_monstre, id_objet, quantite, probabilite)
                VALUES (%s, %s, %s, %s)
            """, (id_monstre, id_objet, quantite, probabilite))
            self._connection.commit()

    def get_butins(self,id_monstre):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT o.nom, b.quantite, b.probabilite
                FROM Butin b
                JOIN Objet o ON b.id_objet = o.id_objet
                WHERE b.id_monstre = %s
            """,(id_monstre,))
            return cur.fetchall()

    def object_type_most_frequent_level5(self):
        """
        Retourne le type d'objet le plus souvent offert en récompense de quêtes de niveau 5.
        """
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT o.type, COUNT(*) AS total
                FROM Quete_Objet qo
                JOIN Quete q ON qo.id_quete = q.id_quete
                JOIN Objet o ON qo.id_objet = o.id_objet
                WHERE q.niveau = 5
                GROUP BY o.type
                ORDER BY total DESC
                LIMIT 1
            """)
            return cur.fetchone()  # (type, total)

    def monstres_avec_meilleures_recompenses_par_vie(self, top_n=10):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT m.nom, 
                       SUM(b.quantite * o.prix) AS total_or,
                       m.vie,
                       ROUND(SUM(b.quantite * o.prix)::numeric / NULLIF(m.vie, 0), 2) AS or_par_vie
                FROM Monstre m
                JOIN Butin b ON m.id_monstre = b.id_monstre
                JOIN Objet o ON b.id_objet = o.id_objet
                GROUP BY m.id_monstre, m.nom, m.vie
                ORDER BY or_par_vie DESC
                LIMIT %s;
            """, (top_n,))
            return cur.fetchall()

    def list_quests(self):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT q.id_quete, q.nom, q.description, q.recompense_or, q.recompense_xp, q.niveau_difficulte,
                    STRING_AGG(o.nom, ', ') AS objets
                FROM Quete q
                LEFT JOIN Quete_Objet qo ON q.id_quete = qo.id_quete
                LEFT JOIN Objet o ON qo.id_objet = o.id_objet
                GROUP BY q.id_quete, q.nom, q.description, q.recompense_or, q.recompense_xp, q.niveau_difficulte
                ORDER BY q.id_quete
            """)
            return cur.fetchall()

    def validate_quest(self,player_id,quest_id):
        with self._connection.cursor() as cur:
            # Récompense
            cur.execute("""
                SELECT recompense_or FROM Quete WHERE id_quete = %s
            """,(quest_id,))
            result = cur.fetchone()
            if not result:
                return False
            gold = result[0]

            # Mettre à jour argent
            cur.execute("""
                UPDATE Joueur SET money = money + %s WHERE id = %s
            """,(gold,player_id))

            # Marquer comme validée
            cur.execute("""
                INSERT INTO Quete_Validation (id_quete, id_joueur, valide)
                VALUES (%s, %s, TRUE)
                ON CONFLICT (id_quete, id_joueur) DO UPDATE SET valide = TRUE, date_validation = CURRENT_TIMESTAMP
            """,(quest_id,player_id))

            self._connection.commit()
            return True

    def add_quest(self,nom,description,recomp_or,recomp_xp,niveau,objets_ids=None):
        try:
            with self._connection.cursor() as cur:
                cur.execute("""
                    INSERT INTO Quete (nom, description, recompense_or, recompense_xp, niveau_difficulte)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id_quete
                """,(nom,description,recomp_or,recomp_xp,niveau))

                quest_id = cur.fetchone()[0]

                if objets_ids:
                    for obj_id in objets_ids:
                        cur.execute("""
                            INSERT INTO Quete_Objet (id_quete, id_objet)
                            VALUES (%s, %s)
                        """,(quest_id,obj_id))

                self._connection.commit()
                return quest_id
        except Exception as e:
            print(f"Erreur lors de l'ajout de la quête : {e}")
            self._connection.rollback()
            return None

    def delete_quest(db,quest_id):
        with db._connection.cursor() as cur:
            cur.execute("DELETE FROM Quete WHERE id_quete = %s",(quest_id,))
            db._connection.commit()
            return cur.rowcount > 0  # True si une ligne a été supprimée

    def quest_highest_difficulty(self):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT nom, niveau_difficulte, recompense_or
                FROM Quete
                ORDER BY niveau_difficulte DESC, id_quete ASC
                LIMIT 1;
            """)
            return cur.fetchone()

    def quest_highest_gold(self):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT nom, niveau_difficulte, recompense_or
                FROM Quete
                ORDER BY recompense_or DESC, id_quete ASC
                LIMIT 1;
            """)
            return cur.fetchone()

    def pnj_highest_inventory_value(self):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT p.nom, COALESCE(SUM(o.prix * pi.quantite),0) AS total_or
                FROM PNJ p
                LEFT JOIN PNJ_Inventaire pi ON p.id_pnj = pi.id_pnj
                LEFT JOIN Objet o ON pi.id_objet = o.id_objet
                GROUP BY p.id_pnj, p.nom
                ORDER BY total_or DESC
                LIMIT 1;
            """)
            return cur.fetchone()

    def monstres_avec_meilleures_recompenses_par_vie(self):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT m.nom, COALESCE(SUM(o.prix * b.quantite),0) AS total_or, m.vie, 
                       ROUND(COALESCE(SUM(o.prix * b.quantite),0) / NULLIF(m.vie,0),2) AS ratio
                FROM Monstre m
                LEFT JOIN Butin b ON m.id_monstre = b.id_monstre
                LEFT JOIN Objet o ON b.id_objet = o.id_objet
                GROUP BY m.nom, m.vie
                ORDER BY ratio DESC
                LIMIT 10;
            """)
            return cur.fetchall()

    def object_type_most_frequent_level5(self):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT o.type, COUNT(*) AS total
                FROM Quete q
                JOIN Quete_Objet qo ON q.id_quete = qo.id_quete
                JOIN Objet o ON qo.id_objet = o.id_objet
                WHERE q.niveau_difficulte = 5
                GROUP BY o.type
                ORDER BY total DESC
                LIMIT 1;
            """)
            return cur.fetchone()

    def list_objects(self):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT id_objet, nom, type, effet, prix
                FROM Objet
            """)
            return cur.fetchall()













    def top_players(self, n):
        with self._connection.cursor() as cur:
            cur.execute("""
            SELECT id, username, level, xp, money, inventory_slots FROM Joueur ORDER BY money DESC LIMIT %s
            """, (n,))
            return cur.fetchall()
    
    def player_with_most_chars_with_same_class(self):
        with self._connection.cursor() as cur:
            cur.execute("""
            SELECT cc.id, cc.username, MAX(cc.count) as max
            FROM (
                SELECT j.id, j.username, COUNT(p.*) as count
                FROM Joueur j, Personnage p
                WHERE p.utilisateur = j.username
                GROUP BY p.classe, j.id, j.username
            ) cc
            GROUP BY cc.id, cc.username
            ORDER BY max DESC
            LIMIT 1
            """)
            return cur.fetchone()
