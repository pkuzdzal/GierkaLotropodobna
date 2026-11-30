class Wall:
    def __init__(self, canvas, x, y, tile_size=12, offset_y=50):
        self.canvas = canvas
        self.x = int(x)
        self.y = int(y)
        self.tile_size = tile_size
        self.offset_y = offset_y
        self.id = None
        self.create_graphics()

    def create_graphics(self):
        px1 = self.x * self.tile_size
        py1 = self.offset_y + self.y * self.tile_size
        px2 = px1 + self.tile_size
        py2 = py1 + self.tile_size
        self.id = self.canvas.create_rectangle(
            px1, py1, px2, py2,
            fill="#2b2b2b", outline="black", width=1
        )

    def remove(self):
        if self.id is not None:
            self.canvas.delete(self.id)
            self.id = None
