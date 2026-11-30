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

    def update_position(self):
        for tid in self.tile_ids:
            self.canvas.delete(tid)
        self.tile_ids.clear()

        for dx in range(-self.radius, self.radius + 1):
            for dy in range(-self.radius, self.radius + 1):
                if dx == 0 and dy == 0:
                    continue

                if math.hypot(dx, dy) > self.radius:
                    continue

                tx = self.owner.x + dx
                ty = self.owner.y + dy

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

    def use(self, enemies, dt_sec, log_buffer):
        max_dmg = self.dps * dt_sec
        min_dmg = max_dmg * self.owner.luck

        for enemy in enemies[:]:
            distance = math.hypot(enemy.x - self.owner.x, enemy.y - self.owner.y)
            if distance <= self.radius:
                dmg_now = random.uniform(min_dmg, max_dmg)
                enemy.hp -= dmg_now

                if enemy.hp <= 0:
                    self.canvas.delete(enemy.id)
                    enemies.remove(enemy)

                log_buffer.append(f"Player deals {dmg_now:.3f} damage to enemy at {enemy.x}; {enemy.y}\n")

    def set_radius(self, new_radius):
        self.radius = new_radius
        self.update_position()
