import tkinter as tk
import time
import random
from Entity import Entity
from Map import Map
from Items.DamageAura import DamageAura
from Tests import Tests
from Player import Player


class GameManager:
    GRID_SIZE = 50
    TILE_SIZE = 12
    HUD_HEIGHT = 70

    TARGET_FPS = 120
    PLAYER_MOVE_INTERVAL = 0.08
    PLAYER_ATTACK_INTERVAL = 0.5
    ENEMY_MOVE_INTERVAL = 0.45
    ENEMY_ATTACK_INTERVAL = 0.1
    SPAWN_INTERVAL = 4.5
    PLAYER_POTION_TIMER = 10

    def __init__(self, window, canvas):
        self.window = window
        self.canvas = canvas
        self._last_hud_hp = None
        self._last_hud_inv = None
        self._last_player_potions = None
        self.healing_potion_cooldown = 10

        self.player = None
        self.current_level = None
        self.hp_text_id = None
        self.inv_text_id = None
        self.healing_potion_amount = None
        self.keys = {}
        self.world = {}
        self.room_pos = (2, 2)
        self.game_active = False
        self.paused = False

        self.last_frame_time = 0.0
        self.player_move_timer = 0.0
        self.player_attack_timer = 0.0
        self.enemy_move_timer = 0.0
        self.enemy_attack_timer = 0.0
        self.spawn_timer = 0.0
        self.log_flush_timer = 0.0
        self.player_potion_timer = 0.0
        self.log_buffer = []

        self.tests = Tests(self)
        self._bind_events()

    def _bind_events(self):
        self.window.bind("<KeyPress>", self._on_key_press)
        self.window.bind("<KeyRelease>", self._on_key_release)

    def _on_key_press(self, event):
        key = event.keysym.lower()
        if key == "t":
            self.tests.open_menu()
            return
        if key == "escape":
            self.window.destroy()
            return

        # jak klawisz nie byl wczesniej wcisniety to ruszamy sie od razu bez czekania
        if not self.keys.get(key):
            self.player_move_timer = self.PLAYER_MOVE_INTERVAL
        self.keys[key] = True

    def _on_key_release(self, event):
        self.keys[event.keysym.lower()] = False

    # zapisuje zebrane logi walki do pliku
    def _flush_logs(self):
        if len(self.log_buffer) > 0:
            with open("logs.txt", "a", encoding="utf-8") as log_file:
                log_file.writelines(self.log_buffer)
            self.log_buffer.clear()

    # rysuje szara plansze i czarna siatke
    def _draw_grid(self):
        board_size = self.GRID_SIZE * self.TILE_SIZE
        self.canvas.create_rectangle(
            0, self.HUD_HEIGHT, board_size, self.HUD_HEIGHT + board_size,
            fill="#888888", outline="", tags="grid"
        )
        for i in range(self.GRID_SIZE + 1):
            pos = i * self.TILE_SIZE
            self.canvas.create_line(
                pos, self.HUD_HEIGHT, pos, self.HUD_HEIGHT + board_size,
                fill="black", width=1, tags="grid"
            )
            self.canvas.create_line(
                0, self.HUD_HEIGHT + pos, board_size, self.HUD_HEIGHT + pos,
                fill="black", width=1, tags="grid"
            )

    # rysuje gorny pasek ze stanem zycia i ekwipunkiem
    def _draw_hud(self):
        self.canvas.create_rectangle(0, 0, 600, self.HUD_HEIGHT, fill="#1a1a1a", outline="#444444")
        self.hp_text_id = self.canvas.create_text(
            15, 25, anchor="w", fill="#ff6666", text="HP: 100", font=("Arial", 12, "bold")
        )
        self.inv_text_id = self.canvas.create_text(
            140, 25, anchor="w", fill="#dddddd", text="Inventory: empty", font=("Arial", 11)
        )
        self.healing_potion_amount = self.canvas.create_text(
            140, 45, anchor="w", fill="#dddddd", text="Potions: 0", font=("Arial", 11)
        )
        self.potion_cooldown_text_id = self.canvas.create_text(
            230, 45, anchor="w", fill="#dddddd", text="Potion: READY", font=("Arial", 11)
        )


    # aktualizuje napisy na gornym pasku tylko jak cos sie zmienilo
    def update_hud(self):
        if self.player is None:
            return

        current_hp = int(self.player.get_hp())
        if current_hp != self._last_hud_hp:
            self.canvas.itemconfig(self.hp_text_id, text=f"HP: {current_hp}")
            self._last_hud_hp = current_hp

        if len(self.player.inventory) > 0:
            names = []
            for item in self.player.inventory:
                names.append(item.name)
            inv_text = "Inventory: " + ", ".join(names)
        else:
            inv_text = "Inventory: empty"

        if self.player.potions != self._last_player_potions:
            self.canvas.itemconfig(self.healing_potion_amount, text=f"Potions: {self.player.potions}")
            self._last_player_potions = self.player.potions

        if inv_text != self._last_hud_inv:
            self.canvas.itemconfig(self.inv_text_id, text=inv_text)
            self._last_hud_inv = inv_text

        if self.player_potion_timer >= self.PLAYER_POTION_TIMER:
            self.canvas.itemconfig(self.potion_cooldown_text_id, text="Potion: READY", fill="#66ff66")
        else:
            self.canvas.itemconfig(self.potion_cooldown_text_id, text=f"Potion: NOT READY {round(10-self.player_potion_timer)}", fill="#ff6666")
        

    # ekran startowy z przyciskami gry i testow
    def show_menu(self):
        self.canvas.delete("all")
        self.canvas.create_rectangle(0, 0, 600, 650, fill="black")
        self.canvas.create_text(300, 220, text="Non Omnis Moriar: Ruins of Mora", fill="white", font=("Arial", 22, "bold"))

        btn_start = tk.Button(self.window, text="NEW GAME", font=("Arial", 14, "bold"), command=self.start_game)
        self.canvas.create_window(300, 300, window=btn_start)

        self.canvas.create_text(300, 370, text="Testowanie Istot", fill="white", font=("Arial", 22, "bold"))
        btn_test = tk.Button(self.window, text="TEST", font=("Arial", 14, "bold"), command=self.tests.fights_menu)
        self.canvas.create_window(300, 430, window=btn_test)

    # uruchamia nowa rozgrywke i tworzy gracza oraz pierwszy pokoj
    def start_game(self):
        self.canvas.delete("all")
        self._draw_grid()
        self._draw_hud()

        self.keys.clear()
        self.world.clear()
        self.room_pos = (2, 2)
        self.game_active = True
        self.paused = False

        self._last_hud_hp = None
        self._last_hud_inv = None

        self.last_frame_time = time.perf_counter()
        self.player_move_timer = 0.0
        self.player_attack_timer = 0.0
        self.enemy_move_timer = 0.0
        self.enemy_attack_timer = 0.0
        self.spawn_timer = 0.0
        self.log_flush_timer = 0.0

        self.player = Player(
        self.canvas, x=25, y=25, hp=100, luck=15, attack="1d4",
        tile_size=self.TILE_SIZE, offset_y=self.HUD_HEIGHT
        )
        self.player.add_item(DamageAura(self.canvas, self.player, radius=5))

        self.current_level = Map(
            self.canvas, 2, 2, self.player,
            tile_size=self.TILE_SIZE, offset_y=self.HUD_HEIGHT
        )
        self.world[self.room_pos] = self.current_level
        self.current_level.draw_exits()
        self.update_hud()

        self.game_loop()

    # konczy gre i wraca do menu po dwoch sekundach
    def game_over(self, text_color):
        self.game_active = False
        self._flush_logs()
        self.canvas.create_text(
            300, self.HUD_HEIGHT + 300, text="GAME OVER", fill=text_color, font=("Arial", 24, "bold")
        )
        self.window.after(2000, self.show_menu)

    # przechodzi do sasiedniego pokoju na siatce swiata
    def change_room(self, direction):
        px, py = self.room_pos

        if direction == "up" and py > 0:
            new_coords = (px, py - 1)
            new_x = self.player.x
            new_y = self.GRID_SIZE - 2
        elif direction == "down" and py < 4:
            new_coords = (px, py + 1)
            new_x = self.player.x
            new_y = 1
        elif direction == "left" and px > 0:
            new_coords = (px - 1, py)
            new_x = self.GRID_SIZE - 2
            new_y = self.player.y
        elif direction == "right" and px < 4:
            new_coords = (px + 1, py)
            new_x = 1
            new_y = self.player.y
        else:
            return

        self.current_level.hide_contents()
        self.room_pos = new_coords
        self.player.set_position(new_x, new_y)
        self.spawn_timer = 0.0

        # jak nie bylismy jeszcze w tym pokoju to generujemy nowy
        if self.room_pos not in self.world:
            new_map = Map(
                self.canvas, self.room_pos[0], self.room_pos[1], self.player,
                tile_size=self.TILE_SIZE, offset_y=self.HUD_HEIGHT
            )
            self.world[self.room_pos] = new_map
            self.current_level = new_map
            self.current_level.draw_exits()
        else:
            self.current_level = self.world[self.room_pos]
            self.current_level.show_contents()

    # obsluguje wcisniete klawisze ruchu wsad i przejscia przez drzwi
    def _handle_player_movement(self):
        dx = 0
        dy = 0
        if self.keys.get("d"):
            dx += 1
        if self.keys.get("a"):
            dx -= 1
        if self.keys.get("s"):
            dy += 1
        if self.keys.get("w"):
            dy -= 1

        if dx == 0 and dy == 0:
            return False

        nx = self.player.x + dx
        ny = self.player.y + dy
        mid_from = 22
        mid_to = 27

        # sprawdzamy czy gracz wszedl w wyjscie na krawedzi mapy
        if nx == 0 and mid_from <= self.player.y <= mid_to and self.room_pos[0] > 0:
            self.change_room("left")
            return True
        if nx == self.GRID_SIZE - 1 and mid_from <= self.player.y <= mid_to and self.room_pos[0] < 4:
            self.change_room("right")
            return True
        if ny == 0 and mid_from <= self.player.x <= mid_to and self.room_pos[1] > 0:
            self.change_room("up")
            return True
        if ny == self.GRID_SIZE - 1 and mid_from <= self.player.x <= mid_to and self.room_pos[1] < 4:
            self.change_room("down")
            return True

        # zwykly ruch a jak na skos jest sciana to probujemy chociaz w jednym kierunku
        moved = self.current_level.move_if_free(self.player, dx, dy)
        if not moved and dx != 0 and dy != 0:
            moved = self.current_level.move_if_free(self.player, dx, 0)
            if not moved:
                moved = self.current_level.move_if_free(self.player, 0, dy)

        return moved

