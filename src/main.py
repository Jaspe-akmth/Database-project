import database

def main():
    with database.Database() as db:
        db.initialize_db()
        done = False
        while not done:
            print("1. Ajouter joueur")
            print("2. Liste de joueurs")
            print("3. Détail de joueur")
            print("4. Ajouter argent")
            print("q. Quitter")
            command = input("> ")
            match command:
                case "1":
                    name = input("Nom? > ")
                    db.add_player(name)
                case "2":
                    print("--- Liste de joueurs ---")
                    for player in db.list_player_names():
                        print(f'({player[0]}) {player[1]}')
                    print("--- Fin de liste ---")
                case "3":
                    id = input("ID? > ")
                    try: 
                        id = int(id)
                        details = db.get_player_details(id)
                        if details == None:
                            print("Ce joueur n'existe pas")
                        else:
                            print("{}: Niveau {}, {} XP. {} Gil".format(details[0], details[1], details[2], details[3]))
                    except ValueError:
                        print("ID Invalide.")
                case "4":
                    id = input("ID? > ")
                    try:
                        id = int(id)
                        amt = input("Combien? > ")
                        try:
                            amt = int(amt)
                            if db.update_player_money(id, amt):
                                print("Argent ajouté")
                            else:
                                print("Ce joueur n'existe pas.")
                        except ValueError:
                            print("Quantité invalide.")
                    except ValueError:
                        print("ID Invalide.")
                case "q":
                    print("bye")
                    done = True
                case _:
                    print(f"'{command}' n'est pas une commande valide")

if __name__ == "__main__":
    main()