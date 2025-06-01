from account import *
from character import *
from pnj import *
from quests import *
from database import *

import curses
import textwrap
import re




def manage_quests(self,db):
    player_id = self.current_user[0]
    quests = db.list_quests()

    if not quests:
        self.popup_message("No quests available")
        return

    options = [f"{q[0]} - {q[1]} : {q[2]} ({q[3]} or)" for q in quests]
    choice = self.navigate(options + ["Retour"])

    if choice is not None and choice < len(quests):
        quest_id = quests[choice][0]
        success = db.validate_quest(player_id,quest_id)
        if success:
            self.popup_message("Quest confirmed!")
        else:
            self.popup_message("Error")

def list_all_characters(self,db):
    characters = db.get_all_characters_from_database()

    # Largeurs de colonnes (ajuste si besoin)
    widths = {
        "Name":20,
        "Class":15,
        "Life":6,
        "Mana":6,
        "Force":7,
        "Int":5,
        "Agi":5,
        "User":20
    }

    # En-tête formatée
    header = f"{'Name':<{widths['Name']}} {'Class':<{widths['Class']}} {'Life':<{widths['Life']}} {'Mana':<{widths['Mana']}} {'Force':<{widths['Force']}} {'Int':<{widths['Int']}} {'Agi':<{widths['Agi']}} {'User':<{widths['User']}}"

    # Formater les lignes
    lines = []
    for c in characters:
        line = f"{c[0]:<{widths['Name']}} {c[1]:<{widths['Class']}} {c[2]:<{widths['Life']}} {c[3]:<{widths['Mana']}} {c[4]:<{widths['Force']}} {c[5]:<{widths['Int']}} {c[6]:<{widths['Agi']}} {c[7]:<{widths['User']}}"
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
        self.stdscr.addstr(curses.LINES - 1,2,"↑↓ to navigate, press enter to quit"[:curses.COLS - 4])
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

        self.stdscr.addstr(curses.LINES - 1,2,"↑↓ to navigate, press enter to quit"[:curses.COLS - 4])
        self.stdscr.refresh()

        key = self.stdscr.getch()
        if key == curses.KEY_DOWN and page < total_pages - 1:
            page += 1
        elif key == curses.KEY_UP and page > 0:
            page -= 1
        elif key in [curses.KEY_ENTER,10,13]:
            break


def list_top_players(self,db,n):
    players = db.top_players(n)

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

        self.stdscr.addstr(curses.LINES - 1,2,"↑↓ to navigate, press enter to quit"[:curses.COLS - 4])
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





def show_personal_quests(self,db):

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
        self.popup_message("No quests")
        return

    max_width = curses.COLS - 6
    lines = []

    for q in rows:
        quest_id,nom,desc,gold,xp,niveau,objets = q

        nom = re.sub(r"\[\d+\]$","",nom).strip()
        desc = " ".join(desc.split())
        objets_str = objets if objets else "None"

        lines.append(f"[{quest_id}] {nom} (Niv. {niveau})")

        wrapped_desc = textwrap.wrap(desc,width=max_width)
        for i,line in enumerate(wrapped_desc):
            prefix = "→ " if i == 0 else "  "
            lines.append(f"{prefix}{line}")

        lines.append(f"Rewards : {gold} gold, {xp} XP, Objects: {objets_str}")
        lines.append("")

    self.display_list("Your confirmed quests",lines)

def validate_quest_by_input(self,db):
    self.stdscr.clear()
    prompt = "Enter the name or Id of quest : "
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
            self.popup_message("✅  Quest confirmed!")
        else:
            self.popup_message("❌ Error.")
    else:
        self.popup_message("❌ Quest not found.")

def list_pnjs(self,db):
    pnjs = []
    with db._connection.cursor() as cur:
        cur.execute("SELECT id_pnj, nom FROM PNJ")
        pnjs = cur.fetchall()

    if not pnjs:
        self.popup_message("No npc found.")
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

        self.stdscr.addstr(curses.LINES - 1,2,"↑↓ to navigate, press enter to go back"[:curses.COLS - 4])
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
    prompt = "Enter the if or name of quest "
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
            self.popup_message("No npc found")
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
        self.stdscr.addstr(y,2,f"Name      : {nom}"[:max_width])
        y += 1
    if y < max_height:
        self.stdscr.addstr(y,2,f"Dialog : {dialogue}"[:max_width])
        y += 2

    if y < max_height:
        self.stdscr.addstr(y,2,"🎯 Associated quests :"[:max_width])
        y += 1
    if quetes:
        for q in quetes:
            if y < max_height:
                self.stdscr.addstr(y,4,f"- {q}"[:max_width])
                y += 1
    else:
        if y < max_height:
            self.stdscr.addstr(y,4,"No quest."[:max_width])
            y += 1

    if y < max_height:
        y += 1
        self.stdscr.addstr(y,2,"🎒 Inventory :"[:max_width])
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
            self.stdscr.addstr(y,4,"No object."[:max_width])
            y += 1

    if y + 2 < max_height:
        self.stdscr.addstr(y + 2,2,"Press anywhere to go back..."[:max_width])

    self.stdscr.refresh()
    self.stdscr.getch()

