class HealingPotion:
    def __init__(self, canvas, x, y, heal=20, tile_size=12, offset_y=50, name="Medkit"):
        self.canvas = canvas
        self.x = int(x)
        self.y = int(y)
        self.heal = heal
        self.tile_size = tile_size
        self.offset_y = offset_y
        self.name = name
        self.id = None

        if self.canvas is not None:
            self.create_graphics()

    # przelicza pozycje na wspolrzedne kolka w pikselach
    def _pixels(self):
        px1 = self.x * self.tile_size + 2
        py1 = self.offset_y + self.y * self.tile_size + 2
        px2 = (self.x + 1) * self.tile_size - 2
        py2 = self.offset_y + (self.y + 1) * self.tile_size - 2
        return px1, py1, px2, py2

    def create_graphics(self):
        self.id = self.canvas.create_oval(*self._pixels(), fill="lime", outline="white")

    def set_position(self, x, y):
        self.x = int(x)
        self.y = int(y)
        if self.canvas is not None and self.id is not None:
            self.canvas.coords(self.id, *self._pixels())

    # leczy gracza i usuwa apteczke z planszy
    def pickup(self, player):
        player.potions += 1
        if self.canvas is not None and self.id is not None:
            self.canvas.delete(self.id)
            self.id = None