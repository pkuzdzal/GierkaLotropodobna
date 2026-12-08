import random
import tkinter as tk
from tkinter import simpledialog, messagebox
from Entity import Entity
from Map import Map
from Items.HealingPotion import HealingPotion
from Player import Player


class Tests:
    def __init__(self, game_manager):
        self.gm = game_manager
        self.panel = None

    # otwiera okno testow mapy w trakcie gry
    def open_menu(self):
        if self.gm.current_level is None:
            messagebox.showinfo("Info", "Click NEW GAME first.")
            return

        if self.gm.paused:
            return

        self.gm.paused = True
        self.gm.keys.clear()

        self.panel = tk.Toplevel(self.gm.window)
        self.panel.title("Tests (T) - Grid 0..49")
        self.panel.geometry("260x390")
        self.panel.resizable(False, False)
        self.panel.protocol("WM_DELETE_WINDOW", self.close)

        self._add_button("Add wall (x1,y1,x2,y2)", self.add_wall)
        self._add_button("Remove wall (x,y)", self.remove_wall)
        self._add_button("Add enemy (x,y)", self.add_enemy)
        self._add_button("Remove enemy (x,y)", self.remove_enemy)
        self._add_button("Add medkit (x,y)", self.add_item)
        self._add_button("Remove item (x,y)", self.remove_item)
        self._add_button("Move player (x,y)", self.move_player)
        self._add_button("Clear map (empty)", self.clear_map)
        self._add_button("Save to map.txt", self.save_file)
        self._add_button("Load from map.txt", self.load_file)
        self._add_button("Show object report", self.show_report)

    def close(self):
        self.gm.paused = False
        if self.panel is not None:
            self.panel.destroy()
            self.panel = None

    def _add_button(self, text, action):
        btn = tk.Button(self.panel, text=text, command=action)
        btn.pack(fill=tk.X, padx=10, pady=3)

    # pyta o wspolrzedne x,y
    def _ask_xy(self, title):
        ans = simpledialog.askstring(title, "Enter tile x,y (0..49, e.g. 20,15):", parent=self.panel)
        if not ans:
            return None
        try:
            parts = ans.split(",")
            x = int(parts[0])
            y = int(parts[1])
            return x, y
        except ValueError:
            messagebox.showerror("Error", "Invalid format! Enter e.g. 20,15", parent=self.panel)
            return None

    def add_wall(self):
        ans = simpledialog.askstring("Wall", "Enter tiles x1,y1,x2,y2 (e.g. 10,10,20,10):", parent=self.panel)
        if ans:
            try:
                parts = ans.split(",")
                x1 = int(parts[0])
                y1 = int(parts[1])
                x2 = int(parts[2])
                y2 = int(parts[3])
                ok = self.gm.current_level.add_wall_segment(x1, y1, x2, y2, player=self.gm.player)
                if not ok:
                    messagebox.showwarning("Error", "Cannot place wall here.", parent=self.panel)
            except ValueError:
                messagebox.showerror("Error", "Enter 4 numbers separated by commas.", parent=self.panel)

    def remove_wall(self):
        coords = self._ask_xy("Remove wall")
        if coords is not None:
            if not self.gm.current_level.remove_wall(coords[0], coords[1]):
                messagebox.showwarning("Error", "No wall on this tile.", parent=self.panel)

    def add_enemy(self):
        coords = self._ask_xy("Add enemy")
        if coords is not None:
            enemy = Entity(
                self.gm.canvas, coords[0], coords[1], "red", hp=10, luck=5, attack=2,
                tile_size=self.gm.TILE_SIZE, offset_y=self.gm.HUD_HEIGHT
            )
            if not self.gm.current_level.place_entity(enemy, coords[0], coords[1], player=self.gm.player):
                messagebox.showwarning("Error", "Tile occupied or out of bounds.", parent=self.panel)

    def remove_enemy(self):
        coords = self._ask_xy("Remove enemy")
        if coords is not None:
            if not self.gm.current_level.remove_entity(coords[0], coords[1]):
                messagebox.showinfo("Info", "No enemy on this tile.", parent=self.panel)

    def add_item(self):
        coords = self._ask_xy("Add medkit")
        if coords is not None:
            healingPotion = HealingPotion(
                self.gm.canvas, coords[0], coords[1],
                tile_size=self.gm.TILE_SIZE, offset_y=self.gm.HUD_HEIGHT
            )
            if not self.gm.current_level.place_item(healingPotion, coords[0], coords[1], player=self.gm.player):
                messagebox.showwarning("Error", "Tile occupied or out of bounds.", parent=self.panel)

    def remove_item(self):
        coords = self._ask_xy("Remove item")
        if coords is not None:
            if not self.gm.current_level.remove_item(coords[0], coords[1]):
                messagebox.showinfo("Info", "No item on this tile.", parent=self.panel)

    def move_player(self):
        coords = self._ask_xy("Move player")
        if coords is not None:
            if self.gm.current_level.is_tile_free(coords[0], coords[1]):
                self.gm.player.set_position(coords[0], coords[1])
            else:
                messagebox.showwarning("Error", "Player cannot stand here.", parent=self.panel)

    def clear_map(self):
        self.gm.current_level.clear()
        self.gm.current_level.draw_exits()

    def save_file(self):
        self.gm.current_level.save_to_file("map.txt")
        messagebox.showinfo("OK", "Saved to map.txt", parent=self.panel)

    def load_file(self):
        try:
            px, py = self.gm.room_pos
            self.gm.current_level.clear()
            new_map = Map.from_file(
                "map.txt", self.gm.canvas, px, py,
                tile_size=self.gm.TILE_SIZE, offset_y=self.gm.HUD_HEIGHT
            )
            new_map.draw_exits()
            self.gm.world[(px, py)] = new_map
            self.gm.current_level = new_map
            messagebox.showinfo("OK", "Loaded from map.txt", parent=self.panel)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.panel)

    def show_report(self):
        report = self.gm.current_level.report(self.gm.player)
        messagebox.showinfo("Map report", report, parent=self.panel)

    # menu testow walki z ekranu startowego
    def fights_menu(self):
        self.panel = tk.Toplevel(self.gm.window)
        self.panel.title("Testy walki")
        self.panel.geometry("260x300")
        self.panel.resizable(False, False)
        self.panel.protocol("WM_DELETE_WINDOW", self.close)

        self._add_button("Test metod Istoty", self.test_entity_methods)
        self._add_button("Jedna walka (raport)", self.test_single_fight)
        self._add_button("Walka 1 na 1 (wiele razy)", self.test_e_on_e)
        self._add_button("Walka z grupa wrogow", self.test_group_fight)

    # pokazuje liste wrogow z csv i zwraca wybranego
    def _ask_enemy_template(self, title, templates):
        options = ""
        for idx, t in enumerate(templates):
            options += f"{idx}: {t['name']} (HP: {t['hp']}, ATK: {t['attack']}, LUCK: {t['luck']})\n"

        ans = simpledialog.askinteger(
            title,
            f"Wybierz numer postaci:\n{options}",
            minvalue=0,
            maxvalue=len(templates) - 1,
            parent=self.panel
        )
        if ans is None:
            return None
        return templates[ans]

    # sprawdza leczenie, ranienie, hp, czy zyje i atak na sobie
    def test_entity_methods(self):
        player = Player(None, 0, 0, hp=100, luck=15, attack="1d6")
        goblin = Entity(None, 1, 0, "green", hp=25, luck=5, attack=4, name="Goblin")

        text = "--- TEST METOD ISTOTY ---\n"
        text += f"Start: {player.name} ma {player.get_hp()} HP, zyje: {player.is_alive()}\n"

        player.take_damage(40)
        text += f"Po otrzymaniu 40 obrazen: {player.get_hp()} HP\n"

        player.heal(15)
        text += f"Po uleczeniu o 15: {player.get_hp()} HP\n"

        player.heal(999)
        text += f"Po uleczeniu o 999 (nie przekracza max_hp): {player.get_hp()} HP\n\n"

        dmg, crit = player.attack_target(goblin)
        text += f"{player.name} bije {goblin.name} za {dmg} (krytyk: {crit})\n"
        text += f"{goblin.name} ma teraz {goblin.get_hp()} HP, zyje: {goblin.is_alive()}\n"

        goblin.take_damage(100)
        text += f"Po dobiciu {goblin.name} ma {goblin.get_hp()} HP, zyje: {goblin.is_alive()}\n"

        messagebox.showinfo("Wynik testu", text, parent=self.panel)
        self.save_test_logs(text)

    # przebieg pojedynczej walki tura po turze
    def test_single_fight(self):
        if not Map.ENEMY_TEMPLATES:
            Map.load_enemy_templates()

        if not Map.ENEMY_TEMPLATES:
            messagebox.showerror("Error", "Brak wrogow w enemies.csv!", parent=self.panel)
            return

        t1 = self._ask_enemy_template("Wojownik A", Map.ENEMY_TEMPLATES)
        t2 = self._ask_enemy_template("Wojownik B", Map.ENEMY_TEMPLATES)
        if t1 is None or t2 is None:
            return

        w1 = Entity(None, 0, 0, t1["color"], t1["hp"], t1["luck"], t1["attack"], name=t1["name"] + " A")
        w2 = Entity(None, 1, 0, t2["color"], t2["hp"], t2["luck"], t2["attack"], name=t2["name"] + " B")

        text = f"WALKA: {w1.name} (HP:{w1.hp}, ATK:{w1.attack}, LUCK:{w1.luck}) vs {w2.name} (HP:{w2.hp}, ATK:{w2.attack}, LUCK:{w2.luck})\n\n"
        tura = 1

        while w1.is_alive() and w2.is_alive():
            text += f"Tura {tura}:\n"

            dmg1, crit1 = w1.attack_target(w2)
            if crit1:
                text += f"  {w1.name} trafia krytycznie za {dmg1} -> {w2.name} ma {w2.get_hp()} HP\n"
            else:
                text += f"  {w1.name} trafia za {dmg1} -> {w2.name} ma {w2.get_hp()} HP\n"

            if not w2.is_alive():
                text += f"\nWygrywa {w1.name}!"
                break

            dmg2, crit2 = w2.attack_target(w1)
            if crit2:
                text += f"  {w2.name} trafia krytycznie za {dmg2} -> {w1.name} ma {w1.get_hp()} HP\n"
            else:
                text += f"  {w2.name} trafia za {dmg2} -> {w1.name} ma {w1.get_hp()} HP\n"

            if not w1.is_alive():
                text += f"\nWygrywa {w2.name}!"
                break

            tura += 1

        messagebox.showinfo("Przebieg walki", text, parent=self.panel)
        self.save_test_logs(text)

    # powtarza walke 1 na 1 wiele razy i liczy procent wygranych
    def test_e_on_e(self):
        if not Map.ENEMY_TEMPLATES:
            Map.load_enemy_templates()

        if not Map.ENEMY_TEMPLATES:
            messagebox.showerror("Error", "Brak wrogow w enemies.csv!", parent=self.panel)
            return

        amount = simpledialog.askinteger("Symulacja", "Ile walk zasymulowac?", minvalue=1, maxvalue=50000, parent=self.panel)
        if not amount:
            return

        t1 = self._ask_enemy_template("Wojownik A", Map.ENEMY_TEMPLATES)
        t2 = self._ask_enemy_template("Wojownik B", Map.ENEMY_TEMPLATES)
        if t1 is None or t2 is None:
            return

        wins_a = 0
        wins_b = 0
        draw = 0

        for i in range(amount):
            w1 = Entity(None, 0, 0, t1["color"], t1["hp"], t1["luck"], t1["attack"], name=t1["name"])
            w2 = Entity(None, 1, 0, t2["color"], t2["hp"], t2["luck"], t2["attack"], name=t2["name"])

            while w1.is_alive() and w2.is_alive():
                w1.attack_target(w2)
                w2.attack_target(w1)

            if w1.is_alive():
                wins_a += 1
            elif w2.is_alive():
                wins_b += 1
            else:
                draw += 1


        pct_a = round((wins_a / amount) * 100, 1)
        pct_b = round((wins_b / amount) * 100, 1)
        pct_draw = round((draw / amount) * 100, 1)

        report = (
            f"Wyniki po {amount} walkach:\n\n"
            f"Wojownik A: {t1['name']} (HP: {t1['hp']}, ATK: {t1['attack']}, LUCK: {t1['luck']})\n"
            f"  Wygrane: {wins_a} ({pct_a}%)\n\n"
            f"Wojownik B: {t2['name']} (HP: {t2['hp']}, ATK: {t2['attack']}, LUCK: {t2['luck']})\n"
            f"  Wygrane: {wins_b} ({pct_b}%)\n"
            f"Remis: {draw} ({pct_draw}%)\n"
        )
        messagebox.showinfo("Raport z walk", report, parent=self.panel)
        self.save_test_logs(report)

    # sprawdza jak gracz radzi sobie z grupa przeciwnikow
    def test_group_fight(self):
        if not Map.ENEMY_TEMPLATES:
            Map.load_enemy_templates()

        if not Map.ENEMY_TEMPLATES:
            messagebox.showerror("Error", "Brak wrogow w enemies.csv!", parent=self.panel)
            return

        amount = simpledialog.askinteger("Symulacja", "Ile walk zasymulowac?", minvalue=1, maxvalue=10000, parent=self.panel)
        enemy_count = simpledialog.askinteger("Wrogowie", "Ilu wrogow naraz?", minvalue=1, maxvalue=20, parent=self.panel)
        template = self._ask_enemy_template("Wybierz wroga", Map.ENEMY_TEMPLATES)
        if not amount or not enemy_count or template is None:
            return

        player_wins = 0
        avg_hp=0

        for i in range(amount):
            player = Player(None, 0, 0, hp=100, luck=15, attack="1d6")
            enemies = []
            for j in range(enemy_count):
                enemy = Entity(None, 1, 0, template["color"], template["hp"], template["luck"], template["attack"])
                enemies.append(enemy)

            while player.is_alive() and len(enemies) > 0:
                # gracz bije pierwszego zyjacego wroga
                target = enemies[0]
                player.attack_target(target)
                if not target.is_alive():
                    enemies.remove(target)

                # wszyscy zywi wrogowie oddaja cios
                for enemy in enemies:
                    enemy.attack_target(player)
                    if not player.is_alive():
                        break

            if player.is_alive():
                player_wins += 1
                avg_hp += player.get_hp()


        pct = round((player_wins / amount) * 100, 1)
        report = (
            f"Walka z grupa ({amount} symulacji):\n\n"
            f"Gracz (HP: 100, ATK: 8, LUCK: 10) vs {enemy_count}x {template['name']} (HP: {template['hp']}, ATK: {template['attack']}, LUCK: {template['luck']})\n"
            f"Gracz przezyl: {player_wins} razy ({pct}%)\n"
            f"Srednia ilosc hp gracza po walce: {avg_hp/amount})\n"
        )
        messagebox.showinfo("Raport z fali", report, parent=self.panel)
        self.save_test_logs(report)

    # dopisuje wynik testu do pliku tekstowego
    def save_test_logs(self, message):
        with open("test_logs.txt", "a", encoding="utf-8") as log_file:
            log_file.write(message)
            log_file.write("\n----------------------------------------\n\n")
