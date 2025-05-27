import json
from database import Database
from interactions import add_pnj, add_pnj_dialogue

def import_pnjs_from_json(json_path):
    with open(json_path, encoding='utf-8') as f:
        data = json.load(f)

    pnj_list = data.get("PNJs") or data.get("NPCs")
    if not isinstance(pnj_list, list):
        print("[❌] Clé 'PNJs' ou 'NPCs' manquante ou invalide.")
        return

    with Database() as db:
        for pnj in pnj_list:
            try:
                nom = pnj["Nom"].strip()
                dialogue = pnj.get("Dialogue", "").strip()  # Peut être une string ou une liste
                description = f"PNJ importé: {nom}"  # tu peux changer selon le contexte

                # Ajouter le PNJ
                success = add_pnj(db, nom, description)
                if not success:
                    print(f"[❌] Impossible d'ajouter le PNJ '{nom}'")
                    continue

                # Récupérer son id
                with db._connection.cursor() as cur:
                    cur.execute("SELECT id_pnj FROM PNJ WHERE nom = %s", (nom,))
                    id_pnj = cur.fetchone()[0]

                # Ajouter les dialogues
                if isinstance(dialogue, str):
                    add_pnj_dialogue(db, id_pnj, dialogue)
                elif isinstance(dialogue, list):
                    for d in dialogue:
                        add_pnj_dialogue(db, id_pnj, d)

                # TODO: Ajouter l’inventaire si tu as les objets en base
                inventory = pnj.get("Inventaire", [])
                for item_name in inventory:
                    item_name = item_name.strip()

                    # Récupérer l’id de l’objet par son nom
                    with db._connection.cursor() as cur:
                        cur.execute("SELECT id_objet, prix FROM Objet WHERE nom = %s", (item_name,))
                        res = cur.fetchone()
                        if res:
                            id_objet, prix = res
                            # Ajouter à l’inventaire du PNJ
                            cur.execute("""
                                INSERT INTO InventairePNJ (id_pnj, id_objet, quantite, prix)
                                VALUES (%s, %s, 1, %s)
                                ON CONFLICT (id_pnj, id_objet) DO UPDATE
                                SET quantite = InventairePNJ.quantite + 1
                            """, (id_pnj, id_objet, prix))
                        else:
                            print(f"[⚠️] Objet non trouvé en base : {item_name}")

                db._connection.commit()
                print(f"[✅] PNJ '{nom}' importé avec succès.")

            except Exception as e:
                db._connection.rollback()
                print(f"[❌] Erreur pour le PNJ '{pnj.get('Nom', 'Inconnu')}': {e}")

if __name__ == "__main__":
    import_pnjs_from_json("/Users/malika/PycharmProject/projet-info-h303/data/pnjs.json")
