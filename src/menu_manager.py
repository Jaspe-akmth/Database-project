# menu_manager.py
import curses
from account import add_player, list_players, update_player, delete_player
from character import add_character, list_characters, update_character, delete_character
from object import add_object, list_objects, update_object, delete_object
from quests import add_quest, list_quests, update_quest, delete_quest
from monster import add_monster, list_monsters, update_monster, delete_monster
from pnj import add_pnj, list_pnjs, update_pnj, delete_pnj

class MenuManager:
    MAIN_MENU = [
        "Manage Players",
        "Manage Characters",
        "Manage Objects",
        "Manage Quests",
        "Manage Monsters",
        "Manage NPCs",
        "Quit"
    ]

    SUB_MENUS = {
        "Manage Players": ["Add Player", "List Players", "Update Player", "Delete Player", "Back"],
        "Manage Characters": ["Add Character", "List Characters", "Update Character", "Delete Character", "Back"],
        "Manage Objects": ["Add Object", "List Objects", "Update Object", "Delete Object", "Back"],
        "Manage Quests": ["Add Quest", "List Quests", "Update Quest", "Delete Quest", "Back"],
        "Manage Monsters": ["Add Monster", "List Monsters", "Update Monster", "Delete Monster", "Back"],
        "Manage NPCs": ["Add NPC", "List NPCs", "Update NPC", "Delete NPC", "Back"]
    }

    def __init__(self, stdscr):
        self.stdscr = stdscr
        curses.curs_set(0)
        curses.start_color()
        curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_CYAN)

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

    def confirm_delete(self, item_type, item_id):
        self.stdscr.clear()
        self.stdscr.addstr(2, 2, f"Are you sure you want to delete {item_type} with ID {item_id}? (y/n)")
        self.stdscr.refresh()
        key = self.stdscr.getch()
        return key == ord('y')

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


