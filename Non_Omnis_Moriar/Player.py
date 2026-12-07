from Entity import Entity


class Player(Entity):
    def __init__(self, canvas, x, y, hp=100, luck=15, attack="1d4", tile_size=12, offset_y=50, name="Player"):
        # wywolujemy konstruktor klasy bazowej entity
        super().__init__(
            canvas, x, y,
            color="blue",
            hp=hp,
            luck=luck,
            attack=attack,
            tile_size=tile_size,
            offset_y=offset_y,
            name=name
        )
        self.inventory = []
        self.potions = 0

    # nadpisujemy ruch zeby przesuwac tez grafike przedmiotow gracza (np aure)
    def move(self, dx, dy):
        super().move(dx, dy)
        for item in self.inventory:
            if hasattr(item, "update_position"):
                item.update_position()

    # dodaje przedmiot do ekwipunku gracza
    def add_item(self, item):
        self.inventory.append(item)

    # uzywa wszystkich przedmiotow z ekwipunku na liscie wrogow
    def use_items(self, enemies, log_buffer):
        for item in self.inventory:
            if hasattr(item, "use"):
                item.use(enemies, log_buffer)