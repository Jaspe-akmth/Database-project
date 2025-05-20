import psycopg2

class Database:
    def __init__(self, dbname='rpg', user='postgres', password='postgres', host='localhost', port='5432'):
        try:
            self._connection = psycopg2.connect(
                dbname=dbname,
                user=user,
                password=password,
                host=host,
                port=port
            )
            self._connection.autocommit = True
            print("Connexion à la base de données réussie.")
        except Exception as e:
            print(f"Erreur de connexion à la base de données : {e}")
            self._connection = None

    def close(self):
        if self._connection:
            self._connection.close()
            print("Connexion fermée.")
