import curses
from account import *
from character import *
from object import *
from quests import *
from monster import *
from pnj import *

class MenuManager:
    LOGIN_MENU = [
        "Login",
        "Create Account",
        "Quit"
    ]
    MAIN_MENU = [
        "Manage Players",
        "Manage Characters",
        "Manage Objects",
        "Manage Quests",
        "Manage Monsters",
        "Manage NPCs",
        "Manage Inventory",
        "Classement monstres",
        "Quit"
    ]

    CHARACTER_MENU = [
        "Add Character",
        "View Character Info",
        "Update Character",
        "Back"
    ]


    SUB_MENUS = {
        "Manage Players":["List Players","Update Player","Delete Player","Back"],
        "Manage Characters":["Add Character","List Characters","Update Character","Delete Character","Back"],
        "Manage Objects": ["List Objects", "Most commonly offered object as a quest reward (level 5)", "Back"],
        "Manage Quests":["Add Quest","List Quests","Update Quest","Delete Quest","Back"],
        "Manage Monsters":["Add Monster","List Monsters","Update Monster","Delete Monster","Back"],
        "Manage NPCs":["Add NPC","List NPCs","Update NPC","Delete NPC","Back"]
    }

    INVENTORY_MENU = [
        "View Inventory",
        "Add Item to Inventory",
        "Equip Item",
        "Remove Item",
        "Back"
    ]

    def __init__(self, stdscr):
        self.stdscr = stdscr
        curses.curs_set(0)
        curses.start_color()
        curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_CYAN)
        self.current_user = None

    def print_menu(self, menu, selected_row_idx):
        self.stdscr.clear()
        self.stdscr.border(0)
        h, w = self.stdscr.getmaxyx()
        for idx, row in enumerate(menu):
            x = w // 2 - len(row) // 2
            y = h // 2 - len(menu) // 2 + idx
            truncated_row = row[:curses.COLS - 4]
            try:
                if idx == selected_row_idx:
                    self.stdscr.attron(curses.color_pair(1))
                    self.stdscr.addstr(y, x, truncated_row)
                    self.stdscr.attroff(curses.color_pair(1))
                else:
                    self.stdscr.addstr(y, x, truncated_row)
            except curses.error:
                pass
        self.stdscr.refresh()

    def navigate(self, menu):
        current_row = 0
        while True:
            self.print_menu(menu, current_row)
            key = self.stdscr.getch()

            if key == curses.KEY_UP and current_row > 0:
                current_row -= 1
            elif key == curses.KEY_DOWN and current_row < len(menu) - 1:
                current_row += 1
            elif key == curses.KEY_ENTER or key in [10, 13]:
                return current_row

    def popup_message(self,message):
        """
        Display a popup message.
        """
        self.stdscr.clear()
        self.stdscr.addstr(2,2,message)
        self.stdscr.addstr(4,2,"Press any key to continue...")
        self.stdscr.refresh()
        self.stdscr.getch()

    def confirm_delete(self, item_type, item_id):
        self.stdscr.clear()
        self.stdscr.addstr(2, 2, f"Are you sure you want to delete {item_type} with ID {item_id}? (y/n)")
        self.stdscr.refresh()
        key = self.stdscr.getch()
        return key == ord('y')

    def validate_integer_input(self, prompt, y, x):
        """
        Validate if the input is an integer, otherwise display a message and retry.
        """
        while True:
            try:
                # 👇 Clear the line before reading
                self.stdscr.move(y, x + len(prompt))
                self.stdscr.clrtoeol()

                # 👇 Ask for the input
                curses.echo()
                self.stdscr.addstr(y, x, prompt)
                value = self.stdscr.getstr(y, x + len(prompt), 10).decode('utf-8').strip()
                curses.noecho()

                # 👇 Check if the value is a digit
                if value.isdigit():
                    return int(value)
                else:
                    self.popup_message("❌ Invalid input! Please enter a valid number.")
                    self.stdscr.clear()
            except UnicodeDecodeError:
                self.popup_message("❌ Invalid characters detected! Try again.")
                self.stdscr.clear()

    def username_exists(self,db,username):
        """
        Check if the username already exists in the database.
        """
        with db._connection.cursor() as cur:
            cur.execute("SELECT id FROM Joueur WHERE username = %s",(username,))
            return cur.fetchone() is not None

    def login_window(self,db):
        """
        Main Login Window before accessing the application.
        """
        while True:
            choice = self.navigate(self.LOGIN_MENU)

            if choice == 0:  # Login
                self.stdscr.clear()
                self.stdscr.addstr(2,2,"Username: ")

                curses.echo()
                username = self.stdscr.getstr(2,20,20).decode()
                curses.noecho()

                self.stdscr.addstr(3,2,"Password: ")

                curses.echo()
                password = self.stdscr.getstr(3,20,20).decode()
                curses.noecho()

                user = login_player(db,username,password)
                if user:
                    self.current_user = user
                    self.popup_message(f"Welcome back, {user[1]}!")
                    return True
                else:
                    self.popup_message("Invalid username or password.")

            elif choice == 1:  # Create Account
                self.stdscr.clear()

                while True:
                    curses.echo()
                    self.stdscr.addstr(2,2,"Username: ")
                    username = self.stdscr.getstr(2,20,20).decode()
                    curses.noecho()

                    # 🔎 **Instant Check**
                    if self.username_exists(db,username):
                        self.popup_message("Username already exists. Choose another one.")
                        self.stdscr.clear()
                    else:
                        break

                curses.echo()
                self.stdscr.addstr(3,2,"Password: ")
                password = self.stdscr.getstr(3,20,20).decode()
                curses.noecho()

                # 👇 Validate integer inputs
                level = self.validate_integer_input("Level: ",4,2)
                xp = self.validate_integer_input("XP: ",5,2)
                money = self.validate_integer_input("Money: ",6,2)

                # 👇 Create Player
                player_id = add_player(db,username,password,level,xp,money)

                if player_id:
                    self.popup_message(f"Player '{username}' created with ID {player_id}!")
                    # ✅ Redirect back to Login Screen instead of quitting
                    return False

            elif choice == 2:  # Quit
                exit()

    def manage_generic(self, db, entity_name, add_func, list_func, update_func, delete_func):
        """
        Generic method to manage any entity with CRUD operations.
        """
        submenu = self.SUB_MENUS[f"Manage {entity_name}s"]

        while True:
            choice = self.navigate(submenu)
            action = submenu[choice]

            if entity_name == "Object" and action == "List Objects":
                filter_types = ["All", "arme", "armure", "potion", "artefact"]
                selected = self.navigate(filter_types)
                selected_type = filter_types[selected]

                if selected_type == "All":
                    items = list_func(db)
                else:
                    items = [item for item in list_func(db) if item[2].lower() == selected_type]

                page_size = 15
                page = 0

                while True:
                    total_pages = (len(items) - 1) // page_size + 1
                    start = page * page_size
                    end = start + page_size
                    current_page = items[start:end]

                    self.stdscr.clear()
                    self.stdscr.addstr(1, 2, f"--- {selected_type.capitalize()}s (page {page + 1}/{total_pages}) ---")
                    y = 3
                    for item in current_page:
                        line = f"{item[0]} - {item[1]} - Prix: {item[3]} PO"
                        try:
                            self.stdscr.addstr(y, 2, line[:curses.COLS - 4])
                            y += 1
                        except curses.error:
                            break

                    self.stdscr.addstr(y + 1, 2, "[←] Précédent  [→] Suivant  [Q] Quitter")
                    self.stdscr.refresh()
                    key = self.stdscr.getch()

                    if key in [ord("q"), ord("Q")]:
                        break
                    elif key == curses.KEY_RIGHT and page < total_pages - 1:
                        page += 1
                    elif key == curses.KEY_LEFT and page > 0:
                        page -= 1

            elif action == "List Players" or action == "List Characters" or action == "List Quests" or action == "List Monsters" or action == "List NPCs":
                self.stdscr.clear()
                items = list_func(db)
                self.stdscr.addstr(2, 2, f"--- List of {entity_name}s ---")
                y = 4
                for item in items:
                    line = f"{item[0]} - {item[1]}"
                    max_width = curses.COLS - 4
                    try:
                        self.stdscr.addstr(y, 2, line[:max_width])
                        y += 1
                    except curses.error:
                        break
                self.stdscr.refresh()
                self.stdscr.getch()

            elif action == "Add Character" or action == "Add Monster" or action == "Add NPC":
                self.stdscr.clear()
                self.stdscr.addstr(2, 2, f"{entity_name} Name: ")
                curses.echo()
                name = self.stdscr.getstr(2, 25, 20).decode()
                add_func(db, name)
                self.stdscr.addstr(4, 2, f"{entity_name} '{name}' added successfully!")
                self.stdscr.refresh()
                self.stdscr.getch()
            
            elif action == "Add Quest":
                self.stdscr.clear()
                self.stdscr.addstr(2, 2, f"{entity_name} Name: ")
                curses.echo()
                name = self.stdscr.getstr(2, 15, 20).decode()
                self.stdscr.addstr(3, 2, "Description: ")
                desc = self.stdscr.getstr(3, 15, 120).decode()
                self.stdscr.addstr(4, 2, "Level: ")
                level = int(self.stdscr.getstr(4, 15, 20).decode())
                add_func(db, name, desc, level)
                self.stdscr.addstr(6, 2, f"{entity_name} '{name}' added successfully!")
                self.stdscr.refresh()
                self.stdscr.getch()

            elif "Update" in action:
                self.stdscr.clear()
                self.stdscr.addstr(2, 2, f"{entity_name} ID to update: ")
                curses.echo()
                item_id = int(self.stdscr.getstr(2, 30, 5).decode())
                self.stdscr.addstr(3, 2, "New Name: ")
                new_name = self.stdscr.getstr(3, 12, 20).decode()
                update_func(db, item_id, new_name)
                self.stdscr.addstr(5, 2, f"{entity_name} '{item_id}' updated to '{new_name}'")
                self.stdscr.refresh()
                self.stdscr.getch()

            elif "Delete" in action:
                self.stdscr.clear()
                self.stdscr.addstr(2, 2, f"{entity_name} ID to delete: ")
                curses.echo()
                item_id = int(self.stdscr.getstr(2, 30, 5).decode())
                if self.confirm_delete(entity_name, item_id):
                    delete_func(db, item_id)
                    self.stdscr.addstr(4, 2, f"{entity_name} '{item_id}' deleted successfully.")
                else:
                    self.stdscr.addstr(4, 2, "Operation canceled.")
                self.stdscr.refresh()
                self.stdscr.getch()

            elif entity_name == "Object" and action == "Most commonly offered object as a quest reward (level 5)":
                result = db.object_type_most_frequent_level5()
                self.stdscr.clear()
                if result:
                    self.stdscr.addstr(2, 2, f"Type d'objet le plus fréquent en récompense de quêtes de niveau 5 :")
                    self.stdscr.addstr(3, 4, f"{result[0].capitalize()} ({result[1]} fois)")
                else:
                    self.stdscr.addstr(2, 2, "Aucun résultat trouvé.")
                self.stdscr.addstr(5, 2, "Appuyez sur une touche pour revenir...")
                self.stdscr.refresh()
                self.stdscr.getch()

            elif action == "Back":
                break


    def manage_players(self,db):
        """
        Display and manage player's info without asking for username.
        """
        while True:
            choice = self.navigate(["View Player Info","Update Player Info","Back"])

            if choice == 0:  # View Player Info
                self.stdscr.clear()
                info = get_player_details(db,self.current_user[1])
                if info:
                    self.stdscr.addstr(4,2,"=== Player Information ===")
                    self.stdscr.addstr(5,2,f"ID       : {info[0]}")
                    self.stdscr.addstr(6,2,f"Username : {info[1]}")
                    self.stdscr.addstr(7,2,f"Level    : {info[2]}")
                    self.stdscr.addstr(8,2,f"XP       : {info[3]}")
                    self.stdscr.addstr(9,2,f"Money    : {info[4]}")
                else:
                    self.stdscr.addstr(4,2,"Player not found.")
                self.stdscr.refresh()
                self.stdscr.getch()

            elif choice == 1:  # Update Player Info
                self.stdscr.clear()
                info = get_player_details(db,self.current_user[1])
                player_id = info[0]

                # Prompts for new values
                curses.echo()
                self.stdscr.addstr(4,2,f"New Level (current: {info[2]}): ")
                new_level = self.stdscr.getstr(4,30,5).decode()
                new_level = int(new_level) if new_level.isdigit() else None

                self.stdscr.addstr(5,2,f"New XP (current: {info[3]}): ")
                new_xp = self.stdscr.getstr(5,30,10).decode()
                new_xp = int(new_xp) if new_xp.isdigit() else None

                self.stdscr.addstr(6,2,f"New Money (current: {info[4]}): ")
                new_money = self.stdscr.getstr(6,30,10).decode()
                new_money = int(new_money) if new_money.isdigit() else None

                curses.noecho()

                # === Update in database ===
                update_player(db,player_id,new_level,new_xp,new_money)
                self.popup_message(f"Player '{info[1]}' updated successfully!")

            elif choice == 2:  # Back
                break

        def manage_characters(self,db):
            """
            Display and manage characters without asking for username.
            """
            while True:
                choice = self.navigate(["View Characters","Back"])

                if choice == 0:  # View Characters
                    self.stdscr.clear()
                    characters = get_characters_for_player(db,self.current_user[1])

                    y = 4
                    for char in characters:
                        self.stdscr.addstr(y,2,f"{char[0]} - {char[1]} ({char[2]}) | HP: {char[3]} Mana: {char[4]}")
                        y += 1
                    self.stdscr.refresh()
                    self.stdscr.getch()

                elif choice == 1:  # Back
                    break

    # menu_manager.py
    def manage_characters(self, db):
        """
        Manage Characters: Add, View Info, Update.
        """
        while True:
            choice = self.navigate(self.CHARACTER_MENU)

            if choice == 0:  # Add Character
                self.stdscr.clear()
                curses.echo()

                self.stdscr.addstr(2, 2, "Character Name: ")
                name = self.stdscr.getstr(2, 20, 20).decode()

                self.stdscr.addstr(3, 2, "Class: ")
                classe = self.stdscr.getstr(3, 20, 20).decode()

                # 👇 Validate numeric input
                vie = self.validate_integer_input("HP (Vie): ", 4, 2)
                mana = self.validate_integer_input("Mana: ", 5, 2)
                force = self.validate_integer_input("Strength: ", 6, 2)
                intelligence = self.validate_integer_input("Intelligence: ", 7, 2)
                agilite = self.validate_integer_input("Agility: ", 8, 2)

                utilisateur = self.current_user[1]  # Automatically link to the logged-in user

                add_character(db, name, classe, vie, mana, force, intelligence, agilite, utilisateur)
                self.popup_message(f"Character '{name}' created successfully!")

            elif choice == 1:  # View Character Info
                self.stdscr.clear()
                characters = get_characters_for_player(db, self.current_user[1])

                if not characters:
                    self.popup_message("No characters found for this user.")
                    continue

                # Display a list of characters to select from
                char_list = [f"{char[0]} - {char[1]} ({char[2]})" for char in characters]
                char_index = self.navigate(char_list)

                # Get full info of the selected character
                selected_character = characters[char_index]

                # Display full stats
                self.stdscr.clear()
                self.stdscr.addstr(2, 2, "=== Character Information ===")
                self.stdscr.addstr(3, 2, f"Name          : {selected_character[1]}")
                self.stdscr.addstr(4, 2, f"Class         : {selected_character[2]}")
                self.stdscr.addstr(5, 2, f"HP (Vie)      : {selected_character[3]}")
                self.stdscr.addstr(6, 2, f"Mana          : {selected_character[4]}")
                self.stdscr.addstr(7, 2, f"Strength      : {selected_character[5]}")
                self.stdscr.addstr(8, 2, f"Intelligence  : {selected_character[6]}")
                self.stdscr.addstr(9, 2, f"Agility       : {selected_character[7]}")
                self.stdscr.refresh()
                self.stdscr.getch()

            elif choice == 2:  # Update Character
                self.stdscr.clear()
                characters = get_characters_for_player(db, self.current_user[1])

                if not characters:
                    self.popup_message("No characters found for this user.")
                    continue

                # List and select character
                char_list = [f"{char[0]} - {char[1]} ({char[2]})" for char in characters]
                char_index = self.navigate(char_list)
                selected_character = characters[char_index]

                # Update attributes
                character_id = selected_character[0]
                new_vie = self.validate_integer_input("New HP (Vie): ", 4, 2)
                new_mana = self.validate_integer_input("New Mana: ", 5, 2)
                new_force = self.validate_integer_input("New Strength: ", 6, 2)
                new_intelligence = self.validate_integer_input("New Intelligence: ", 7, 2)
                new_agilite = self.validate_integer_input("New Agility: ", 8, 2)

                update_character(db, character_id, new_vie, new_mana, new_force, new_intelligence, new_agilite)
                self.popup_message("Character updated successfully!")

            elif choice == 3:  # Back
                break


    def manage_inventory(self, db):
        while True:
            choice = self.navigate(self.INVENTORY_MENU)

            if choice == 0:  # View Inventory
                self.stdscr.clear()
                inventory = db.get_inventory(self.current_user[0])
                y = 2
                if not inventory:
                    self.stdscr.addstr(y, 2, "Inventory is empty.")
                else:
                    self.stdscr.addstr(y, 2, "=== Inventory ===")
                    y += 2
                    for item in inventory:
                        nom, type_, puissance, defense, effet, prix, quantite, equipe = item
                        desc = f"{nom} ({type_}) x{quantite}"
                        if type_ == "arme":
                            desc += f" | Puissance: {puissance}"
                        elif type_ == "armure":
                            desc += f" | Defense: {defense}"
                        elif type_ == "potion":
                            desc += f" | Soin: {effet}"
                        elif type_ == "artefact":
                            desc += f" | Effet: {effet}"
                        if equipe:
                            desc += " [ÉQUIPÉ]"
                        self.stdscr.addstr(y, 2, desc)
                        y += 1
                self.stdscr.refresh()
                self.stdscr.getch()

            elif choice == 1:  # Add Item
                self.stdscr.clear()
                item_id = self.validate_integer_input("Item ID: ", 2, 2)
                qty = self.validate_integer_input("Quantity: ", 3, 2)
                db.add_item_to_inventory(self.current_user[0], item_id, qty)
                self.popup_message("Item(s) added successfully!")

            elif choice == 2:  # Equip Item
                self.stdscr.clear()
                item_id = self.validate_integer_input("Item ID to equip: ", 2, 2)
                db.equip_item(self.current_user[0], item_id)
                self.popup_message("Item equipped successfully!")

            elif choice == 3:  # Remove Item
                self.stdscr.clear()
                item_id = self.validate_integer_input("Item ID to remove: ", 2, 2)
                db.remove_item(self.current_user[0], item_id)
                self.popup_message("Item removed successfully!")

            elif choice == 4:  # Back
                break

    def manage_monsters(self, db):
        """
        Affiche les monstres avec pagination et permet de consulter leurs caractéristiques + butins.
        """
        monstres = db.list_monstres()
        if not monstres:
            self.popup_message("Aucun monstre trouvé.")
            return

        page_size = 15
        page = 0

        while True:
            self.stdscr.clear()
            total_pages = (len(monstres) - 1) // page_size + 1
            start = page * page_size
            end = start + page_size
            current_page_monstres = monstres[start:end]

            self.stdscr.addstr(1, 2, f"--- Monstres (Page {page + 1}/{total_pages}) ---")
            y = 3
            menu_options = []
            for m in current_page_monstres:
                line = f"{m[0]} - {m[1]}"
                menu_options.append(line)
                self.stdscr.addstr(y, 2, line[:curses.COLS - 4])
                y += 1

            if total_pages > 1:
                self.stdscr.addstr(y + 1, 2,
                                   "[←] Page précédente   [→] Page suivante   [Entrée] Voir détails   [Q] Quitter")

            self.stdscr.refresh()
            key = self.stdscr.getch()

            if key == ord('q') or key == ord('Q'):
                break
            elif key == curses.KEY_RIGHT and page < total_pages - 1:
                page += 1
            elif key == curses.KEY_LEFT and page > 0:
                page -= 1
            elif key == curses.KEY_ENTER or key in [10, 13]:
                self.stdscr.addstr(y + 3, 2, "Entrez l'ID du monstre à consulter : ")
                curses.echo()
                try:
                    monstre_id = int(self.stdscr.getstr(y + 3, 40, 5).decode())
                    curses.noecho()
                    monstre = next((m for m in monstres if m[0] == monstre_id), None)
                    if monstre:
                        self.stdscr.clear()
                        self.stdscr.addstr(2, 2, f"Nom     : {monstre[1]}")
                        self.stdscr.addstr(3, 2, f"Attaque : {monstre[2]}")
                        self.stdscr.addstr(4, 2, f"Défense : {monstre[3]}")
                        self.stdscr.addstr(5, 2, f"Vie     : {monstre[4]}")

                        # Affichage des butins
                        butins = db.get_butins(monstre[0])
                        y = 7
                        if butins:
                            self.stdscr.addstr(y, 2, "🎁 Butins possibles :")
                            y += 1
                            for b in butins:
                                self.stdscr.addstr(y, 4, f"- {b[0]} x{b[1]} ({round(b[2] * 100)}%)")
                                y += 1
                        else:
                            self.stdscr.addstr(y, 2, "Ce monstre n'a aucun butin.")
                        self.stdscr.refresh()
                        self.stdscr.getch()
                    else:
                        self.popup_message("ID invalide.")
                except:
                    self.popup_message("Entrée invalide.")

    def show_gold_per_hp_ranking(self, db):
        resultats = db.monstres_avec_meilleures_recompenses_par_vie()

        self.stdscr.clear()
        self.stdscr.addstr(1, 2, "🏆 Classement des monstres (récompense or / PV) :")
        y = 3
        for r in resultats:
            nom, total_or, vie, ratio = r
            line = f"{nom} | Récompense: {total_or} or | PV: {vie} | Ratio: {ratio} or/PV"
            try:
                self.stdscr.addstr(y, 2, line[:curses.COLS - 4])
                y += 1
            except curses.error:
                break
        self.stdscr.addstr(y + 1, 2, "Appuyez sur une touche pour revenir...")
        self.stdscr.refresh()
        self.stdscr.getch()
