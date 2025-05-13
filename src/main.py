from character import *
from object import *
from quests import *
from monster import *
from pnj import *
import curses
from menu_manager import MenuManager
from database import Database
import os

def main_menu(stdscr):
    manager = MenuManager(stdscr)

    with Database() as db:
        db.initialize_db()

        if os.path.exists("data/objets.csv"):
            db.import_objects_from_csv("data/objets.csv")

        # === LOGIN WINDOW ===
        while True:
            is_logged_in = manager.login_window(db)
            if is_logged_in:
                break

        # === MAIN MENU ===
        while True:
            choice = manager.navigate(MenuManager.MAIN_MENU)
            if choice == 0:
                manager.manage_players(db)
            elif choice == 1:
                manager.manage_characters(db)
            elif choice == 2:
                manager.manage_generic(db, "Object", add_object, list_objects, update_object, delete_object)
            elif choice == 3:
                manager.manage_generic(db, "Quest", add_quest, list_quests, update_quest, delete_quest)
            elif choice == 4:
                manager.manage_generic(db, "Monster", add_monster, list_monsters, update_monster, delete_monster)
            elif choice == 5:
                manager.manage_generic(db, "NPC", add_pnj, list_pnjs, update_pnj, delete_pnj)
            elif choice == 6:
                manager.manage_inventory(db)
            elif choice == 7:
                break

curses.wrapper(main_menu)