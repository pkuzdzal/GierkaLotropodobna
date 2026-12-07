import random
import csv
from Wall import Wall
from Entity import Entity
from Items.HealingPotion import HealingPotion


class Map:
    GRID_SIZE = 50
    ENEMY_TEMPLATES = []

    def __init__(self, canvas, room_x, room_y, player, tile_size=12, offset_y=50, empty_map=False):
        self.canvas = canvas
        self.room_x = room_x
        self.room_y = room_y
        self.tile_size = tile_size
        self.offset_y = offset_y
        self.walls = []
        self.enemies = []
        self.ground_items = []
        self.spawned_enemies = 0
        self.exit_ids = []

        if not empty_map and player is not None:
            self.generate_walls(player)
            self.spawn_enemy_randomly(player)
            self.spawned_enemies = len(self.enemies)
            self.generate_items(player)

    # tworzy pusta mape bez scian i wrogow
    @classmethod
    def empty(cls, canvas, room_x, room_y, tile_size=12, offset_y=50):
        return cls(canvas, room_x, room_y, None, tile_size, offset_y, empty_map=True)

    # wczytuje uklad pokoju z pliku tekstowego
    @classmethod
    def from_file(cls, path, canvas, room_x, room_y, tile_size=12, offset_y=50):
        game_map = cls.empty(canvas, room_x, room_y, tile_size, offset_y)
        with open(path, "r", encoding="utf-8") as file:
            for line in file:
                parts = line.strip().split(";")
                data = []
                for p in parts:
                    data.append(p.strip())

                if not data[0]:
                    continue

                if data[0] == "WALL":
                    x = int(data[1])
                    y = int(data[2])
                    game_map.add_wall(x, y)
                elif data[0] == "ENTITY":
                    x = int(data[1])
                    y = int(data[2])
                    hp = int(data[3])
                    enemy = Entity(canvas, x, y, "red", hp, luck=5, attack="1d4", tile_size=tile_size, offset_y=offset_y)
                    game_map.place_entity(enemy, x, y)
                elif data[0] == "ITEM":
                    x = int(data[1])
                    y = int(data[2])
                    heal = int(data[3])
                    healingPotion = HealingPotion(canvas, x, y, heal=heal, tile_size=tile_size, offset_y=offset_y)
                    game_map.place_item(healingPotion, x, y)

        game_map.spawned_enemies = len(game_map.enemies)
        return game_map

    # laduje szablony przeciwnikow z pliku csv
    @classmethod
    def load_enemy_templates(cls, path="enemies.csv"):
        cls.ENEMY_TEMPLATES.clear()
        with open(path, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file, skipinitialspace=True)
            for row in reader:
                template = {
                    "name": row["name"].strip(),
                    "color": row["color"].strip(),
                    "hp": int(row["hp"]),
                    "luck": float(row["luck"]),
                    "attack": row["attack"].strip(),
                    "weight": int(row.get("weight", 1)),
                }
                cls.ENEMY_TEMPLATES.append(template)

    # zapisuje aktualny pokoj do pliku
    def save_to_file(self, path):
        lines = []
        for w in self.walls:
            lines.append(f"WALL;{w.x};{w.y}")
        for e in self.enemies:
            lines.append(f"ENTITY;{e.x};{e.y};{int(e.get_hp())}")
        for i in self.ground_items:
            lines.append(f"ITEM;{i.x};{i.y};{int(i.heal)}")

        with open(path, "w", encoding="utf-8") as file:
            for line in lines:
                file.write(line + "\n")

    # przelicza wspolrzedne kratki na rogi prostokata w pikselach
    def _tile_to_pixels(self, x, y):
        px1 = x * self.tile_size
        py1 = self.offset_y + y * self.tile_size
        px2 = px1 + self.tile_size
        py2 = py1 + self.tile_size
        return px1, py1, px2, py2

    # rysuje niebieskie przejscia na srodku scian pokoju
    def draw_exits(self):
        self.clear_exits()
        mid_from = 22
        mid_to = 27

        if self.room_y > 0:
            for x in range(mid_from, mid_to + 1):
                rect = self.canvas.create_rectangle(*self._tile_to_pixels(x, 0), fill="#7BB7B9", outline="")
                self.exit_ids.append(rect)
        if self.room_y < 4:
            for x in range(mid_from, mid_to + 1):
                rect = self.canvas.create_rectangle(*self._tile_to_pixels(x, self.GRID_SIZE - 1), fill="#7BB7B9", outline="")
                self.exit_ids.append(rect)
        if self.room_x > 0:
            for y in range(mid_from, mid_to + 1):
                rect = self.canvas.create_rectangle(*self._tile_to_pixels(0, y), fill="#7BB7B9", outline="")
                self.exit_ids.append(rect)
        if self.room_x < 4:
            for y in range(mid_from, mid_to + 1):
                rect = self.canvas.create_rectangle(*self._tile_to_pixels(self.GRID_SIZE - 1, y), fill="#7BB7B9", outline="")
                self.exit_ids.append(rect)

    def clear_exits(self):
        for item_id in self.exit_ids:
            self.canvas.delete(item_id)
        self.exit_ids.clear()

    # ukrywa grafike obiektow przy wyjsciu z pokoju
    def hide_contents(self):
        self.clear_exits()
        for w in self.walls:
            self.canvas.delete(w.id)
        for e in self.enemies:
            self.canvas.delete(e.id)
        for i in self.ground_items:
            self.canvas.delete(i.id)

    # przywraca grafike obiektow po powrocie do pokoju
    def show_contents(self):
        self.draw_exits()
        for w in self.walls:
            w.create_graphics()
        for e in self.enemies:
            e.create_graphics()
        for i in self.ground_items:
            i.create_graphics()

    def in_bounds(self, x, y):
        if 0 <= x < self.GRID_SIZE and 0 <= y < self.GRID_SIZE:
            return True
        return False

    def is_wall(self, x, y):
        for w in self.walls:
            if w.x == x and w.y == y:
                return True
        return False

    def is_enemy(self, x, y, ignore=None):
        for e in self.enemies:
            if e is not ignore and e.x == x and e.y == y:
                return True
        return False

    def is_item(self, x, y):
        for i in self.ground_items:
            if i.x == x and i.y == y:
                return True
        return False

    # sprawdza czy pole jest puste i mozna na nim stanac
    def is_tile_free(self, x, y, player=None, ignore_entity=None):
        if not self.in_bounds(x, y):
            return False
        if self.is_wall(x, y):
            return False
        if self.is_enemy(x, y, ignore=ignore_entity):
            return False
        if self.is_item(x, y):
            return False
        if player is not None and player.x == x and player.y == y:
            return False
        return True

    def add_wall(self, x, y, player=None):
        if not self.is_tile_free(x, y, player=player):
            return None
        wall = Wall(self.canvas, x, y, self.tile_size, self.offset_y)
        self.walls.append(wall)
        return wall

    # stawia odcinek sciany od jednego punktu do drugiego
    def add_wall_segment(self, x1, y1, x2, y2, player=None):
        sx1 = min(x1, x2)
        sx2 = max(x1, x2)
        sy1 = min(y1, y2)
        sy2 = max(y1, y2)
        added = False
        for x in range(sx1, sx2 + 1):
            for y in range(sy1, sy2 + 1):
                if self.add_wall(x, y, player=player) is not None:
                    added = True
        return added

    def place_item(self, item, x, y, player=None):
        if not self.is_tile_free(x, y, player=player):
            if self.canvas is not None:
                self.canvas.delete(item.id)
            return False
        item.set_position(x, y)
        if item not in self.ground_items:
            self.ground_items.append(item)
        return True

    def place_entity(self, entity, x, y, player=None):
        if not self.is_tile_free(x, y, player=player, ignore_entity=entity):
            if self.canvas is not None:
                self.canvas.delete(entity.id)
            return False
        entity.set_position(x, y)
        if entity not in self.enemies:
            self.enemies.append(entity)
        return True

    def remove_item(self, x, y):
        for i in self.ground_items[:]:
            if i.x == x and i.y == y:
                self.canvas.delete(i.id)
                self.ground_items.remove(i)
                return True
        return False

    def remove_entity(self, x, y):
        for e in self.enemies[:]:
            if e.x == x and e.y == y:
                self.canvas.delete(e.id)
                self.enemies.remove(e)
                return True
        return False

    def remove_wall(self, x, y):
        for w in self.walls[:]:
            if w.x == x and w.y == y:
                w.remove()
                self.walls.remove(w)
                return True
        return False

    def clear(self):
        self.hide_contents()
        self.walls.clear()
        self.enemies.clear()
        self.ground_items.clear()

    # zwraca tekstowy raport o obiektach na mapie
    def report(self, player):
        lines = []
        lines.append(f"Walls ({len(self.walls)} tiles)")
        lines.append(f"\nEntities ({len(self.enemies) + 1}):")
        if player is not None:
            lines.append(f"  Player: ({player.x}, {player.y}) HP={int(player.get_hp())}")
        for e in self.enemies:
            lines.append(f"  {e.name}: ({e.x}, {e.y}) HP={round(e.get_hp(), 1)}")
        lines.append(f"\nItems ({len(self.ground_items)}):")
        for i in self.ground_items:
            lines.append(f"  {i.name}: ({i.x}, {i.y})")
        return "\n".join(lines)

    # losuje kilka prostych scian w pokoju z dala od gracza
    def generate_walls(self, player):
        wall_count = random.randint(5, 8)
        for _ in range(wall_count):
            for _ in range(30):
                horizontal = random.choice([True, False])
                length = random.randint(5, 12)

                if horizontal:
                    x1 = random.randint(3, self.GRID_SIZE - 4 - length)
                    y1 = random.randint(3, self.GRID_SIZE - 4)
                    x2 = x1 + length
                    y2 = y1
                else:
                    x1 = random.randint(3, self.GRID_SIZE - 4)
                    y1 = random.randint(3, self.GRID_SIZE - 4 - length)
                    x2 = x1
                    y2 = y1 + length

                if player is not None:
                    if x1 - 2 <= player.x <= x2 + 2 and y1 - 2 <= player.y <= y2 + 2:
                        continue

                overlaps = False
                for cx in range(x1, x2 + 1):
                    for cy in range(y1, y2 + 1):
                        if self.is_wall(cx, cy):
                            overlaps = True
                            break
                if overlaps:
                    continue

                self.add_wall_segment(x1, y1, x2, y2, player=player)
                break

    # losuje miejsce i tworzy przeciwnika z szablonow csv
    def spawn_enemy_randomly(self, player=None):
        if not self.ENEMY_TEMPLATES:
            self.load_enemy_templates()

        weights = []
        for t in self.ENEMY_TEMPLATES:
            weights.append(t["weight"])

        for _ in range(40):
            x = random.randint(2, self.GRID_SIZE - 3)
            y = random.randint(2, self.GRID_SIZE - 3)
            template = random.choices(self.ENEMY_TEMPLATES, weights=weights, k=1)[0]

            if self.is_tile_free(x, y, player=player):
                enemy = Entity(
                    self.canvas,
                    x,
                    y,
                    color=template["color"],
                    hp=template["hp"],
                    luck=template["luck"],
                    attack=template["attack"],
                    tile_size=self.tile_size,
                    offset_y=self.offset_y,
                    name=template["name"],
                )
                self.place_entity(enemy, x, y, player=player)
                return enemy
        return None

    # rozrzuca apteczki po mapie
    def generate_items(self, player):
        count = random.randint(1, 3)
        for _ in range(count):
            for _ in range(40):
                x = random.randint(2, self.GRID_SIZE - 3)
                y = random.randint(2, self.GRID_SIZE - 3)
                if self.is_tile_free(x, y, player=player):
                    healingPotion = HealingPotion(self.canvas, x, y, tile_size=self.tile_size, offset_y=self.offset_y)
                    if self.place_item(healingPotion, x, y, player=player):
                        break

    # przesuwa istote o podany wektor jesli docelowe pole jest wolne
    def move_if_free(self, entity, dx, dy, player=None):
        nx = entity.x + dx
        ny = entity.y + dy
        if not self.in_bounds(nx, ny):
            return False
        if self.is_wall(nx, ny):
            return False
        if self.is_enemy(nx, ny, ignore=entity):
            return False
        if player is not None and nx == player.x and ny == player.y:
            return False
        entity.move(dx, dy)
        return True

    # porusza wrogow w strone gracza
    def move_enemies(self, player):
        for enemy in self.enemies:
            if abs(player.x - enemy.x) <= 1 and abs(player.y - enemy.y) <= 1:
                continue

            dx = 0
            if player.x > enemy.x:
                dx = 1
            elif player.x < enemy.x:
                dx = -1

            dy = 0
            if player.y > enemy.y:
                dy = 1
            elif player.y < enemy.y:
                dy = -1

            if dx != 0 and dy != 0 and self.move_if_free(enemy, dx, dy, player=player):
                continue
            if dx != 0 and self.move_if_free(enemy, dx, 0, player=player):
                continue
            if dy != 0:
                self.move_if_free(enemy, 0, dy, player=player)

    # sprawdza czy wrogowie stoja obok gracza i go atakuja
    def check_enemy_attacks(self, player, log_buffer):
        for enemy in self.enemies:
            if abs(enemy.x - player.x) <= 1 and abs(enemy.y - player.y) <= 1:
                dmg, is_crit = enemy.attack_target(player)
                if is_crit:
                    log_buffer.append(f"{enemy.name} deals {dmg} damage to player. This is a crit!\n")
                else:
                    log_buffer.append(f"{enemy.name} deals {dmg} damage to player\n")

    # sprawdza czy gracz wszedl na apteczke
    def check_ground_items_collisions(self, player):
        for item in self.ground_items[:]:
            if item.x == player.x and item.y == player.y:
                item.pickup(player)
                self.ground_items.remove(item)