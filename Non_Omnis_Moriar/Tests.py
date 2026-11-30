import random
import tkinter as tk
from tkinter import simpledialog, messagebox
from Entity import Entity
from Map import Map
from Items.Medkit import Medkit
from Items.DamageAura import DamageAura


class DummyCanvas:
    def create_rectangle(self, *args, **kwargs):
        return 0

    def create_oval(self, *args, **kwargs):
        return 0

    def coords(self, *args, **kwargs):
        pass

    def delete(self, *args, **kwargs):
        pass

    def tag_lower(self, *args, **kwargs):
        pass


class Tests:
    def __init__(self, game_manager):
        self.gm = game_manager
        self.panel = None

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
        self.panel.geometry("260x430")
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
        self._add_button("Fight Club (Simulations)", self.fights_menu)

    def close(self):
        self.gm.paused = False
        if self.panel:
            self.panel.destroy()
            self.panel = None

    def _add_button(self, text, action, parent=None):
        target = parent if parent is not None else self.panel
        tk.Button(target, text=text, command=action).pack(fill=tk.X, padx=10, pady=3)

    def _ask_xy(self, title):
        ans = simpledialog.askstring(title, "Enter tile x,y (0..49, e.g. 20,15):", parent=self.panel)
        if not ans:
            return None
        try:
            x, y = map(int, ans.split(","))
            return x, y
        except ValueError:
            messagebox.showerror("Error", "Invalid format! Enter e.g. 20,15", parent=self.panel)
            return None

    def add_wall(self):
        ans = simpledialog.askstring("Wall", "Enter tiles x1,y1,x2,y2 (e.g. 10,10,20,10):", parent=self.panel)
        if ans:
            try:
                x1, y1, x2, y2 = map(int, ans.split(","))
                if not self.gm.current_level.add_wall_segment(x1, y1, x2, y2, player=self.gm.player):
                    messagebox.showwarning("Error", "Cannot place wall here (tiles occupied or out of grid).", parent=self.panel)
            except ValueError:
                messagebox.showerror("Error", "Enter 4 numbers separated by commas.", parent=self.panel)

    def remove_wall(self):
        coords = self._ask_xy("Remove wall")
        if coords and not self.gm.current_level.remove_wall(*coords):
            messagebox.showwarning("Error", "No wall on this tile.", parent=self.panel)

    def add_enemy(self):
        coords = self._ask_xy("Add enemy")
        if coords:
            enemy = Entity(
                self.gm.canvas, coords[0], coords[1], "red", 10, luck=1, attack=1,
                tile_size=self.gm.TILE_SIZE, offset_y=self.gm.HUD_HEIGHT
            )
            if not self.gm.current_level.place_entity(enemy, *coords, player=self.gm.player):
                messagebox.showwarning("Error", "Tile occupied or out of bounds.", parent=self.panel)

    def remove_enemy(self):
        coords = self._ask_xy("Remove enemy")
        if coords and not self.gm.current_level.remove_entity(*coords):
            messagebox.showinfo("Info", "No enemy on this tile.", parent=self.panel)

    def add_item(self):
        coords = self._ask_xy("Add medkit")
        if coords:
            medkit = Medkit(
                self.gm.canvas, coords[0], coords[1],
                tile_size=self.gm.TILE_SIZE, offset_y=self.gm.HUD_HEIGHT
            )
            if not self.gm.current_level.place_item(medkit, *coords, player=self.gm.player):
                messagebox.showwarning("Error", "Tile occupied or out of bounds.", parent=self.panel)

    def remove_item(self):
        coords = self._ask_xy("Remove item")
        if coords and not self.gm.current_level.remove_item(*coords):
            messagebox.showinfo("Info", "No item on this tile.", parent=self.panel)

    def move_player(self):
        coords = self._ask_xy("Move player")
        if coords:
            if self.gm.current_level.is_tile_free(coords[0], coords[1]):
                self.gm.player.set_position(*coords)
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

    def fights_menu(self):
        fight_panel = tk.Toplevel(self.panel)
        fight_panel.title("Fight Club")
        fight_panel.geometry("260x180")
        fight_panel.resizable(False, False)

        self._add_button("Walka jeden na jednego (1v1)", self.test_One_on_One, parent=fight_panel)
        self._add_button("Szarza z 10 kratek (1vPlayer)", self.test_enemy_charge_winrate, parent=fight_panel)
        self._add_button("Eskalacja fali (1..100 vs Player)", self.test_swarm_escalation, parent=fight_panel)

    def _ask_enemy_template(self, title, templates):
        options = "\n".join(
            f"{idx}: {t['name']} (HP: {t['hp']}, ATK: {t['attack']}, LUCK: {t['luck']})"
            for idx, t in enumerate(templates)
        )
        ans = simpledialog.askinteger(
            title,
            f"Choose fighter number:\n{options}",
            minvalue=0,
            maxvalue=len(templates) - 1,
            parent=self.panel
        )
        if ans is None:
            return None
        return templates[ans]

    def _simulate_single_duel(self, template_a, template_b, dummy_canvas):
        fighter_a = Entity(
            dummy_canvas, 0, 0,
            color=template_a["color"],
            hp=template_a["hp"],
            luck=template_a["luck"],
            attack=template_a["attack"],
            name=template_a["name"]
        )
        fighter_b = Entity(
            dummy_canvas, 1, 0,
            color=template_b["color"],
            hp=template_b["hp"],
            luck=template_b["luck"],
            attack=template_b["attack"],
            name=template_b["name"]
        )

        a_starts = random.choice([True, False])
        while fighter_a.hp > 0 and fighter_b.hp > 0:
            if a_starts:
                fighter_b.hp -= random.randint(1, fighter_a.attack)
                if fighter_b.hp <= 0:
                    return "A"
                fighter_a.hp -= random.randint(1, fighter_b.attack)
                if fighter_a.hp <= 0:
                    return "B"
            else:
                fighter_a.hp -= random.randint(1, fighter_b.attack)
                if fighter_a.hp <= 0:
                    return "B"
                fighter_b.hp -= random.randint(1, fighter_a.attack)
                if fighter_b.hp <= 0:
                    return "A"
        return "Draw"

    def test_One_on_One(self):
        if not Map.ENEMY_TEMPLATES:
            Map.load_enemy_templates()

        if not Map.ENEMY_TEMPLATES:
            messagebox.showerror("Error", "No enemies found in enemies.csv!", parent=self.panel)
            return

        amount = simpledialog.askinteger(
            "Simulations",
            "How many fights to simulate?",
            minvalue=1,
            maxvalue=100000,
            parent=self.panel
        )
        if not amount:
            return

        template_a = self._ask_enemy_template("Fighter A", Map.ENEMY_TEMPLATES)
        if not template_a:
            return

        template_b = self._ask_enemy_template("Fighter B", Map.ENEMY_TEMPLATES)
        if not template_b:
            return

        dummy_canvas = DummyCanvas()
        wins_a = 0
        wins_b = 0
        draws = 0

        for _ in range(amount):
            winner = self._simulate_single_duel(template_a, template_b, dummy_canvas)
            if winner == "A":
                wins_a += 1
            elif winner == "B":
                wins_b += 1
            else:
                draws += 1

        pct_a = (wins_a / amount) * 100
        pct_b = (wins_b / amount) * 100
        pct_d = (draws / amount) * 100

        report = (
            f"Simulation results ({amount} fights):\n\n"
            f"Fighter A: {template_a['name']} (HP: {template_a['hp']}, ATK: {template_a['attack']})\n"
            f"  -> Wins: {wins_a} ({pct_a:.1f}%)\n\n"
            f"Fighter B: {template_b['name']} (HP: {template_b['hp']}, ATK: {template_b['attack']})\n"
            f"  -> Wins: {wins_b} ({pct_b:.1f}%)\n\n"
            f"Draws: {draws} ({pct_d:.1f}%)"
        )
        messagebox.showinfo("Fight Club Report", report, parent=self.panel)

    def _simulate_wave_vs_player(self, enemy_template, enemy_count, dummy_canvas):
        player = Entity(dummy_canvas, 0, 25, color="blue", hp=100, luck=0.5, attack=5, name="Player")
        aura = DamageAura(dummy_canvas, player, radius=5)
        player.add_item(aura)

        enemies = []
        for i in range(enemy_count):
            offset = (i // 2 + 1) * (-1 if i % 2 == 1 else 1) if i > 0 else 0
            ey = max(0, min(49, 25 + offset))
            enemy = Entity(
                dummy_canvas, 10, ey,
                color=enemy_template["color"],
                hp=enemy_template["hp"],
                luck=enemy_template["luck"],
                attack=enemy_template["attack"],
                name=enemy_template["name"]
            )
            enemies.append(enemy)

        p_atk_interval = self.gm.PLAYER_ATTACK_INTERVAL
        e_move_interval = self.gm.ENEMY_MOVE_INTERVAL
        e_atk_interval = self.gm.ENEMY_ATTACK_INTERVAL

        dt = 0.05
        p_atk_timer = 0.0
        e_move_timer = 0.0
        e_atk_timer = 0.0
        dummy_logs = []

        while player.hp > 0 and len(enemies) > 0:
            p_atk_timer += dt
            e_move_timer += dt
            e_atk_timer += dt

            if e_move_timer >= e_move_interval:
                e_move_timer = 0.0
                for enemy in enemies:
                    if abs(player.x - enemy.x) <= 1 and abs(player.y - enemy.y) <= 1:
                        continue
                    dx = 0 if player.x == enemy.x else (1 if player.x > enemy.x else -1)
                    dy = 0 if player.y == enemy.y else (1 if player.y > enemy.y else -1)

                    nx, ny = enemy.x + dx, enemy.y + dy
                    occupied = (nx == player.x and ny == player.y) or any(
                        other is not enemy and other.x == nx and other.y == ny for other in enemies
                    )
                    if not occupied:
                        enemy.move(dx, dy)

            if p_atk_timer >= p_atk_interval:
                p_atk_timer = 0.0
                player.use_items(enemies, dt, dummy_logs)

            if e_atk_timer >= e_atk_interval:
                e_atk_timer = 0.0
                for enemy in enemies:
                    if abs(enemy.x - player.x) <= 1 and abs(enemy.y - player.y) <= 1:
                        player.hp -= random.randint(1, enemy.attack)

        return player.hp > 0

    def test_enemy_charge_winrate(self):
        if not Map.ENEMY_TEMPLATES:
            Map.load_enemy_templates()

        amount = simpledialog.askinteger("Charge Test", "How many simulations?", minvalue=1, maxvalue=50000, parent=self.panel)
        if not amount:
            return

        template = self._ask_enemy_template("Select Enemy", Map.ENEMY_TEMPLATES)
        if not template:
            return

        dummy_canvas = DummyCanvas()
        enemy_wins = 0

        for _ in range(amount):
            player_survived = self._simulate_wave_vs_player(template, enemy_count=1, dummy_canvas=dummy_canvas)
            if not player_survived:
                enemy_wins += 1

        player_wins = amount - enemy_wins
        enemy_pct = (enemy_wins / amount) * 100
        player_pct = (player_wins / amount) * 100

        report = (
            f"1v1 Charge from 10 tiles ({amount} simulations):\n\n"
            f"Enemy: {template['name']} (HP: {template['hp']}, ATK: {template['attack']})\n"
            f"  -> Enemy killed player: {enemy_wins} ({enemy_pct:.1f}%)\n"
            f"  -> Player survived: {player_wins} ({player_pct:.1f}%)"
        )
        messagebox.showinfo("Charge Winrate Report", report, parent=self.panel)

    def test_swarm_escalation(self):
        if not Map.ENEMY_TEMPLATES:
            Map.load_enemy_templates()

        template = self._ask_enemy_template("Select Swarm Enemy", Map.ENEMY_TEMPLATES)
        if not template:
            return

        dummy_canvas = DummyCanvas()
        needed_to_kill = None

        for count in range(1, 101):
            player_survived = self._simulate_wave_vs_player(template, enemy_count=count, dummy_canvas=dummy_canvas)
            if not player_survived:
                needed_to_kill = count
                break

        if needed_to_kill is not None:
            msg = (
                f"Swarm Escalation Result ({template['name']}):\n\n"
                f"It took {needed_to_kill} enemy(ies) charging from 10 tiles to kill the Player!"
            )
        else:
            msg = (
                f"Swarm Escalation Result ({template['name']}):\n\n"
                f"Even 100 enemies charging together couldn't kill the Player!"
            )

        messagebox.showinfo("Swarm Escalation Report", msg, parent=self.panel)
