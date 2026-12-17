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

# Upgrades use the game's own ids (bit index in each character's record, words 2 and 3).
# ids 0-7 (speed, force, kick, parry, kill) and 15 (ranged 1) are owned from the start and not shuffled.
# Characters per upgrade type (indices into CHARACTERS); Faramir uses Aragorn's set, the four hobbits share one.
ARCHETYPE_CHARS = {"Aragorn": [0, 8], "Legolas": [1], "Gimli": [2], "Gandalf": [3], "Hobbit": [4, 5, 6, 7]}
# category -> list of (tier number, game id)
CATEGORIES = [
    ("Devastating", [(1, 11), (2, 12), (3, 13), (4, 14)]),
    ("Ranged", [(2, 16), (3, 17), (4, 18), (5, 19)]),
    ("Ability", [(1, 28), (2, 29), (3, 30)]),
    ("Health", [(1, 31), (2, 32), (3, 33), (4, 34), (5, 35)]),
    ("Damage", [(1, 36)]),
]
COMBO_IDS = {n: 19 + n for n in range(1, 9)}   # combo 1-8 = ids 20-27, granted to every character


def upgrade_grants():
    """name -> (list of character indices, game upgrade id)"""
    out = {}
    for arch, chars in ARCHETYPE_CHARS.items():
        for cat, tiers in CATEGORIES:
            for n, gid in tiers:
                out[f"{arch} {cat} {n}"] = (chars, gid)
    for n, gid in COMBO_IDS.items():
        out[f"Combo Upgrade {n}"] = (list(range(9)), gid)
    return out


def upgrade_items():
    """Return list of (item name, game id)."""
    return [(name, gid) for name, (_, gid) in upgrade_grants().items()]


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
