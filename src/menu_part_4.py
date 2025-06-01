
import curses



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
                    nom,type_,effet,prix,quantite,equipe = item
                    desc = f"{nom} ({type_}) x{quantite}"
                    if effet:
                        desc += f" | {effet}"
                    desc += f" | Prix: {prix}"
                    if equipe:
                        desc += " [equipped]"
                    self.stdscr.addstr(y,2,desc)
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


        elif choice == 4:  # List All Objects

            objets = db.list_objects()

            page_size = curses.LINES - 6

            page = 0

            while True:

                self.stdscr.clear()

                self.stdscr.addstr(2,2,f"--- All Objects (Page {page + 1}/{(len(objets) - 1) // page_size + 1}) ---")

                start = page * page_size

                end = start + page_size

                current_page = objets[start:end]

                y = 4

                for obj in current_page:
                    obj_id,nom,type_,effet,prix = obj
                    desc = f"[{obj_id}] {nom} ({type_})"
                    if effet:
                        desc += f" | {effet}"
                    desc += f" | Prix: {prix}"

                    if y >= curses.LINES - 2:
                        break

                    try:
                        self.stdscr.addnstr(y,2,desc,curses.COLS - 4)
                        y += 1
                    except curses.error:
                        pass

                self.stdscr.addstr(y + 1,2,"[←] back  [→] Next  [Q] exit")

                self.stdscr.refresh()

                key = self.stdscr.getch()

                if key in [ord("q"),ord("Q")]:

                    break

                elif key == curses.KEY_RIGHT and end < len(objets):

                    page += 1

                elif key == curses.KEY_LEFT and page > 0:

                    page -= 1


        elif choice == 5:  # Back
            break

def manage_monsters(self, db):
    while True:
        choice = self.navigate(self.SUB_MENUS["Manage Monsters"])

        if choice == 1:  # Back
            break
        if choice == 0:  # List Monsters
            monstres = db.list_monstres()
            if not monstres:
                self.popup_message("No monsters")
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
                                           "[←] back  [→] Next  [Q] exit [Enter] to see details of monster")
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
                        self.stdscr.addstr(y + 3,2,"Enter Id of monster  : ")
                        self.stdscr.refresh()
                        curses.echo()
                        monstre_id = int(self.stdscr.getstr(y + 3,40,5).decode())
                        curses.noecho()

                        monstre = next((m for m in monstres if m[0] == monstre_id),None)
                        if monstre:
                            self.stdscr.clear()
                            try:
                                self.stdscr.addstr(2,2,f"Name     : {monstre[1]}")
                                self.stdscr.addstr(3,2,f"Attack : {monstre[2]}")
                                self.stdscr.addstr(4,2,f"Defense : {monstre[3]}")
                                self.stdscr.addstr(5,2,f"Life     : {monstre[4]}")
                            except curses.error:
                                pass

                            y = 7
                            # Affichage du butin OR
                            with db._connection.cursor() as cur:
                                cur.execute("SELECT butin_or, probabilite_or FROM Monstre WHERE id_monstre = %s",(monstre[0],))
                                result = cur.fetchone()
                                if result and result[0]:
                                    quantite_or = result[0]
                                    proba_or = result[1] or 0
                                    self.stdscr.addstr(y,2,f"💰 Gold : {quantite_or} pièces ({round(proba_or * 100)}%)")
                                    y += 2

                            # Affichage des butins objets
                            butins = db.get_butins(monstre[0])
                            if butins:
                                try:
                                    self.stdscr.addstr(y,2,"🎁 Rewards :")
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
                                if result and result[0]:
                                    self.stdscr.addstr(y,2,"(Pas d'autres butins)")
                                else:
                                    self.stdscr.addstr(y,2,"Ce monstre n'a aucun butin.")
                                y += 1

                            self.stdscr.refresh()
                            self.stdscr.getch()
                        else:
                            self.popup_message("ID invalide.")
                    except:
                        curses.noecho()
                        self.popup_message("Entrée invalide.")