# sprawdza czy gracz wcisnal h i ma potke do wypicia
    def _player_drink_potion(self):
        if self.keys.get("h") and self.player.potions > 0:
            self.player.potions -= 1
            self.player.heal(20)
            return True
        return False
    
    # glowna petla gry
    def game_loop(self):
        if not self.game_active:
            return

        now = time.perf_counter()
        dt = now - self.last_frame_time
        if dt > 0.1:
            dt = 0.1
        self.last_frame_time = now

        # jak gra jest zapauzowana to czekamy
        if self.paused:
            self.window.after(30, self.game_loop)
            return

        # doliczamy czas jaki minal od ostatniej klatki
        self.player_move_timer += dt
        self.player_attack_timer += dt
        self.enemy_move_timer += dt
        self.enemy_attack_timer += dt
        self.spawn_timer += dt
        self.player_potion_timer += dt
        self.log_flush_timer += dt

        if self.player_move_timer >= self.PLAYER_MOVE_INTERVAL:
            if self._handle_player_movement():
                self.player_move_timer = 0.0

        if self.enemy_move_timer >= self.ENEMY_MOVE_INTERVAL:
            self.current_level.move_enemies(self.player)
            self.enemy_move_timer = 0.0

        if self.player_attack_timer >= self.PLAYER_ATTACK_INTERVAL:
            self.player_attack_timer = 0.0
            self.player.use_items(self.current_level.enemies, self.log_buffer)

        if self.enemy_attack_timer >= self.ENEMY_ATTACK_INTERVAL:
            self.enemy_attack_timer = 0.0
            self.current_level.check_enemy_attacks(self.player, self.log_buffer)

        if self.player_potion_timer >= self.PLAYER_POTION_TIMER:
            if self._player_drink_potion():
                self.player_potion_timer = 0.0
            

        self.current_level.check_ground_items_collisions(self.player)
        self.update_hud()

        if not self.player.is_alive():
            self.game_over("red")
            return

        # co jakis czas dorzucamy nowych wrogow do limitu dziesieciu
        if self.spawn_timer >= self.SPAWN_INTERVAL:
            self.spawn_timer = 0.0
            if self.current_level.spawned_enemies < 10:
                to_spawn = random.randint(1, 3)
                free_slots = 10 - self.current_level.spawned_enemies
                if to_spawn > free_slots:
                    to_spawn = free_slots
                for _ in range(to_spawn):
                    if self.current_level.spawn_enemy_randomly(self.player):
                        self.current_level.spawned_enemies += 1

        if self.log_flush_timer >= 1.0:
            self._flush_logs()
            self.log_flush_timer = 0.0

        self.window.update_idletasks()
        frame_time_ms = (time.perf_counter() - now) * 1000
        target_ms = 1000 / self.TARGET_FPS
        delay = int(round(target_ms - frame_time_ms))
        if delay < 1:
            delay = 1
        self.window.after(delay, self.game_loop)

