from database import Database
import xml.etree.ElementTree as ET

def import_quests_from_xml(xml_path):
    tree = ET.parse(xml_path)
    root = tree.getroot()

    with Database() as db:
        for quete in root.findall("quête"):
            try:
                name = quete.find("Nom").text.strip()
                desc = quete.find("Descripion").text.strip()
                level = int(quete.find("Difficulté").text.strip())
                recompenses = [(
                    'xp', int(quete.find("Expérience").text.strip())
                )]
                for recompense in quete.find("Récompenses").iter():
                    match recompense.tag:
                        case "Or":
                            recompense.append(('or', int(recompense.text.strip())))
                        case "Objets":
                            item_id = int(db.get_item_id_by_name(recompense.text.strip()))
                            recompense.append(('item', item_id))
                questid = db.add_quest(name, desc, level)[0]
                for recompense in recompenses:
                    
            except e:
                continue

