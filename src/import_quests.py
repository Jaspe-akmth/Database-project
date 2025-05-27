from database import Database
from système_de_quêtes import create_quest, add_item_reward_to_quest
import xml.etree.ElementTree as ET

def import_quests_from_xml(xml_path):
    tree = ET.parse(xml_path)
    root = tree.getroot()

    with Database() as db:
        for quete in root.findall("quête"):
            try:
                name = quete.find("Nom").text.strip()
                desc = quete.find("Descripion").text.strip()  # ⚠️ volontairement laissé tel quel
                difficulty = int(quete.find("Difficulté").text.strip())
                xp = int(quete.find("Expérience").text.strip())

                gold = 0
                item_name = None

                recompenses_elem = quete.find("Récompenses")
                if recompenses_elem is not None:
                    for child in recompenses_elem:
                        if child.tag == "Or":
                            gold = int(child.text.strip())
                        elif child.tag == "Objets":
                            item_name = child.text.strip()

                # Créer la quête
                quest_id = create_quest(
                    db,
                    name=name,
                    description=desc,
                    difficulty=difficulty,
                    gold_reward=gold,
                    xp_reward=xp
                )

                # Ajouter la récompense objet si elle existe
                if quest_id and item_name:
                    with db._connection.cursor() as cur:
                        cur.execute("SELECT id_objet FROM Objet WHERE nom = %s", (item_name,))
                        row = cur.fetchone()
                        if row:
                            item_id = row[0]
                            add_item_reward_to_quest(db, quest_id, item_id)
                        else:
                            print(f"[⚠️] Objet '{item_name}' introuvable.")

            except Exception as e:
                print(f"[❌] Erreur lors de l'import d'une quête : {e}")
                continue

if __name__ == "__main__":
    import_quests_from_xml("../data/quetes.xml")

