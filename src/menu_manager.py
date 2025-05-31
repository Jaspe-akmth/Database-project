import curses
from account import *
from character import *
import textwrap
import re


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
        "View Your Characters Info",
        "Update Character",
        "List All Characters",
        "Back"
    ]


    SUB_MENUS = {
        "Manage Players":["Details Player","Update Player","Delete Player", "List All Players","Back"],
        "Manage Characters":["Add Character","List Characters","Update Character","Delete Character","Back"],
        "Manage Objects": ["List Objects", "Most commonly offered object as a quest reward (level 5)", "Back"],
        "Manage Quests":["List Quests", "See Personal Quests", "Valider une quête (ID/Nom)", "Back"],
        "Manage Monsters":["Add Monster","List Monsters","Update Monster","Delete Monster","Back"],
        "Manage NPCs":["List NPCs","Details about an NPC","Back"]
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

                try:
                # 👇 Create Player
                    player_id = add_player(db,username,password,level,xp,money)
                except ValueError as e:
                    self.popup_message(str(e))  # ou print(e)
                    return False

                if player_id:
                    self.popup_message(f"Player '{username}' created with ID {player_id}!")
                    # ✅ Redirect back to Login Screen instead of quitting
                    return False

            elif choice == 2:  # Quit
                exit()

    def display_list(self,title,lines):
        self.stdscr.clear()
        self.stdscr.addstr(2,2,f"--- {title} ---")
        y = 4
        for line in lines:
            try:
                self.stdscr.addstr(y,2,line[:curses.COLS - 4])
                y += 1
            except curses.error:
                break
        self.stdscr.refresh()
        self.stdscr.getch()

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
                        line = str(item)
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
            elif entity_name == "Quest" and action == "Manage Quests":
                self.manage_quests(db)


            elif action == "List Players" or action == "List Characters"  or action == "List Monsters" :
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


            elif action == "List NPCs":
                self.list_pnjs(db)
            elif action == "Details about an NPC":
                self.show_pnj_details(db)




            elif action == "See Personal Quests":
                self.show_personal_quests(db)

            elif action == "Valider une quête (ID/Nom)":
                self.validate_quest_by_input(db)





            elif action == "List Quests":
                quests = list_func(db)
                if not quests:
                    self.popup_message("Aucune quête trouvée.")
                    return

                nav_line = "[←] Précédent  [→] Suivant  [Q] Quitter"
                footer_y = curses.LINES - 2
                footer_x = max(2,(curses.COLS - len(nav_line)) // 2)
                max_width = curses.COLS - 6

                page_start_indices = [0]  # list of start indices per page
                current_page = 0

                while True:
                    self.stdscr.clear()
                    self.stdscr.addstr(1,2,f"--- List of Quests (Page {current_page + 1}/{len(page_start_indices)}) ---")

                    start = page_start_indices[current_page]
                    y = 3
                    idx = start

                    # Render quests until no space left or no more quests
                    while idx < len(quests) and y < footer_y - 1:
                        quest_id,nom,desc,or_,xp,diff,objets = quests[idx]

                        # Cleanup
                        nom = re.sub(r"\[\d+\]$","",nom).strip()
                        desc = " ".join(desc.split())
                        objets_str = objets if objets else "Aucun"

                        # Check if enough space for full quest block (~5 lines)
                        # We'll count lines needed:
                        desc_lines = min(2,len(textwrap.wrap(desc,width=max_width)))
                        total_lines = 1 + desc_lines + 1 + 1  # title + desc + reward + empty line

                        if y + total_lines > footer_y - 1:
                            # Not enough space for this quest
                            break

                        # Print title
                        self.stdscr.addstr(y,2,f"[{quest_id}] {nom} (Level: {diff})"[:max_width])
                        y += 1

                        # Print description (max 2 lines)
                        wrapped_desc = textwrap.wrap(desc,width=max_width)
                        for i in range(desc_lines):
                            prefix = "→ " if i == 0 else "  "
                            self.stdscr.addstr(y,4,f"{prefix}{wrapped_desc[i]}"[:max_width])
                            y += 1

                        # Print reward
                        reward_line = f"Récompense: {or_} or | {xp} XP | Objets: {objets_str}"
                        self.stdscr.addstr(y,4,reward_line[:max_width])
                        y += 2  # blank line after quest

                        idx += 1

                    # After loop, idx is the index after last rendered quest
                    # Update page_start_indices to reflect this new page if going forward
                    if current_page == len(page_start_indices) - 1 and idx < len(quests):
                        page_start_indices.append(idx)

                    # Draw footer nav line
                    self.stdscr.move(footer_y,0)
                    self.stdscr.clrtoeol()
                    self.stdscr.addstr(footer_y,footer_x,nav_line)

                    self.stdscr.refresh()

                    key = self.stdscr.getch()
                    if key in [ord("q"),ord("Q")]:
                        break
                    elif key == curses.KEY_RIGHT:
                        if current_page < len(page_start_indices) - 1:
                            current_page += 1
                    elif key == curses.KEY_LEFT:
                        if current_page > 0:
                            current_page -= 1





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
                curses.echo()

                self.stdscr.addstr(2,2,"Quest Name: ")
                name = self.stdscr.getstr(2,20,60).decode()

                self.stdscr.addstr(3,2,"Description: ")
                desc = self.stdscr.getstr(3,20,100).decode()

                niveau = self.validate_integer_input("Level: ",4,2)
                recomp_or = self.validate_integer_input("Gold Reward: ",5,2)
                recomp_xp = self.validate_integer_input("XP Reward: ",6,2)

                self.stdscr.addstr(7,2,"Reward Object IDs (comma-separated, or leave blank): ")
                ids_str = self.stdscr.getstr(7,52,100).decode().strip()
                try:
                    objets_ids = [int(id.strip()) for id in ids_str.split(',') if id.strip().isdigit()]
                except ValueError:
                    objets_ids = []

                curses.noecho()

                # Ajout dans la base
                new_id = db.add_quest(name,desc,niveau,recomp_or,recomp_xp,objets_ids)

                if new_id:
                    self.popup_message(f"Quest '{name}' created successfully with ID {new_id}.")
                else:
                    self.popup_message("Failed to create the quest.")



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
        Display and manage players.
        """
        while True:
            choice = self.navigate([
                "Details Player",  # 0
                "Update Player",  # 1
                "Delete Player",  # 2
                "List All Players",  # 3
                "Back"  # 4
            ])

            if choice == 0:  # List Your Players (current logged user)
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
                if not info:
                    self.popup_message("Player not found.")
                    continue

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
                update_player(db,player_id,new_level,new_xp,new_money)
                self.popup_message(f"Player '{info[1]}' updated successfully!")

            elif choice == 2:  # Delete Player
                info = get_player_details(db,self.current_user[1])
                if not info:
                    self.popup_message("Player not found.")
                    continue

                player_id = info[0]
                confirm = self.confirm_delete("Player",player_id)
                if confirm:
                    delete_player(db,player_id)
                    self.popup_message(f"Player ID {player_id} deleted.")
                    return  # sortir du menu car compte supprimé
                else:
                    self.popup_message("Deletion cancelled.")

            elif choice == 3:  # List All Players (admin-style)
                self.list_all_players(db)

            elif choice == 4:  # Back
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

            elif choice == 3:  #List All Characters
                self.list_all_characters(db)

            elif choice == 4:  # Back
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

    def manage_monsters(self,db):
        """Affiche les monstres avec pagination et permet de consulter leurs caractéristiques + butins."""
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

            try:
                self.stdscr.addstr(1,2,f"--- Monstres (Page {page + 1}/{total_pages}) ---")
            except curses.error:
                pass

            y = 3
            menu_options = []
            for m in current_page_monstres:
                line = f"{m[0]} - {m[1]}"
                menu_options.append(line)
                try:
                    self.stdscr.addstr(y,2,line[:curses.COLS - 4])
                except curses.error:
                    pass
                y += 1

            if total_pages > 1:
                try:
                    self.stdscr.addstr(y + 1,2,
                                       "[←] Page précédente   [→] Page suivante   [Entrée] Voir détails   [Q] Quitter")
                except curses.error:
                    pass

            self.stdscr.refresh()
            key = self.stdscr.getch()

            if key in [ord('q'),ord('Q')]:
                break
            elif key == curses.KEY_RIGHT and page < total_pages - 1:
                page += 1
            elif key == curses.KEY_LEFT and page > 0:
                page -= 1
            elif key == curses.KEY_ENTER or key in [10,13]:
                try:
                    self.stdscr.addstr(y + 3,2,"Entrez l'ID du monstre à consulter : ")
                    self.stdscr.refresh()
                    curses.echo()
                    monstre_id = int(self.stdscr.getstr(y + 3,40,5).decode())
                    curses.noecho()

                    monstre = next((m for m in monstres if m[0] == monstre_id),None)
                    if monstre:
                        self.stdscr.clear()
                        try:
                            self.stdscr.addstr(2,2,f"Nom     : {monstre[1]}")
                            self.stdscr.addstr(3,2,f"Attaque : {monstre[2]}")
                            self.stdscr.addstr(4,2,f"Défense : {monstre[3]}")
                            self.stdscr.addstr(5,2,f"Vie     : {monstre[4]}")
                        except curses.error:
                            pass

                        # Affichage des butins
                        butins = db.get_butins(monstre[0])
                        y = 7
                        if butins:
                            try:
                                self.stdscr.addstr(y,2,"🎁 Butins possibles :")
                            except curses.error:
                                pass
                            y += 1
                            for b in butins:
                                try:
                                    self.stdscr.addstr(y,4,f"- {b[0]} x{b[1]} ({round(b[2] * 100)}%)")
                                except curses.error:
                                    pass
                                y += 1
                        else:
                            try:
                                self.stdscr.addstr(y,2,"Ce monstre n'a aucun butin.")
                            except curses.error:
                                pass

                        self.stdscr.refresh()
                        self.stdscr.getch()
                    else:
                        self.popup_message("ID invalide.")
                except:
                    curses.noecho()
                    self.popup_message("Entrée invalide.")

    def manage_quests(self,db):
        player_id = self.current_user[0]
        quests = db.list_quests()

        if not quests:
            self.popup_message("Aucune quête disponible ou toutes déjà validées.")
            return

        options = [f"{q[0]} - {q[1]} : {q[2]} ({q[3]} or)" for q in quests]
        choice = self.navigate(options + ["Retour"])

        if choice is not None and choice < len(quests):
            quest_id = quests[choice][0]
            success = db.validate_quest(player_id,quest_id)
            if success:
                self.popup_message("Quête validée ! Récompense attribuée.")
            else:
                self.popup_message("Erreur lors de la validation.")

    def list_all_characters(self,db):
        characters = db.get_all_characters_from_database()

        # Largeurs de colonnes (ajuste si besoin)
        widths = {
            "Nom":20,
            "Classe":15,
            "Vie":6,
            "Mana":6,
            "Force":7,
            "Int":5,
            "Agi":5,
            "Utilisateur":20
        }

        # En-tête formatée
        header = f"{'Nom':<{widths['Nom']}} {'Classe':<{widths['Classe']}} {'Vie':<{widths['Vie']}} {'Mana':<{widths['Mana']}} {'Force':<{widths['Force']}} {'Int':<{widths['Int']}} {'Agi':<{widths['Agi']}} {'Utilisateur':<{widths['Utilisateur']}}"

        # Formater les lignes
        lines = []
        for c in characters:
            line = f"{c[0]:<{widths['Nom']}} {c[1]:<{widths['Classe']}} {c[2]:<{widths['Vie']}} {c[3]:<{widths['Mana']}} {c[4]:<{widths['Force']}} {c[5]:<{widths['Int']}} {c[6]:<{widths['Agi']}} {c[7]:<{widths['Utilisateur']}}"
            lines.append(line)

        # On réserve 5 lignes pour titre + header + instructions
        page_size = curses.LINES - 5
        page = 0
        total_pages = max(1,(len(lines) + page_size - 1) // page_size)

        while True:
            self.stdscr.clear()
            self.stdscr.addstr(1,2,f"--- All Characters (Page {page + 1}/{total_pages}) ---")
            self.stdscr.addstr(2,2,header[:curses.COLS - 4])
            self.stdscr.addstr(3,2,"-" * min(len(header),curses.COLS - 4))

            y = 4
            for i in range(page * page_size,min((page + 1) * page_size,len(lines))):
                if y < curses.LINES - 1:
                    self.stdscr.addstr(y,2,lines[i][:curses.COLS - 4])
                    y += 1
                else:
                    break

            # Ligne d'instruction collée en bas
            self.stdscr.addstr(curses.LINES - 1,2,"↑↓ pour naviguer, Entrée pour revenir"[:curses.COLS - 4])
            self.stdscr.refresh()

            key = self.stdscr.getch()
            if key == curses.KEY_DOWN and page < total_pages - 1:
                page += 1
            elif key == curses.KEY_UP and page > 0:
                page -= 1
            elif key in [curses.KEY_ENTER,10,13]:
                break

    def list_all_players(self,db):
        players = db.get_all_players_from_database()

        widths = {
            "ID":4,
            "Username":20,
            "Level":6,
            "XP":10,
            "Money":8,
            "Slots":6
        }

        header = f"{'ID':<{widths['ID']}} {'Username':<{widths['Username']}} {'Level':<{widths['Level']}} {'XP':<{widths['XP']}} {'Money':<{widths['Money']}} {'Slots':<{widths['Slots']}}"

        lines = [
            f"{p[0]:<{widths['ID']}} {p[1]:<{widths['Username']}} {p[2]:<{widths['Level']}} {p[3]:<{widths['XP']}} {p[4]:<{widths['Money']}} {p[5]:<{widths['Slots']}}"
            for p in players
        ]

        page_size = curses.LINES - 5
        page = 0
        total_pages = max(1,(len(lines) + page_size - 1) // page_size)

        while True:
            self.stdscr.clear()
            self.stdscr.addstr(1,2,f"--- All Players (Page {page + 1}/{total_pages}) ---")
            self.stdscr.addstr(2,2,header[:curses.COLS - 4])
            self.stdscr.addstr(3,2,"-" * min(len(header),curses.COLS - 4))

            y = 4
            for i in range(page * page_size,min((page + 1) * page_size,len(lines))):
                if y < curses.LINES - 1:
                    self.stdscr.addstr(y,2,lines[i][:curses.COLS - 4])
                    y += 1

            self.stdscr.addstr(curses.LINES - 1,2,"↑↓ pour naviguer, Entrée pour revenir"[:curses.COLS - 4])
            self.stdscr.refresh()

            key = self.stdscr.getch()
            if key == curses.KEY_DOWN and page < total_pages - 1:
                page += 1
            elif key == curses.KEY_UP and page > 0:
                page -= 1
            elif key in [curses.KEY_ENTER,10,13]:
                break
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



    def show_personal_quests(self,db):
        """
        Affiche les quêtes validées par le joueur connecté.
        """
        player_id = self.current_user[0]

        with db._connection.cursor() as cur:
            cur.execute("""
                SELECT q.id_quete, q.nom, q.description, q.recompense_or, q.recompense_xp, q.niveau_difficulte,
                       STRING_AGG(o.nom, ', ') AS objets
                FROM Quete q
                JOIN Quete_Validation v ON q.id_quete = v.id_quete
                LEFT JOIN Quete_Objet qo ON q.id_quete = qo.id_quete
                LEFT JOIN Objet o ON qo.id_objet = o.id_objet
                WHERE v.id_joueur = %s AND v.valide = TRUE
                GROUP BY q.id_quete
                ORDER BY q.id_quete
            """,(player_id,))
            rows = cur.fetchall()

        if not rows:
            self.popup_message("Aucune quête validée.")
            return

        max_width = curses.COLS - 6
        lines = []

        for q in rows:
            quest_id,nom,desc,gold,xp,niveau,objets = q

            nom = re.sub(r"\[\d+\]$","",nom).strip()
            desc = " ".join(desc.split())
            objets_str = objets if objets else "Aucun"

            lines.append(f"[{quest_id}] {nom} (Niv. {niveau})")

            wrapped_desc = textwrap.wrap(desc,width=max_width)
            for i,line in enumerate(wrapped_desc):
                prefix = "→ " if i == 0 else "  "
                lines.append(f"{prefix}{line}")

            lines.append(f"Récompenses : {gold} or, {xp} XP, Objets: {objets_str}")
            lines.append("")

        self.display_list("Vos quêtes validées",lines)

    def validate_quest_by_input(self,db):
        self.stdscr.clear()
        prompt = "Entrez l'ID ou le nom de la quête à valider : "
        self.stdscr.addstr(2,2,prompt)
        self.stdscr.clrtoeol()
        curses.echo()
        user_input = self.stdscr.getstr(2,2 + len(prompt),60).decode().strip()
        curses.noecho()

        quest_id = None
        with db._connection.cursor() as cur:
            if user_input.isdigit():
                # Recherche par ID
                cur.execute("SELECT id_quete FROM Quete WHERE id_quete = %s",(int(user_input),))
            else:
                # Recherche par nom (insensible à la casse)
                cur.execute("SELECT id_quete FROM Quete WHERE LOWER(nom) = LOWER(%s)",(user_input,))
            row = cur.fetchone()

            if row:
                quest_id = row[0]

        if quest_id:
            success = db.validate_quest(self.current_user[0],quest_id)
            if success:
                self.popup_message("✅  Quête validée avec succès !")
            else:
                self.popup_message("❌ Erreur lors de la validation.")
        else:
            self.popup_message("❌ Quête introuvable.")

    def list_pnjs(self,db):
        pnjs = []
        with db._connection.cursor() as cur:
            cur.execute("SELECT id_pnj, nom FROM PNJ")
            pnjs = cur.fetchall()

        if not pnjs:
            self.popup_message("Aucun PNJ trouvé.")
            return

        lines = [f"{p[0]} - {p[1]}" for p in pnjs]

        page_size = curses.LINES - 5
        page = 0
        total_pages = max(1,(len(lines) + page_size - 1) // page_size)

        while True:
            self.stdscr.clear()
            self.stdscr.addstr(1,2,f"--- List of NPCs (Page {page + 1}/{total_pages}) ---")
            self.stdscr.addstr(2,2,"-" * 50)

            y = 4
            for i in range(page * page_size,min((page + 1) * page_size,len(lines))):
                if y < curses.LINES - 1:
                    self.stdscr.addstr(y,2,lines[i][:curses.COLS - 4])
                    y += 1
                else:
                    break

            self.stdscr.addstr(curses.LINES - 1,2,"↑↓ pour naviguer, Entrée pour revenir"[:curses.COLS - 4])
            self.stdscr.refresh()

            key = self.stdscr.getch()
            if key == curses.KEY_DOWN and page < total_pages - 1:
                page += 1
            elif key == curses.KEY_UP and page > 0:
                page -= 1
            elif key in [curses.KEY_ENTER,10,13]:
                break

    def show_pnj_details(self,db):
        self.stdscr.clear()
        prompt = "Entrez l'ID ou le nom du PNJ : "
        self.stdscr.addstr(2,2,prompt[:curses.COLS - 4])
        self.stdscr.clrtoeol()
        curses.echo()
        user_input = self.stdscr.getstr(2,2 + len(prompt),60).decode().strip()
        curses.noecho()

        with db._connection.cursor() as cur:
            if user_input.isdigit():
                cur.execute("SELECT id_pnj, nom, dialogue FROM PNJ WHERE id_pnj = %s",(int(user_input),))
            else:
                cur.execute("SELECT id_pnj, nom, dialogue FROM PNJ WHERE LOWER(nom) = LOWER(%s)",(user_input,))
            pnj = cur.fetchone()

            if not pnj:
                self.popup_message("PNJ introuvable.")
                return

            pnj_id,nom,dialogue = pnj

            # Quêtes
            cur.execute("""
                SELECT q.nom FROM PNJ_Quete pq
                JOIN Quete q ON pq.id_quete = q.id_quete
                WHERE pq.id_pnj = %s
            """,(pnj_id,))
            quetes = [q[0] for q in cur.fetchall()]

            cur.execute("""
                SELECT o.nom, pi.quantite FROM PNJ_Inventaire pi
                JOIN Objet o ON pi.id_objet = o.id_objet
                WHERE pi.id_pnj = %s
            """,(pnj_id,))
            inventaire = cur.fetchall()

        # Affichage
        self.stdscr.clear()
        max_width = curses.COLS - 4
        max_height = curses.LINES - 2
        y = 2

        if y < max_height:
            self.stdscr.addstr(y,2,f"Nom      : {nom}"[:max_width])
            y += 1
        if y < max_height:
            self.stdscr.addstr(y,2,f"Dialogue : {dialogue}"[:max_width])
            y += 2

        if y < max_height:
            self.stdscr.addstr(y,2,"🎯 Quêtes associées :"[:max_width])
            y += 1
        if quetes:
            for q in quetes:
                if y < max_height:
                    self.stdscr.addstr(y,4,f"- {q}"[:max_width])
                    y += 1
        else:
            if y < max_height:
                self.stdscr.addstr(y,4,"Aucune quête."[:max_width])
                y += 1

        if y < max_height:
            y += 1
            self.stdscr.addstr(y,2,"🎒 Inventaire :"[:max_width])
            y += 1
        if inventaire:
            for item,qty in inventaire:
                if y < max_height:
                    if qty > 1:
                        self.stdscr.addstr(y,4,f"- {item} x{qty}"[:max_width])
                    else:
                        self.stdscr.addstr(y,4,f"- {item}"[:max_width])
                    y += 1
        else:
            if y < max_height:
                self.stdscr.addstr(y,4,"Aucun objet."[:max_width])
                y += 1

        if y + 2 < max_height:
            self.stdscr.addstr(y + 2,2,"Appuyez sur une touche pour revenir..."[:max_width])

        self.stdscr.refresh()
        self.stdscr.getch()




