import xml.etree.ElementTree as ET
from database import Database

def import_monsters_from_xml(db, xml_path):
    tree = ET.parse(xml_path)
    root = tree.getroot()

    with Database() as db:
        with db._connection.cursor() as cur:
            # Nettoyer les tables avant l'import
            cur.execute("DELETE FROM Butin")
            cur.execute("DELETE FROM Monstre")
            cur.execute("ALTER SEQUENCE monstre_id_monstre_seq RESTART WITH 1")  # Ajuste le nom si besoin
            db._connection.commit()

            # Dictionnaire des objets
            cur.execute("SELECT id_objet, nom FROM Objet")
            objets_dict = {nom.strip().lower().replace("_", " ").replace("-", " "): id_objet for id_objet, nom in cur.fetchall()}

            for monstre in root.findall("monstre"):
                nom = monstre.findtext("nom", "").strip()
                attaque = int(monstre.findtext("attaque", "0"))
                defense = int(monstre.findtext("defense", "0"))
                vie = int(monstre.findtext("vie", "0"))
                butin_or = 0
                proba_or = 0.0

                # Parcours des drops
                drops = monstre.find("drops")
                drops_list = []
                if drops is not None:
                    for element in drops:
                        objet_nom_brut = element.tag.strip()
                        objet_nom = objet_nom_brut.replace("_", " ").replace("-", " ").lower()
                        quantite = int(element.findtext("nombre", "1").strip())
                        proba_raw = element.findtext("probabilité", "1").strip().replace(",", ".")
                        probabilite = float(proba_raw) / 100 if float(proba_raw) > 1 else float(proba_raw)

                        if objet_nom == "or":
                            butin_or = quantite
                            proba_or = probabilite
                        else:
                            id_objet = objets_dict.get(objet_nom)
                            if id_objet:
                                drops_list.append((id_objet, quantite, probabilite))


                # Insérer le monstre
                cur.execute("""
                    INSERT INTO Monstre (nom, attaque, defense, vie, butin_or, probabilite_or)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id_monstre
                """, (nom, attaque, defense, vie, butin_or, proba_or))
                id_monstre = cur.fetchone()[0]

                # Insérer les butins objets
                for id_objet, quantite, probabilite in drops_list:
                    cur.execute("""
                        INSERT INTO Butin (id_monstre, id_objet, quantite, probabilite)
                        VALUES (%s, %s, %s, %s)
                    """, (id_monstre, id_objet, quantite, probabilite))

        db._connection.commit()








