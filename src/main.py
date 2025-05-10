# main.py
import curses
from menu_manager import MenuManager
from database import Database
from account import *
from character import *
from object import *
from quests import *
from monster import *
from pnj import *

def main_menu(stdscr):
    manager = MenuManager(stdscr)

    with Database() as db:
        db.initialize_db()

        while True:
            choice = manager.navigate(MenuManager.MAIN_MENU)

            if choice == 0:
                manager.manage_generic(db, "Player", add_player, list_players, update_player, delete_player)
            elif choice == 1:
                manager.manage_generic(db, "Character", add_character, list_characters, update_character, delete_character)
            elif choice == 2:
                manager.manage_generic(db, "Object", add_object, list_objects, update_object, delete_object)
            elif choice == 3:
                manager.manage_generic(db, "Quest", add_quest, list_quests, update_quest, delete_quest)
            elif choice == 4:
                manager.manage_generic(db, "Monster", add_monster, list_monsters, update_monster, delete_monster)
            elif choice == 5:
                manager.manage_generic(db, "NPC", add_pnj, list_pnjs, update_pnj, delete_pnj)
            elif choice == 6:
                break

curses.wrapper(main_menu)


