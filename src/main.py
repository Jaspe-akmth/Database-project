from database import Database
from pnj import add_pnj, list_pnjs, add_pnj_dialogue, get_pnj_dialogues, buy_item_from_pnj, sell_item_to_pnj
from quest import create_quest, assign_quest_to_pnj, get_quests_from_pnj, complete_quest

def main():
    db = Database() 

    while True:
        print("\n===== MENU PRINCIPAL =====")
        print("1. Ajouter un PNJ")
        print("2. Lister les PNJ")
        print("3. Ajouter un dialogue à un PNJ")
        print("4. Créer une quête")
        print("5. Assigner une quête à un PNJ")
        print("6. Voir les quêtes d’un PNJ")
        print("7. Compléter une quête")
        print("8. Acheter un objet à un PNJ")
        print("9. Vendre un objet à un PNJ")
        print("0. Quitter")
        choix = input("Choix: ")

        if choix == "1":
            nom = input("Nom du PNJ: ")
            desc = input("Description: ")
            if add_pnj(db, nom, desc):
                print("PNJ ajouté.")
        elif choix == "2":
            pnjs = list_pnjs(db)
            for p in pnjs:
                print(f"ID: {p[0]} - Nom: {p[1]} - Desc: {p[2]}")
        elif choix == "3":
            pnj_id = int(input("ID du PNJ: "))
            texte = input("Texte du dialogue: ")
            if add_pnj_dialogue(db, pnj_id, texte):
                print("Dialogue ajouté.")
        elif choix == "4":
            nom = input("Nom de la quête: ")
            desc = input("Description: ")
            diff = int(input("Difficulté (1-10): "))
            or_recomp = int(input("Or: "))
            xp_recomp = int(input("XP: "))
            q_id = create_quest(db, nom, desc, diff, or_recomp, xp_recomp)
            print(f"Quête créée avec ID {q_id}.")
        elif choix == "5":
            pnj_id = int(input("ID du PNJ: "))
            quest_id = int(input("ID de la quête: "))
            if assign_quest_to_pnj(db, pnj_id, quest_id):
                print("Quête assignée.")
        elif choix == "6":
            pnj_id = int(input("ID du PNJ: "))
            quests = get_quests_from_pnj(db, pnj_id)
            for q in quests:
                print(f"{q}")
        elif choix == "7":
            player_id = int(input("ID du joueur: "))
            quest_id = int(input("ID de la quête: "))
            result = complete_quest(db, player_id, quest_id)
            print(result)
        elif choix == "8":
            player_id = int(input("ID du joueur: "))
            pnj_id = int(input("ID du PNJ: "))
            item_id = int(input("ID de l'objet: "))
            result = buy_item_from_pnj(db, player_id, pnj_id, item_id)
            print(result)
        elif choix == "9":
            player_id = int(input("ID du joueur: "))
            pnj_id = int(input("ID du PNJ: "))
            item_id = int(input("ID de l'objet: "))
            result = sell_item_to_pnj(db, player_id, pnj_id, item_id)
            print(result)
        elif choix == "0":
            print("Au revoir !")
            break
        else:
            print("Choix invalide.")

if __name__ == "__main__":
    main()
