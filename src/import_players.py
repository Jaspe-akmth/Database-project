import csv
from database import Database


def import_players_from_csv(csv_path):
    batch = []

    with open(csv_path,newline='',encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            try:
                id_ = int(row["ID"])
                username = row["NomUtilisateur"]
                level = int(float(row["Niveau"]))
                xp = int(float(row["XP"])) if row["XP"] else 0
                money = int(float(row["Monnaie"])) if row["Monnaie"] else 0
                slots = int(float(row["SlotsInventaire"]))

                # 🔐 Mot de passe commun pour tous les joueurs importés
                default_password = "123456"
                batch.append((id_,username,default_password,level,xp,money,slots))

            except Exception as e:
                print(f"⚠️ Ligne ignorée ({row.get('NomUtilisateur')}): {e}")
                continue

    with Database() as db:
        with db._connection.cursor() as cur:
            cur.executemany("""
                INSERT INTO Joueur (id, username, password, level, xp, money, inventory_slots)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (username) DO NOTHING
            """,batch)

            # 🔁 Met à jour la séquence pour que les prochains ID soient corrects
            cur.execute("""
                SELECT setval('joueur_id_seq', (SELECT MAX(id) FROM Joueur) + 1, false)
            """)

            db._connection.commit()








