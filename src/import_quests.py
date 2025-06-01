import xml.etree.ElementTree as ET
from database import Database

def import_quests_from_xml(xml_path):
    tree = ET.parse(xml_path)
    root = tree.getroot()
    inserted_count = 0
    ignored_count = 0

    with Database() as db:
        with db._connection.cursor() as cur:
            for quete in root.findall("quête"):
                try:
                    nom = quete.findtext("Nom", "").strip()
                    description = quete.findtext("Descripion", "").strip()
                    or_ = int(quete.find("Récompenses/Or").text.strip())
                    xp = int(quete.findtext("Expérience", "0"))
                    diff = int(quete.findtext("Difficulté", "1"))

                    # Vérifie si la quête existe déjà
                    cur.execute("SELECT 1 FROM Quete WHERE nom = %s", (nom,))
                    if cur.fetchone():
                        ignored_count += 1
                        continue

                    # Insère la quête et récupère l'ID
                    cur.execute("""
                        INSERT INTO Quete (nom, description, recompense_or, recompense_xp, niveau_difficulte)
                        VALUES (%s, %s, %s, %s, %s)
                        RETURNING id_quete
                    """, (nom, description, or_, xp, diff))
                    quest_id = cur.fetchone()[0]
                    inserted_count += 1

                    # Gère l’objet en récompense (s’il existe)
                    objets_elem = quete.find("Récompenses/Objets")
                    if objets_elem is not None:
                        obj_nom = objets_elem.text.strip()
                        cur.execute("SELECT id_objet FROM Objet WHERE nom = %s", (obj_nom,))
                        row = cur.fetchone()
                        if row:
                            obj_id = row[0]
                            cur.execute("""
                                INSERT INTO Quete_Objet (id_quete, id_objet)
                                VALUES (%s, %s)
                            """, (quest_id, obj_id))

                except Exception as e:
                    print(f"⚠️ Erreur dans une quête : {e}")
                    continue

            # 🔧 Met à jour proprement la séquence
            # cur.execute("""
            #     SELECT setval('quete_id_quete_seq', (SELECT MAX(id_quete) FROM Quete), false)
            # """)

            db._connection.commit()

    print(f"✅ {inserted_count} quêtes ajoutées, {ignored_count} ignorées.")









