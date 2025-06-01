from account import *
from character import *
from pnj import *
from quests import *
from database import *



import curses
import textwrap
import re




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
