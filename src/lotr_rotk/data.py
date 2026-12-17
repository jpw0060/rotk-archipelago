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

# Upgrade tables: the game defines these for five character types.
ARCHETYPES = {"Aragorn": "Ara", "Legolas": "Leg", "Gimli": "Gim", "Gandalf": "Gan", "Hobbit": "Hob"}
# category -> (display, tiers, engine suffix)
CATEGORIES = [("Health", 5, "Health"), ("Range", 5, "Range"), ("Devastating", 4, "Dev"),
              ("Ability", 3, "Ability"), ("Damage", 1, "Damage")]
COMBOS = 8  # shared combo upgrades


def upgrade_items():
    """Return list of (item name, engine name)."""
    out = []
    for arch, code in ARCHETYPES.items():
        for disp, tiers, suffix in CATEGORIES:
            for n in range(1, tiers + 1):
                out.append((f"{arch} {disp} {n}", f"upgrade{code}{suffix}{n}"))
    for n in range(1, COMBOS + 1):
        out.append((f"Combo Upgrade {n}", f"upgradeCombo{n}"))
    return out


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
