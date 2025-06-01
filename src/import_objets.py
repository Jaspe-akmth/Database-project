import csv
from database import Database

def import_objets_from_csv(db, csv_path="data/objets.csv"):
    with open(csv_path, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file, skipinitialspace=True)
        count = 0

        with db._connection.cursor() as cur:
            for row in reader:
                if row['Nom'].lower() == 'nom':
                    continue

                nom = row['Nom'].strip()
                type_objet = row['Type'].strip().lower()
                effet = row.get('Propriétés', '').strip()

                prix_raw = row.get('Prix')
                if prix_raw and prix_raw.strip().isdigit():
                    prix = int(prix_raw.strip())
                else:
                    prix = 0

                try:
                    cur.execute("""
                        INSERT INTO Objet (nom, type, effet, prix)
                        VALUES (%s, %s, %s, %s)
                        ON CONFLICT (nom) DO NOTHING
                    """, (nom, type_objet, effet, prix))
                    count += 1
                except Exception as e:
                    print(f"Erreur lors de l'insertion de {nom} : {e}")

            db._connection.commit()






