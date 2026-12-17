"""Static game data. Level and character names are the game's own; `internal` is the engine's name."""
BASE_ID = 1_390_000_000

CHARACTERS = ["Aragorn", "Legolas", "Gimli", "Gandalf", "Sam", "Frodo", "Pippin", "Merry", "Faramir"]

# (display name, engine level code). Helm's Deep is a single-character-agnostic level: one location.
LEVELS = [
    ("Helm's Deep", "hel01"),
    ("Paths of the Dead", "pat01"),
    ("King of the Dead", "pat02"),
    ("Southern Gate", "min02"),
    ("Pelennor Fields", "pel01"),
    ("The Black Gate", "bla01"),
    ("Road to Isengard", "ise01"),
    ("Minas Tirith Top of the Wall", "min00"),
    ("Minas Tirith Courtyard", "min04"),
    ("Escape from Osgiliath", "osg01"),
    ("Shelob's Lair", "she01"),
    ("Cirith Ungol", "cir00"),
    ("Crack of Doom", "cra01"),
]
# NOTE: the display-name <-> engine-code pairing is unconfirmed; verify in game before the client ships.
GOAL_LEVEL = "Crack of Doom"

# (item name, character indices, game upgrade id). Names and ids are the game's own;
# ids 0-7, 11 and 15 (basic moves, Devastating Attack, first ranged) are free from the start and not shuffled.
# Faramir uses Aragorn's list; the four hobbits share one. The shared ones (links, combos, Killing Zone, Rising Revenge) apply to all nine.
UPGRADES = [
    ('Orc Bane', [0, 1, 2, 3, 4, 5, 6, 7, 8], 8),
    ('Warrior Bane', [0, 1, 2, 3, 4, 5, 6, 7, 8], 9),
    ('Bane of Sauron', [0, 1, 2, 3, 4, 5, 6, 7, 8], 10),
    ('Orc Hewer', [0, 1, 2, 3, 4, 5, 6, 7, 8], 20),
    ('Final Judgment', [0, 1, 2, 3, 4, 5, 6, 7, 8], 21),
    ("Balrog's Gambit", [0, 1, 2, 3, 4, 5, 6, 7, 8], 22),
    ('Dark Deliverance', [0, 1, 2, 3, 4, 5, 6, 7, 8], 23),
    ('Shield Cleaver', [0, 1, 2, 3, 4, 5, 6, 7, 8], 24),
    ('Lightning Strike', [0, 1, 2, 3, 4, 5, 6, 7, 8], 25),
    ("Helm's Hammer", [0, 1, 2, 3, 4, 5, 6, 7, 8], 26),
    ('Swift Justice', [0, 1, 2, 3, 4, 5, 6, 7, 8], 27),
    ('Killing Zone', [0, 1, 2, 3, 4, 5, 6, 7, 8], 37),
    ('Rising Revenge', [0, 1, 2, 3, 4, 5, 6, 7, 8], 38),
    ('Ranger Fury (Aragorn & Faramir)', [0, 8], 12),
    ('Wilderness Rage (Aragorn & Faramir)', [0, 8], 13),
    ('Wrath of Numenor (Aragorn & Faramir)', [0, 8], 14),
    ('Dunedain Arrows (Aragorn & Faramir)', [0, 8], 16),
    ('Rivendell Arrows (Aragorn & Faramir)', [0, 8], 17),
    ('Mithril Arrows (Aragorn & Faramir)', [0, 8], 18),
    ('Gondorian Sword Master (Aragorn & Faramir)', [0, 8], 28),
    ('Kingmaker (Aragorn & Faramir)', [0, 8], 29),
    ('Strength of Stone (Aragorn & Faramir)', [0, 8], 31),
    ('Strength of Iron (Aragorn & Faramir)', [0, 8], 32),
    ('Strength of the Fellowship (Aragorn & Faramir)', [0, 8], 33),
    ('Strength of the Evenstar (Aragorn & Faramir)', [0, 8], 34),
    ('Sword Mastery of Kings (Aragorn & Faramir)', [0, 8], 36),
    ('Elven Fury (Legolas)', [1], 12),
    ("Elrond's Rage (Legolas)", [1], 13),
    ('Mirkwood Arrows (Legolas)', [1], 16),
    ('Lothlorien Arrows (Legolas)', [1], 17),
    ('Arrows of the Valar (Legolas)', [1], 18),
    ('Mithril Arrows (Legolas)', [1], 19),
    ('Light of Lothlorien (Legolas)', [1], 28),
    ("Galadriel's Gift (Legolas)", [1], 29),
    ('Strength of Stone (Legolas)', [1], 31),
    ('Strength of Iron (Legolas)', [1], 32),
    ('Strength of the Fellowship (Legolas)', [1], 33),
    ('Elven Bow Mastery (Legolas)', [1], 36),
    ('Dwarven Fury (Gimli)', [2], 12),
    ('Mountain Rage (Gimli)', [2], 13),
    ('Wrath of Moria (Gimli)', [2], 14),
    ('Erebor Axes (Gimli)', [2], 16),
    ('Moria Axes (Gimli)', [2], 17),
    ('Lonely Mountain Lore (Gimli)', [2], 28),
    ('Axe Mastery of Kings (Gimli)', [2], 29),
    ('Strength of Stone (Gimli)', [2], 31),
    ('Strength of Iron (Gimli)', [2], 32),
    ('Strength of the Fellowship (Gimli)', [2], 33),
    ('Strength of Gloin (Gimli)', [2], 34),
    ('Strength of Khazad-dum (Gimli)', [2], 35),
    ('Dwarven Axe Mastery (Gimli)', [2], 36),
    ('Fog of War (Gandalf)', [3], 12),
    ('Wrath of Anor (Gandalf)', [3], 13),
    ('Flame of Udun (Gandalf)', [3], 14),
    ('Light of the Pilgrim (Gandalf)', [3], 16),
    ('Light of the Forges (Gandalf)', [3], 17),
    ('Light of the Valar (Gandalf)', [3], 18),
    ("Wizard's Power (Gandalf)", [3], 28),
    ('Power of the Palantir (Gandalf)', [3], 29),
    ('Enchantment of the Havens (Gandalf)', [3], 30),
    ('Strength of Stone (Gandalf)', [3], 31),
    ('Strength of Iron (Gandalf)', [3], 32),
    ('Strength of the Fellowship (Gandalf)', [3], 33),
    ('Power of the Istari (Gandalf)', [3], 36),
    ('Poison Blade (Hobbits)', [4, 5, 6, 7], 12),
    ('Cloud of Shadow (Hobbits)', [4, 5, 6, 7], 13),
    ('Cloud of Rage (Hobbits)', [4, 5, 6, 7], 14),
    ('Poison Daggers (Hobbits)', [4, 5, 6, 7], 16),
    ('Morgul Daggers (Hobbits)', [4, 5, 6, 7], 17),
    ('Cloak of Haldir (Hobbits)', [4, 5, 6, 7], 28),
    ('Cloak of Celeborn (Hobbits)', [4, 5, 6, 7], 29),
    ('Cloak of Galadriel (Hobbits)', [4, 5, 6, 7], 30),
    ('Strength of Stone (Hobbits)', [4, 5, 6, 7], 31),
    ('Strength of Iron (Hobbits)', [4, 5, 6, 7], 32),
    ('Strength of the Fellowship (Hobbits)', [4, 5, 6, 7], 33),
    ('Halfling Strength (Hobbits)', [4, 5, 6, 7], 34),
    ('Baggins Strength (Hobbits)', [4, 5, 6, 7], 35),
    ('Strength of the Gaffer (Hobbits)', [4, 5, 6, 7], 36),
]


def upgrade_grants():
    """name -> (list of character indices, game upgrade id)"""
    return {name: (chars, gid) for name, chars, gid in UPGRADES}


def upgrade_items():
    """Return list of (item name, game id)."""
    return [(name, gid) for name, _, gid in UPGRADES]


def clear_locations():
    """Return list of (location name, level name, character or None)."""
    locs = []
    for lvl, _ in LEVELS:
        if lvl == "Helm's Deep":
            locs.append((f"{lvl} Clear", lvl, None))
        else:
            for ch in CHARACTERS:
                locs.append((f"{lvl} Clear ({ch})", lvl, ch))
    return locs
