from dataclasses import dataclass
from Options import Choice, Range, PerGameCommonOptions
from .data import CHARACTERS, LEVELS


class StartingCharacter(Choice):
    """Which character you may play from the start. Defaults to a random one."""
    display_name = "Starting Character"
    option_aragorn = 0
    option_legolas = 1
    option_gimli = 2
    option_gandalf = 3
    option_sam = 4
    option_frodo = 5
    option_pippin = 6
    option_merry = 7
    option_faramir = 8
    default = "random"


class StartingLevel(Choice):
    """Which level is open from the start. Crack of Doom cannot be the starting level."""
    display_name = "Starting Level"
    option_helms_deep = 0
    option_paths_of_the_dead = 1
    option_king_of_the_dead = 2
    option_southern_gate = 3
    option_pelennor_fields = 4
    option_the_black_gate = 5
    option_road_to_isengard = 6
    option_minas_tirith_top_of_the_wall = 7
    option_minas_tirith_courtyard = 8
    option_escape_from_osgiliath = 9
    option_shelobs_lair = 10
    option_cirith_ungol = 11
    default = "random"


class UpgradePercentage(Range):
    """Percent of the upgrades that are shuffled into the multiworld (locked until received).
    Upgrades not in the pool are available from the start."""
    display_name = "Shuffled Upgrade Percentage"
    range_start = 0
    range_end = 100
    default = 60


@dataclass
class RotkOptions(PerGameCommonOptions):
    starting_character: StartingCharacter
    starting_level: StartingLevel
    upgrade_percentage: UpgradePercentage
