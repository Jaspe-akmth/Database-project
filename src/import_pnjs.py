import json
from collections import Counter

def import_pnjs_from_json(db, filepath):
    import json
    with open(filepath, encoding='utf-8') as f:
        data = json.load(f)

    with db._connection.cursor() as cur:
        for pnj in data['PNJs']:
            nom = pnj.get('Nom')
            dialogue = pnj.get('Dialogue','')

            cur.execute("""
                INSERT INTO PNJ (nom, dialogue) VALUES (%s, %s)
                ON CONFLICT (nom) DO NOTHING
                RETURNING id_pnj
            """,(nom,dialogue))
            result = cur.fetchone()
            if result:
                pnj_id = result[0]
            else:
                cur.execute("SELECT id_pnj FROM PNJ WHERE nom = %s",(nom,))
                pnj_id = cur.fetchone()[0]

            # Nettoyage avant import
            cur.execute("DELETE FROM PNJ_Quete WHERE id_pnj = %s",(pnj_id,))
            cur.execute("DELETE FROM PNJ_Inventaire WHERE id_pnj = %s",(pnj_id,))

            # Quêtes
            for quete_name in pnj.get('Quêtes',[]):
                quete_nom_complet = quete_name.strip()
                cur.execute("SELECT id_quete FROM Quete WHERE nom = %s LIMIT 1",(quete_nom_complet,))
                q = cur.fetchone()
                if q:
                    cur.execute("""
                        INSERT INTO PNJ_Quete (id_pnj, id_quete) VALUES (%s, %s)
                        ON CONFLICT DO NOTHING
                    """,(pnj_id,q[0]))

            # Inventaire : Compter les occurrences
            item_counts = Counter(pnj.get('Inventaire',[]))
            for objet_nom,count in item_counts.items():
                objet_nom_clean = objet_nom.strip().lower()
                cur.execute("SELECT id_objet FROM Objet WHERE LOWER(TRIM(nom)) = %s LIMIT 1",(objet_nom_clean,))
                o = cur.fetchone()
                if o:
                    cur.execute("""
                        INSERT INTO PNJ_Inventaire (id_pnj, id_objet, quantite) VALUES (%s, %s, %s)
                        ON CONFLICT (id_pnj, id_objet) DO UPDATE SET quantite = EXCLUDED.quantite
                    """,(pnj_id,o[0],count))

        db._connection.commit()
