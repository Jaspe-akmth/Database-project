import csv
from database import Database

def import_players_from_csv(csv_path):
    batch = []

    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            try:
                id_ = int(row["ID"])
                username = row["NomUtilisateur"]
                level = int(float(row["Niveau"]))
                xp = int(float(row["XP"])) if row["XP"] else 0
                money = int(float(row["Monnaie"])) if row["Monnaie"] else 0
                slots = int(float(row["SlotsInventaire"]))

                batch.append((id_, username, "imported", level, xp, money, slots))

            except Exception as e:
                continue

    with Database() as db:
        with db._connection.cursor() as cur:
            batch.append((id_,username,"imported",level,xp,money,slots))

            cur.executemany("""
                INSERT INTO Joueur (id, username, password, level, xp, money, inventory_slots)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (username) DO NOTHING
            """,batch)

            db._connection.commit()






