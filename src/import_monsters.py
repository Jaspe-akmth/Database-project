from database import Database
import xml.etree.ElementTree as ET

def import_monsters_from_xml(xml_path):
    tree = ET.parse(xml_path)
    root = tree.getroot()

    with Database() as db:
        for monstre in root.findall("monstre"):
            try:
                nom = monstre.find("nom").text.strip()
                attaque = monstre.find("attaque")
                defense = monstre.find("defense")
                vie = monstre.find("vie")

                if None in (attaque, defense, vie):
                    continue  # Monstre incomplet

                attaque = int(attaque.text)
                defense = int(defense.text)
                vie = int(vie.text)

                # Ajout du monstre
                db.add_monstre(nom, attaque, defense, vie)

                # Récupération de l'ID du monstre inséré
                with db._connection.cursor() as cur:
                    cur.execute("SELECT id_monstre FROM Monstre WHERE nom = %s ORDER BY id_monstre DESC LIMIT 1", (nom,))
                    res = cur.fetchone()
                    if not res:
                        continue
                    id_monstre = res[0]

                # Ajout des butins
                for drop in monstre.findall("drops/drop"):
                    objet_nom = drop.find("objet").text.strip()
                    quantite = int(drop.find("quantite").text)
                    probabilite = float(drop.find("probabilite").text)

                    # Trouver l'objet dans la table Objet
                    with db._connection.cursor() as cur:
                        cur.execute("SELECT id_objet FROM Objet WHERE nom = %s", (objet_nom,))
                        obj = cur.fetchone()
                        if obj:
                            id_objet = obj[0]
                            db.add_butin(id_monstre, id_objet, quantite, probabilite)
            except Exception:
                continue
