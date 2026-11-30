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
        self.create_graphics()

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
        if self.id is not None:
            self.canvas.coords(self.id, *self._pixels())
        for item in self.inventory:
            if hasattr(item, "update_position"):
                item.update_position()

    def set_position(self, x, y):
        self.move(int(x) - self.x, int(y) - self.y)

    def add_item(self, item):
        self.inventory.append(item)

    def use_items(self, enemies, log_buffer, dt_sec=1,):
        for item in self.inventory:
            if hasattr(item, "use"):
                item.use(enemies, dt_sec, log_buffer)