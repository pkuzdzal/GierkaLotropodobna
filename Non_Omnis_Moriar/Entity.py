import random


class Entity:
    def __init__(self, canvas, x, y, color, hp, luck, attack, tile_size=12, offset_y=50, name="Enemy"):
        self.x = int(x)
        self.y = int(y)
        self.color = color
        self.canvas = canvas
        self.hp = hp
        self.max_hp = hp
        self.name = name
        self.inventory = []
        self.luck = luck
        self.tile_size = tile_size
        self.offset_y = offset_y
        self.id = None
        self.attack = attack

        # rysujemy kwadrat tylko jak istnieje okno gry (w testach przekazujemy none)
        if self.canvas is not None:
            self.create_graphics()

    # przelicza pozycje z kratek na piksele
    def _pixels(self):
        px1 = self.x * self.tile_size + 1
        py1 = self.offset_y + self.y * self.tile_size + 1
        px2 = (self.x + 1) * self.tile_size - 1
        py2 = self.offset_y + (self.y + 1) * self.tile_size - 1
        return px1, py1, px2, py2

    def create_graphics(self):
        self.id = self.canvas.create_rectangle(*self._pixels(), fill=self.color, outline="")

    def move(self, dx, dy):
        self.x += int(dx)
        self.y += int(dy)
        if self.canvas is not None and self.id is not None:
            self.canvas.coords(self.id, *self._pixels())
        for item in self.inventory:
            if hasattr(item, "update_position"):
                item.update_position()

    def set_position(self, x, y):
        self.move(int(x) - self.x, int(y) - self.y)

    def add_item(self, item):
        self.inventory.append(item)

    def use_items(self, enemies, log_buffer):
        for item in self.inventory:
            if hasattr(item, "use"):
                item.use(enemies, log_buffer)

    # zwraca aktualne zycie
    def get_hp(self):
        return self.hp

    # sprawdza czy istota jeszcze zyje
    def is_alive(self):
        if self.hp > 0:
            return True
        else:
            return False

    # zadaje obrazenia i pilnuje zeby hp nie zeszlo ponizej zera
    def take_damage(self, amount):
        self.hp = self.hp - amount
        if self.hp < 0:
            self.hp = 0

    # leczy istote i pilnuje zeby nie przekroczyc maksymalnego hp
    def heal(self, amount):
        self.hp = self.hp + amount
        if self.hp > self.max_hp:
            self.hp = self.max_hp

# rzuca kostkami na podstawie zapisu np 2d4 lub samej liczby
    def roll_dice(self, dice_text):
        text = str(dice_text).lower().strip()

        # jak w tekscie jest literka d to dzielimy na ilosc rzutow i scianki
        if "d" in text:
            parts = text.split("d")
            count = int(parts[0])
            sides = int(parts[1])

            total = 0
            for _ in range(count):
                total += random.randint(1, sides)
            return total
        else:
            # jak ktos podal zwykla liczbe zamiast kostki to losujemy od 1 do tej liczby
            max_val = int(text)
            return random.randint(1, max_val)

    # rozpatruje pojedynczy atak tej istoty na cel
    def attack_target(self, target):
        if not self.is_alive() or not target.is_alive():
            return 0, False

        dmg = self.roll_dice(self.attack)

        # losujemy rzut k100 na trafienie krytyczne (przy krytyku rzucamy drugi raz i dodajemy)
        roll = random.randint(1, 100)
        if roll <= self.luck:
            dmg += self.roll_dice(self.attack)
            is_crit = True
        else:
            is_crit = False

        target.take_damage(dmg)
        return dmg, is_crit