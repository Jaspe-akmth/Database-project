from account import *
from character import *
from pnj import *
from quests import *
from database import *

import curses
import textwrap
import re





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
            "List Top 10 Players", # 4
            "Show player with most chars of the same class", # 5
            "Back"  # 6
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

        elif choice == 4:
            self.list_top_players(db, 10)

        elif choice == 5:
            self.stdscr.clear()
            username = db.player_with_most_chars_with_same_class()[1]
            info = get_player_details(db,username)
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

        elif choice == 6:  # Back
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
