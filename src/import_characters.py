import json
from database import Database


def import_characters_from_json(json_path):
    with open(json_path,"r",encoding="utf-8") as f:
        data = json.load(f)

    personnages = data.get("personnages",[])

    with Database() as db:
        for perso in personnages:
            try:
                # Tentative de conversion pour valider les valeurs
                vie = int(perso["Vie"])
                mana = int(perso["Mana"])
                force = int(perso["Force"])
                intelligence = int(perso["Intelligence"])
                agilite = int(perso["Agilite"])

                db.add_personnage(
                    nom=perso["Nom"],
                    classe=perso["Classe"],
                    vie=vie,
                    mana=mana,
                    force=force,
                    intelligence=intelligence,
                    agilite=agilite,
                    utilisateur=perso["utilisateur"]
                )
            except ValueError:
                pass
            except Exception as e:
               pass
