import psycopg

def reset_database():
    with psycopg.connect(host="/var/run/postgresql", dbname="infoh303") as conn:
        with conn.cursor() as cur:
            # List of all tables to drop
            tables = [
                "Inventaire", "Butin", "Quete_Validation", "Quete_Objet", "Quete",
                "Personnage", "Joueur", "PNJ_Inventaire", "PNJ_Quete", "PNJ",
                "Monstre", "Objet"
            ]

            # Drop all tables
            for table in tables:
                try:
                    cur.execute(f"DROP TABLE IF EXISTS {table} CASCADE;")
                    print(f"Dropped table {table}.")
                except Exception as e:
                    print(f"Error dropping {table}: {e}")

            conn.commit()
            print("✅ Database reset complete.")

if __name__ == "__main__":
    reset_database()
