# menu_manager.py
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
        "Quit"
    ]

    # menu_manager.py
    SUB_MENUS = {
        "Manage Players":["List Players","Update Player","Delete Player","Back"],
        "Manage Characters":["Add Character","List Characters","Update Character","Delete Character","Back"],
        "Manage Objects":["Add Object","List Objects","Update Object","Delete Object","Back"],
        "Manage Quests":["Add Quest","List Quests","Update Quest","Delete Quest","Back"],
        "Manage Monsters":["Add Monster","List Monsters","Update Monster","Delete Monster","Back"],
        "Manage NPCs":["Add NPC","List NPCs","Update NPC","Delete NPC","Back"]
    }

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
            if idx == selected_row_idx:
                self.stdscr.attron(curses.color_pair(1))
                self.stdscr.addstr(y, x, row)
                self.stdscr.attroff(curses.color_pair(1))
            else:
                self.stdscr.addstr(y, x, row)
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
        while True:
            choice = self.navigate(self.SUB_MENUS[f"Manage {entity_name}s"])

            if choice == 0:  # Add
                self.stdscr.clear()
                self.stdscr.addstr(2, 2, f"{entity_name} Name: ")
                curses.echo()
                name = self.stdscr.getstr(2, 25, 20).decode()
                add_func(db, name)
                self.stdscr.addstr(4, 2, f"{entity_name} '{name}' added successfully!")
                self.stdscr.refresh()
                self.stdscr.getch()

            elif choice == 1:  # List
                self.stdscr.clear()
                items = list_func(db)
                self.stdscr.addstr(2, 2, f"--- List of {entity_name}s ---")
                y = 4
                for item in items:
                    self.stdscr.addstr(y, 2, f"{item[0]} - {item[1]}")
                    y += 1
                self.stdscr.refresh()
                self.stdscr.getch()

            elif choice == 2:  # Update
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

            elif choice == 3:  # Delete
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

            elif choice == 4:
                break

    # menu_manager.py
    def manage_players(self,db):
        """
        Full CRUD for Player management with the new structure.
        """
        while True:
            choice = self.navigate(["Info about Player","Edit Player","Back"])

            if choice == 0:  # Info about Player
                self.stdscr.clear()
                self.stdscr.addstr(2,2,"Enter Player Username: ")
                curses.echo()
                username = self.stdscr.getstr(2,25,20).decode()
                curses.noecho()

                info = get_player_details(db,username)
                if info:
                    self.stdscr.addstr(4,2,"=== Player Information ===")
                    self.stdscr.addstr(5,2,f"ID             : {info[0]}")
                    self.stdscr.addstr(6,2,f"Username       : {info[1]}")
                    self.stdscr.addstr(7,2,f"Level          : {info[2]}")
                    self.stdscr.addstr(8,2,f"XP             : {info[3]}")
                    self.stdscr.addstr(9,2,f"Money          : {info[4]}")
                else:
                    self.stdscr.addstr(4,2,"Player not found.")
                self.stdscr.refresh()
                self.stdscr.getch()

            elif choice == 1:  # Edit Player
                self.stdscr.clear()
                self.stdscr.addstr(2,2,"Enter Player Username: ")
                curses.echo()
                username = self.stdscr.getstr(2,25,20).decode()
                curses.noecho()

                info = get_player_details(db,username)
                if not info:
                    self.popup_message("Player not found.")
                    continue

                player_id = info[0]

                # === Prompt for new values ===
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
                self.popup_message(f"Player '{username}' updated successfully!")

            elif choice == 2:  # Back
                break







