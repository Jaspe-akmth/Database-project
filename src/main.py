import curses
import os

from account import *
from character import *
from pnj import *
from quests import *
from object import *
from database import *

from import_monsters import import_monsters_from_xml
from import_characters import import_characters_from_json
from import_players import import_players_from_csv
from import_quests import import_quests_from_xml
from import_pnjs import import_pnjs_from_json

from menu_part_1 import MenuManager


def main_menu(stdscr):
    manager = MenuManager(stdscr)  # MenuManager est défini dans menu_part_1.py

    with Database() as db:
        db.initialize_db()

        if os.path.exists("data/pnjs.json"):
            import_pnjs_from_json(db, "data/pnjs.json")

        if os.path.exists("data/objets.csv"):
            db.import_objects_from_csv("data/objets.csv")

        if os.path.exists("data/quetes.xml"):
            import_quests_from_xml("data/quetes.xml")

        if os.path.exists("data/monstres.xml") and db.list_monstres() == []:
            import_monsters_from_xml("data/monstres.xml")

        if os.path.exists("data/personnages.json"):
            import_characters_from_json("data/personnages.json")

        if os.path.exists("data/joueurs.csv"):
            import_players_from_csv("data/joueurs.csv")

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
                manager.manage_monsters(db)
            elif choice == 5:
                manager.manage_generic(db,"NPC",add_pnj,fetch_pnjs,update_pnj,delete_pnj)
            elif choice == 6:
                manager.manage_inventory(db)
            elif choice == 7:
                manager.show_gold_per_hp_ranking(db)
            elif choice == 8:
                break

if __name__ == "__main__":
    curses.wrapper(main_menu)


