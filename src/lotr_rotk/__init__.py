from BaseClasses import Item, ItemClassification, Location, Region, Tutorial
from worlds.AutoWorld import WebWorld, World
from worlds.generic.Rules import set_rule

from .data import (BASE_ID, CHARACTERS, LEVELS, GOAL_LEVEL, clear_locations, upgrade_items)
from .options import RotkOptions
from worlds.LauncherComponents import Component, Type, components, launch


def run_client(*args: str) -> None:
    from .client import launch_client
    launch(launch_client, name="Return of the King Client", args=args)


components.append(Component("Return of the King Client", func=run_client,
                            game_name="Lord of the Rings Return of the King", component_type=Type.CLIENT))

LEVEL_NAMES = [n for n, _ in LEVELS]
UPGRADES = upgrade_items()
LOCATIONS = clear_locations()
FILLER = "Gold Coins"

ITEM_IDS = {}
for _name in CHARACTERS + LEVEL_NAMES + [u for u, _ in UPGRADES] + [FILLER]:
    ITEM_IDS[_name] = BASE_ID + len(ITEM_IDS)
LOCATION_IDS = {name: BASE_ID + i for i, (name, _, _) in enumerate(LOCATIONS)}


class RotkItem(Item):
    game = "Lord of the Rings Return of the King"


class RotkLocation(Location):
    game = "Lord of the Rings Return of the King"


class RotkWeb(WebWorld):
    tutorials = [Tutorial("Setup Guide", "Setup for Return of the King (PS2) with PCSX2.", "English",
                          "setup_en.md", "setup/en", ["jpw0060"])]


class RotkWorld(World):
    """The Lord of the Rings: The Return of the King (PS2). Clear levels with each character;
    characters, levels and upgrades are locked until another player sends them."""
    game = "Lord of the Rings Return of the King"
    web = RotkWeb()
    options_dataclass = RotkOptions
    options: RotkOptions
    item_name_to_id = ITEM_IDS
    location_name_to_id = LOCATION_IDS
    topology_present = False

    def generate_early(self) -> None:
        r = self.random
        self.start_char = CHARACTERS[self.options.starting_character.value]
        self.start_level = LEVEL_NAMES[self.options.starting_level.value]
        if self.start_level == "Helm's Deep":
            self.start_char = "Gandalf"   # Helm's Deep is Gandalf-only in the game
        names = [u for u, _ in UPGRADES]
        n_pool = round(len(names) * self.options.upgrade_percentage.value / 100)
        pool = set(r.sample(names, n_pool))
        # Fill must fit: characters + levels + upgrades <= locations
        room = len(LOCATIONS) - (len(CHARACTERS) - 1) - (len(LEVEL_NAMES) - 1)
        while len(pool) > room:
            pool.discard(r.choice(sorted(pool)))
        self.shuffled_upgrades = sorted(pool)
        self.free_upgrades = [n for n in names if n not in pool]

    def create_item(self, name: str) -> RotkItem:
        if name in CHARACTERS or name in LEVEL_NAMES:
            cls = ItemClassification.progression
        elif name == FILLER:
            cls = ItemClassification.filler
        else:
            cls = ItemClassification.useful
        return RotkItem(name, cls, ITEM_IDS[name], self.player)

    def create_regions(self) -> None:
        menu = Region("Menu", self.player, self.multiworld)
        self.multiworld.regions.append(menu)
        for name, level, char in LOCATIONS:
            loc = RotkLocation(self.player, name, LOCATION_IDS[name], menu)
            menu.locations.append(loc)
            if char is None:
                set_rule(loc, lambda s, l=level: s.has(l, self.player) and s.has("Gandalf", self.player))
            else:
                set_rule(loc, lambda s, l=level, c=char: s.has(l, self.player) and s.has(c, self.player))
        victory = RotkLocation(self.player, "Victory", None, menu)
        victory.place_locked_item(RotkItem("Victory", ItemClassification.progression, None, self.player))
        set_rule(victory, lambda s: s.has_all(LEVEL_NAMES, self.player) and s.has_any(CHARACTERS, self.player))
        menu.locations.append(victory)
        self.multiworld.completion_condition[self.player] = lambda s: s.has("Victory", self.player)

    def create_items(self) -> None:
        for n in (self.start_char, self.start_level):
            self.multiworld.push_precollected(self.create_item(n))
        for n in self.free_upgrades:
            self.multiworld.push_precollected(self.create_item(n))
        pool = [self.create_item(n) for n in CHARACTERS if n != self.start_char]
        pool += [self.create_item(n) for n in LEVEL_NAMES if n != self.start_level]
        pool += [self.create_item(n) for n in self.shuffled_upgrades]
        pool += [self.create_item(FILLER) for _ in range(len(LOCATIONS) - len(pool))]
        self.multiworld.itempool += pool

    def get_filler_item_name(self) -> str:
        return FILLER

    def fill_slot_data(self) -> dict:
        return {"start_character": self.start_char, "start_level": self.start_level,
                "free_upgrades": self.free_upgrades}
