import random
import csv
from Wall import Wall
from Entity import Entity
from Items.Medkit import Medkit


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

        if not empty_map and player:
            self.generate_walls(player)
            self.spawn_enemy_randomly(player)
            self.spawned_enemies = len(self.enemies)
            self.generate_items(player)

    @classmethod
    def empty(cls, canvas, room_x, room_y, tile_size=12, offset_y=50):
        return cls(canvas, room_x, room_y, None, tile_size, offset_y, empty_map=True)

    @classmethod
    def from_file(cls, path, canvas, room_x, room_y, tile_size=12, offset_y=50):
        game_map = cls.empty(canvas, room_x, room_y, tile_size, offset_y)
        with open(path, "r", encoding="utf-8") as file:
            for line in file:
                data = [x.strip() for x in line.strip().split(";")]
                if not data[0]:
                    continue
                if data[0] == "WALL":
                    x, y = map(int, data[1:3])
                    game_map.add_wall(x, y)
                elif data[0] == "ENTITY":
                    x, y, hp = map(int, data[1:4])
                    enemy = Entity(canvas, x, y, "red", hp, luck=1, tile_size=tile_size, offset_y=offset_y)
                    game_map.place_entity(enemy, x, y)
                elif data[0] == "ITEM":
                    x, y, heal = map(int, data[1:4])
                    medkit = Medkit(canvas, x, y, heal=heal, tile_size=tile_size, offset_y=offset_y)
                    game_map.place_item(medkit, x, y)
        game_map.spawned_enemies = len(game_map.enemies)
        return game_map

    @classmethod
    def load_enemy_templates(cls, path="enemies.csv"):
        cls.ENEMY_TEMPLATES.clear()
        with open(path, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                cls.ENEMY_TEMPLATES.append({
                    "name": row["name"].strip(),
                    "color": row["color"].strip(),
                    "hp": int(row["hp"]),
                    "luck": float(row["luck"]),
                    "attack": int(row.get("attack", 1)),
                    "weight": int(row.get("weight", 1)),
                })

    def save_to_file(self, path):
        lines = (
            [f"WALL;{w.x};{w.y}" for w in self.walls]
            + [f"ENTITY;{e.x};{e.y};{int(e.hp)}" for e in self.enemies]
            + [f"ITEM;{i.x};{i.y};{int(i.heal)}" for i in self.ground_items]
        )
        with open(path, "w", encoding="utf-8") as file:
            file.write("\n".join(lines) + "\n")

    def _tile_to_pixels(self, x, y):
        px1 = x * self.tile_size
        py1 = self.offset_y + y * self.tile_size
        return px1, py1, px1 + self.tile_size, py1 + self.tile_size

    def draw_exits(self):
        self.clear_exits()
        mid_from, mid_to = 22, 27

        if self.room_y > 0:
            for x in range(mid_from, mid_to + 1):
                self.exit_ids.append(self.canvas.create_rectangle(*self._tile_to_pixels(x, 0), fill="#7BB7B9", outline=""))
        if self.room_y < 4:
            for x in range(mid_from, mid_to + 1):
                self.exit_ids.append(self.canvas.create_rectangle(*self._tile_to_pixels(x, self.GRID_SIZE - 1), fill="#7BB7B9", outline=""))
        if self.room_x > 0:
            for y in range(mid_from, mid_to + 1):
                self.exit_ids.append(self.canvas.create_rectangle(*self._tile_to_pixels(0, y), fill="#7BB7B9", outline=""))
        if self.room_x < 4:
            for y in range(mid_from, mid_to + 1):
                self.exit_ids.append(self.canvas.create_rectangle(*self._tile_to_pixels(self.GRID_SIZE - 1, y), fill="#7BB7B9", outline=""))

    def clear_exits(self):
        for item_id in self.exit_ids:
            self.canvas.delete(item_id)
        self.exit_ids.clear()

    def hide_contents(self):
        self.clear_exits()
        for obj in self.enemies + self.ground_items + self.walls:
            self.canvas.delete(obj.id)

    def show_contents(self):
        self.draw_exits()
        for obj in self.walls + self.enemies + self.ground_items:
            obj.create_graphics()

    def in_bounds(self, x, y):
        return 0 <= x < self.GRID_SIZE and 0 <= y < self.GRID_SIZE

    def is_wall(self, x, y):
        return any(w.x == x and w.y == y for w in self.walls)

    def is_enemy(self, x, y, ignore=None):
        return any(e is not ignore and e.x == x and e.y == y for e in self.enemies)

    def is_item(self, x, y):
        return any(i.x == x and i.y == y for i in self.ground_items)

    def is_tile_free(self, x, y, player=None, ignore_entity=None):
        if not self.in_bounds(x, y):
            return False
        if self.is_wall(x, y) or self.is_enemy(x, y, ignore=ignore_entity) or self.is_item(x, y):
            return False
        if player and player.x == x and player.y == y:
            return False
        return True

    def add_wall(self, x, y, player=None):
        if not self.is_tile_free(x, y, player=player):
            return None
        wall = Wall(self.canvas, x, y, self.tile_size, self.offset_y)
        self.walls.append(wall)
        return wall

    def add_wall_segment(self, x1, y1, x2, y2, player=None):
        sx1, sx2 = min(x1, x2), max(x1, x2)
        sy1, sy2 = min(y1, y2), max(y1, y2)
        added = False
        for x in range(sx1, sx2 + 1):
            for y in range(sy1, sy2 + 1):
                if self.add_wall(x, y, player=player):
                    added = True
        return added

    def place_item(self, item, x, y, player=None):
        if not self.is_tile_free(x, y, player=player):
            self.canvas.delete(item.id)
            return False
        item.set_position(x, y)
        if item not in self.ground_items:
            self.ground_items.append(item)
        return True

    def place_entity(self, entity, x, y, player=None):
        if not self.is_tile_free(x, y, player=player, ignore_entity=entity):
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

    def report(self, player):
        lines = [f"Walls ({len(self.walls)} tiles)"]
        lines.append(f"\nEntities ({len(self.enemies) + 1}):")
        if player:
            lines.append(f"  Player: ({player.x}, {player.y}) HP={int(player.hp)}")
        for e in self.enemies:
            lines.append(f"  {e.name}: ({e.x}, {e.y}) HP={round(e.hp, 1)}")
        lines.append(f"\nItems ({len(self.ground_items)}):")
        for i in self.ground_items:
            lines.append(f"  {i.name}: ({i.x}, {i.y})")
        return "\n".join(lines)

    def generate_walls(self, player):
        for _ in range(random.randint(5, 8)):
            for _ in range(30):
                horizontal = random.choice([True, False])
                length = random.randint(5, 12)
                x1 = random.randint(3, self.GRID_SIZE - 4 - (length if horizontal else 0))
                y1 = random.randint(3, self.GRID_SIZE - 4 - (0 if horizontal else length))
                x2 = x1 + (length if horizontal else 0)
                y2 = y1 + (0 if horizontal else length)

                if player and (x1 - 2 <= player.x <= x2 + 2 and y1 - 2 <= player.y <= y2 + 2):
                    continue

                overlaps_wall = any(
                    self.is_wall(cx, cy)
                    for cx in range(x1, x2 + 1)
                    for cy in range(y1, y2 + 1)
                )
                if overlaps_wall:
                    continue

                self.add_wall_segment(x1, y1, x2, y2, player=player)
                break

    def spawn_enemy_randomly(self, player=None): 
        if not self.ENEMY_TEMPLATES:
            self.load_enemy_templates()


        for _ in range(40):
            x = random.randint(2, self.GRID_SIZE - 3)
            y = random.randint(2, self.GRID_SIZE - 3)
            weights = [t["weight"] for t in self.ENEMY_TEMPLATES]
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

    def generate_items(self, player):
        count = random.randint(1, 3)
        for _ in range(count):
            for _ in range(40):
                x = random.randint(2, self.GRID_SIZE - 3)
                y = random.randint(2, self.GRID_SIZE - 3)
                if self.is_tile_free(x, y, player=player):
                    medkit = Medkit(self.canvas, x, y, tile_size=self.tile_size, offset_y=self.offset_y)
                    if self.place_item(medkit, x, y, player=player):
                        break

    def move_if_free(self, entity, dx, dy, player=None):
        nx, ny = entity.x + dx, entity.y + dy
        if not self.in_bounds(nx, ny):
            return False
        if self.is_wall(nx, ny) or self.is_enemy(nx, ny, ignore=entity):
            return False
        if player and nx == player.x and ny == player.y:
            return False
        entity.move(dx, dy)
        return True

    def move_enemies(self, player):
        for enemy in self.enemies:
            dx = 0 if player.x == enemy.x else (1 if player.x > enemy.x else -1)
            dy = 0 if player.y == enemy.y else (1 if player.y > enemy.y else -1)

            if abs(player.x - enemy.x) <= 1 and abs(player.y - enemy.y) <= 1:
                continue

            if dx != 0 and dy != 0 and self.move_if_free(enemy, dx, dy, player=player):
                continue
            if dx != 0 and self.move_if_free(enemy, dx, 0, player=player):
                continue
            if dy != 0:
                self.move_if_free(enemy, 0, dy, player=player)

    def check_enemy_attacks(self, player, log_buffer):
        for enemy in self.enemies:
            if abs(enemy.x - player.x) <= 1 and abs(enemy.y - player.y) <= 1:
                crit=random.randint(1,100)
                if(crit<enemy.luck):
                    dmg=random.randint(2, enemy.attack*2)
                    log_buffer.append(f"Enemy deals {dmg} damage to player. This is a crit!\n")
                else:
                    dmg=random.randint(1, enemy.attack)
                    log_buffer.append(f"Enemy deals {dmg} damage to player\n")
                player.hp -= dmg
                

    def check_ground_items_collisions(self, player):
        for item in self.ground_items[:]:
            if item.x == player.x and item.y == player.y:
                item.pickup(player)
                self.ground_items.remove(item)