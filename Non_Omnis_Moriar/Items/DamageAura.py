import math
import random


class DamageAura:
    def __init__(self, canvas, owner, radius=3, dps=3, name="Damage Aura"):
        self.canvas = canvas
        self.owner = owner
        self.radius = radius
        self.dps = dps
        self.name = name
        self.tile_ids = []
        self.update_position()

    # rysuje niebieski obrys zasiegu aury wokol gracza
    def update_position(self):
        if self.canvas is None:
            return

        for tid in self.tile_ids:
            self.canvas.delete(tid)
        self.tile_ids.clear()

        for dx in range(-self.radius, self.radius + 1):
            for dy in range(-self.radius, self.radius + 1):
                # pomijamy kratke samego gracza
                if dx == 0 and dy == 0:
                    continue

                # ucinamy rogi zeby zasieg byl okragly
                if math.hypot(dx, dy) >= self.radius:
                    continue

                tx = self.owner.x + dx
                ty = self.owner.y + dy

                # sprawdzamy czy kratka miesci sie na planszy
                if not (0 <= tx < 50 and 0 <= ty < 50):
                    continue

                ts = self.owner.tile_size
                px1 = tx * ts
                py1 = self.owner.offset_y + ty * ts
                px2 = px1 + ts
                py2 = py1 + ts

                rect_id = self.canvas.create_rectangle(px1, py1, px2, py2, outline="cyan", width=1)
                self.canvas.tag_lower(rect_id, self.owner.id)
                self.tile_ids.append(rect_id)

# zadaje obrazenia wszystkim wrogom w zasiegu aury
    def use(self, enemies, log_buffer):
        for enemy in enemies[:]:
            distance = math.hypot(enemy.x - self.owner.x, enemy.y - self.owner.y)
            # sprawdzamczy miesci sie w ucietym kole
            if distance <= self.radius:
                # obrazenia samego przedmiotu plus rzut koscia z ataku gracza
                item_dmg = random.randint(1, self.dps)
                bonus_dmg = self.owner.roll_dice(self.owner.attack)
                dmg_now = item_dmg + bonus_dmg

                # sprawdzamy trafienie krytyczne
                roll = random.randint(1, 100)
                if roll <= self.owner.luck:
                    dmg_now += self.owner.roll_dice(self.owner.attack)
                    is_crit = True
                else:
                    is_crit = False

                enemy.take_damage(dmg_now)

                if not enemy.is_alive():
                    if self.canvas is not None:
                        self.canvas.delete(enemy.id)
                    enemies.remove(enemy)

                if is_crit:
                    log_buffer.append(f"Player deals {dmg_now} crit damage to enemy at {enemy.x}; {enemy.y}\n")
                else:
                    log_buffer.append(f"Player deals {dmg_now} damage to enemy at {enemy.x}; {enemy.y}\n")

    def set_radius(self, new_radius):
        self.radius = new_radius
        self.update_position()