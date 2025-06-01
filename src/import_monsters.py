from database import Database
import xml.etree.ElementTree as ET

def import_monsters_from_xml(xml_path):
    tree = ET.parse(xml_path)
    root = tree.getroot()

    monsters_batch = []
    drops_batch = []

    with Database() as db:
        with db._connection.cursor() as cur:

            # Précharger les objets pour éviter les SELECT répétés
            cur.execute("SELECT id_objet, nom FROM Objet")
            objets_dict = {nom: id_objet for id_objet, nom in cur.fetchall()}

            for monstre in root.findall("monstre"):
                try:
                    nom = monstre.find("nom").text.strip()
                    attaque = monstre.find("attaque")
                    defense = monstre.find("defense")
                    vie = monstre.find("vie")

                    if None in (attaque, defense, vie):
                        continue

                    attaque = int(attaque.text)
                    defense = int(defense.text)
                    vie = int(vie.text)

                    monsters_batch.append((nom, attaque, defense, vie))

                except Exception:
                    continue

            # Insérer tous les monstres en une seule fois
            cur.executemany("""
                INSERT INTO Monstre (nom, attaque, defense, vie)
                VALUES (%s, %s, %s, %s)
            """, monsters_batch)

            # Récupérer les IDs insérés
            cur.execute("SELECT id_monstre, nom FROM Monstre ORDER BY id_monstre DESC LIMIT %s", (len(monsters_batch),))
            inserted = cur.fetchall()
            nom_to_id_monstre = {nom: id_monstre for id_monstre, nom in inserted}

            # Deuxième passe pour récupérer les drops et lier les bons IDs
            for monstre in root.findall("monstre"):
                try:
                    nom = monstre.find("nom").text.strip()
                    id_monstre = nom_to_id_monstre.get(nom)
                    if not id_monstre:
                        continue

                    for drop in monstre.find("drops"):
                        objet_nom = drop.tag.strip().replace("_"," ").replace("__","_")
                        quantite_elem = drop.find("nombre")
                        probabilite_elem = drop.find("probabilité")
                        quantite = int(quantite_elem.text.strip()) if quantite_elem is not None else 1
                        probabilite = float(probabilite_elem.text.strip()) / 100 if probabilite_elem is not None else 0

                        id_objet = objets_dict.get(objet_nom)

                        if id_objet:
                            drops_batch.append((id_monstre,id_objet,quantite,probabilite))



                except Exception:
                    continue

            # Insertion des butins en une seule fois
            cur.executemany("""
                INSERT INTO Butin (id_monstre, id_objet, quantite, probabilite)
                VALUES (%s, %s, %s, %s)
            """, drops_batch)

            db._connection.commit()

