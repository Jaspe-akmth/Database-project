from database import Database

class GameObject:
    def __init__(self, id_objet, nom, type_objet, puissance=None, defense=None, soin=None, effet=None, prix=0):
        self.id = id_objet
        self.nom = nom
        self.type = type_objet  # "arme", "armure", "potion", "artefact"
        self.puissance = puissance
        self.defense = defense
        self.soin = soin
        self.effet = effet
        self.prix = prix

    def __str__(self):
        desc = f"{self.nom} ({self.type}) - Prix : {self.prix} PO"
        if self.type == "arme":
            desc += f" | Puissance : {self.puissance}"
        elif self.type == "armure":
            desc += f" | Défense : {self.defense}"
        elif self.type == "potion":
            desc += f" | Soin : {self.soin}"
        elif self.type == "artefact":
            desc += f" | Effet : {self.effet}"
        return desc



def list_objects(db: Database):
    with db._connection.cursor() as cur:
        cur.execute("SELECT id_objet, nom, type, puissance, defense, soin, effet, prix FROM Objet")
        rows = cur.fetchall()
        return [GameObject(*row) for row in rows]

