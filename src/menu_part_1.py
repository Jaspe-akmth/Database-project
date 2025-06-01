import curses
import textwrap
import re


from menu_part_2 import manage_generic

from menu_part_3 import manage_players, manage_characters
from menu_part_4 import manage_inventory, manage_monsters

from menu_part_5 import list_all_players, list_all_characters, list_top_players, manage_quests, show_personal_quests, validate_quest_by_input, list_pnjs, show_pnj_details, show_gold_per_hp_ranking



from account import *
from character import *
from pnj import *
from quests import *
from database import *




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
        "Advanced Queries",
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
        "Manage Players":["Details Player","Update Player","Delete Player", "List All Players", "List Top 10 Players", "Show player with most chars of the same class", "Back"],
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
        "List All Objects",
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



    def show_gold_per_hp_ranking(self,db):
        resultats = db.monstres_avec_meilleures_recompenses_par_vie()

        self.stdscr.clear()
        self.stdscr.addstr(1,2,"🏆 Classement des monstres (or cumulé / PV) :")
        y = 3
        for r in resultats:
            nom,total_or,vie,ratio = r
            line = f"{nom} | Récompense: {total_or} or | PV: {vie} | Ratio: {ratio} or/PV"
            try:
                self.stdscr.addstr(y,2,line[:curses.COLS - 4])
                y += 1
            except curses.error:
                break
        self.stdscr.addstr(y + 1,2,"Appuyez sur une touche pour revenir...")
        self.stdscr.refresh()
        self.stdscr.getch()

    def show_top_object_type_level5(self,db):
        result = db.object_type_most_frequent_level5()
        self.stdscr.clear()
        if result:
            self.stdscr.addstr(2,2,f"🎖️ Type d'objet le plus offert en quêtes niveau 5 : {result[0]} (x{result[1]})")
        else:
            self.stdscr.addstr(2,2,"Aucun résultat trouvé.")
        self.stdscr.addstr(4,2,"Appuyez sur une touche pour revenir...")
        self.stdscr.refresh()
        self.stdscr.getch()

    def advanced_queries(self,db):
        while True:
            choice = self.navigate([
                "Top Quest by Difficulty",
                "Top Quest by Gold",
                "Top PNJ by inventory value",
                "Monsters ranking (or/PV)",
                "Top object type in level 5 quests",
                "Back"
            ])

            if choice == 0:
                result = db.quest_highest_difficulty()
                if result:
                    self.popup_message(f"Highest Difficulty Quest: {result[0]} | Difficulty: {result[1]} | Gold: {result[2]}")
                else:
                    self.popup_message("No data found.")
            elif choice == 1:
                result = db.quest_highest_gold()
                if result:
                    self.popup_message(f"Highest Gold Quest: {result[0]} | Gold: {result[2]} | Difficulty: {result[1]}")
                else:
                    self.popup_message("No data found.")
            elif choice == 2:
                result = db.pnj_highest_inventory_value()
                if result:
                    self.popup_message(f"Top PNJ: {result[0]} with total value: {result[1]} gold")
                else:
                    self.popup_message("No data found.")
            elif choice == 3:
                self.show_gold_per_hp_ranking(db)
            elif choice == 4:
                self.show_top_object_type_level5(db)
            elif choice == 5:
                break


MenuManager.manage_players = manage_players
MenuManager.manage_characters = manage_characters
MenuManager.manage_inventory = manage_inventory
MenuManager.manage_monsters = manage_monsters
MenuManager.list_all_players = list_all_players
MenuManager.list_top_players = list_top_players
MenuManager.list_all_characters = list_all_characters
MenuManager.manage_quests = manage_quests
MenuManager.show_personal_quests = show_personal_quests
MenuManager.validate_quest_by_input = validate_quest_by_input
MenuManager.list_pnjs = list_pnjs
MenuManager.show_pnj_details = show_pnj_details
MenuManager.manage_generic = manage_generic

