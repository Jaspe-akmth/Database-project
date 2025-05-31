def import_quests_from_xml(xml_path):
    import xml.etree.ElementTree as ET
    from database import Database

    tree = ET.parse(xml_path)
    root = tree.getroot()

    with Database() as db:
        with db._connection.cursor() as cur:
            for quest in root.findall('quête'):
                nom = quest.find('Nom').text.strip()
                description = quest.find('Descripion').text.strip()
                niveau = int(quest.find('Difficulté').text.strip())
                xp = int(quest.find('Expérience').text.strip())
                recompense = quest.find('Récompenses')

                or_amount = 0
                if recompense is not None and recompense.find('Or') is not None:
                    or_amount = int(recompense.find('Or').text.strip())

                # Vérifie si la quête existe déjà
                cur.execute("SELECT id_quete FROM Quete WHERE nom = %s", (nom,))
                if cur.fetchone():
                    continue

                # Insère la quête
                cur.execute("""
                    INSERT INTO Quete (nom, description, recompense_or, niveau_difficulte, recompense_xp)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id_quete
                """, (nom, description, or_amount, niveau, xp))
                id_quete = cur.fetchone()[0]

                # Lier un objet existant si trouvé
                if recompense is not None and recompense.find('Objets') is not None:
                    objet_nom = recompense.find('Objets').text.strip()

                    cur.execute("SELECT id_objet FROM Objet WHERE nom = %s", (objet_nom,))
                    result = cur.fetchone()
                    if result:
                        id_objet = result[0]
                        cur.execute("""
                            INSERT INTO Quete_Objet (id_quete, id_objet)
                            VALUES (%s, %s)
                        """, (id_quete, id_objet))
                    else:
                        print(f"[!] Objet non trouvé: {objet_nom} (non lié à la quête '{nom}')")

        db._connection.commit()






