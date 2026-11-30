import math
import random


class DamageAura:
    def __init__(self, canvas, owner, radius=3, dps=3, name="Damage Aura"):
        self.canvas = canvas
        self.owner = owner
        self.radius = radius
        self.dps = dps
        self.name = name
        self.tile_ids=[]
        self.update_position()

    def _pixels(self):
        ts = self.owner.tile_size
        center_x = (self.owner.x + 0.5) * ts
        center_y = self.owner.offset_y + (self.owner.y + 0.5) * ts
        r_px = self.radius * ts
        return center_x - r_px, center_y - r_px, center_x + r_px, center_y + r_px

    def update_position(self):
        for tid in self.tile_ids:
            self.canvas.delete(tid)
        self.tile_ids.clear()

        #Można to sobie wobrazić, jako kwadrat +radius - radius, +1 bo gracz stoi na środku
        for dx in range(-self.radius, self.radius + 1):
            #lecimy dla każdej kolumy każdego wiersza
            for dy in range(-self.radius, self.radius + 1):
                
                # Pomijamy kratkę samego gracza
                if dx == 0 and dy == 0:
                    continue

                # Zaokrąglenie (odrzucamy rogi), to ucina rogi bo na skos jest dłużej niż w linii prostej (duh)
                if math.hypot(dx, dy) >= self.radius:
                    continue

                # 3. Wyliczamy docelową kratkę na mapie (tx, ty)
                tx = self.owner.x + dx
                ty = self.owner.y + dy

                # Sprawdzamy, czy kratka nie wychodzi poza planszę 50x50
                if not (0 <= tx < 50 and 0 <= ty < 50):
                    continue

                # 4. Przeliczamy kratkę (tx, ty) na piksele i rysujemy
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
        min_dmg = math.floor(max_dmg * self.owner.luck)

        for enemy in enemies[:]:
            #liczmy odległość w linii prostej do przeciwnika, w ten sam sposób jak w rysowaniu
            distance = math.hypot(enemy.x - self.owner.x, enemy.y - self.owner.y)
            # ucinamy rogi (żeby było okrągłe ładne pole jak w dnd(powiedzmy))
            if distance <= self.radius:
                dmg_now = random.randint(min_dmg, max_dmg)
                enemy.hp -= dmg_now

                if enemy.hp <= 0:
                    self.canvas.delete(enemy.id)
                    enemies.remove(enemy)

                log_buffer.append(f"Player deals {dmg_now} damage to enemy at {enemy.x}; {enemy.y}\n")


    def set_radius(self, new_radius):
        self.radius = new_radius
        self.update_position()