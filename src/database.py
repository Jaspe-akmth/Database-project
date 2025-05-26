import psycopg
import psycopg.abc

class Database:
    def __init__(self, host="localhost", port=5432, user="kodi", password="", dbname="infoh303"):
        """
        Creates a database connection.
        """
        self._connection = psycopg.connect(
            host=host, port=port, user=user, password=password, dbname=dbname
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
                           id serial PRIMARY KEY,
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
                            id serial PRIMARY KEY,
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
                    niveau INTEGER NOT NULL
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS QueteRecompense (
                    id_quete INTEGER,
                    money INTEGER DEFAULT 0,
                    xp INTEGER DEFAULT 0,
                    id_objet INTEGER,
                    FOREIGN KEY (id_objet) REFERENCES Objet(id_objet),
                    FOREIGN KEY (id_quete) REFERENCES Quete(id_quete)
                )
            """)

            self._connection.commit()

        # CRUD Operations for Personnage

    def add_personnage(self, nom, classe, force, agilite, intelligence, pv, mana, id_joueur):
        with self._connection.cursor() as cur:
            cur.execute("""
              INSERT INTO Personnage (nom, classe, force, agilite, intelligence, pv, mana, id_joueur)
              VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
              """, (nom, classe, force, agilite, intelligence, pv, mana, id_joueur))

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

    def list_players(self):
        """
        Get a list of all player IDs
        """
        with self._connection.cursor() as cur:
            cur.execute("""
            SELECT id_joueur FROM Joueur
            """)
            return [record[0] for record in cur]

    def list_player_names(self):
        """
        Get a list of all players with their ID and name
        """
        with self._connection.cursor() as cur:
            cur.execute("""
            SELECT id_joueur, nom_joueur FROM Joueur
            """)
            return [record for record in cur]

    def get_player_details(self, id: int):
        """
        Get the name, level, xp and money of a player
        """
        with self._connection.cursor() as cur:
            cur.execute("""
            SELECT nom_joueur, niveau, xp, argent FROM Joueur
            WHERE id_joueur = %s
            """, (id,))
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
                    """, (nom, type_, puissance, defense, soin, effet, prix))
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

    def get_butins(self, id_monstre):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT o.nom, b.quantite, b.probabilite
                FROM Butin b
                JOIN Objet o ON b.id_objet = o.id_objet
                WHERE b.id_monstre = %s
            """, (id_monstre,))
            return cur.fetchall()
    
    def add_quest(self, name, desc, level):
        with self._connection.cursor() as cur:
            cur.execute("""
                INSERT INTO Quetes (nom, description, niveau)
                VALUES (%s, %s, %s)
            """, (name, desc, level))
            return cur.fetchone()
    
    def get_item_id_by_name(self, name):
        with self._connection.cursor() as cur:
            cur.execute("""
                SELECT id_objet FROM Objets WHERE nom = %s
            """, (name,))
            return cur.fetchone()[0]
        
    def top_players(self, n):
        with self._connection.cursor() as cur:
            cur.execute("""
            SELECT id, username, money FROM Joueur ORDER BY money DESC LIMIT %s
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
