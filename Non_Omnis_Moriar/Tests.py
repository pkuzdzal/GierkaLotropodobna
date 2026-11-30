import tkinter as tk
from tkinter import simpledialog, messagebox
from Entity import Entity
from Map import Map
from Items.Medkit import Medkit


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
        if self.panel:
            self.panel.destroy()
            self.panel = None

    def _add_button(self, text, action):
        tk.Button(self.panel, text=text, command=action).pack(fill=tk.X, padx=10, pady=3)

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
