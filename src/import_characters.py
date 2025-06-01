import json
from database import Database

def import_characters_from_json(db, json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    personnages = data.get("personnages", [])
    batch = []

    for perso in personnages:
        try:
            vie = int(perso["Vie"])
            mana = int(perso["Mana"])
            force = int(perso["Force"])
            intelligence = int(perso["Intelligence"])
            agilite = int(perso["Agilite"])

            batch.append((
                perso["Nom"],
                perso["Classe"],
                vie,
                mana,
                force,
                intelligence,
                agilite,
                perso["utilisateur"]
            ))

        except (ValueError, KeyError):
            continue  # Ignore les persos invalides

    with Database() as db:
        with db._connection.cursor() as cur:
            # 🔥 Vider la table avant l'import
            cur.execute("DELETE FROM Personnage")
            db._connection.commit()

            # 🛠️ Insérer les personnages
            cur.executemany("""
                INSERT INTO Personnage (nom, classe, vie, mana, force, intelligence, agilite, utilisateur)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, batch)

            db._connection.commit()


