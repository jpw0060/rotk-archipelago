"""Return of the King (PS2, PAL SLES-52017) client. Reads level clears from PCSX2 over PINE
and sends them as checks. (Locking items in the game is a later step.)"""
from __future__ import annotations

import asyncio
import sys

import ModuleUpdate
ModuleUpdate.update()

import Utils
from CommonClient import CommonContext, ClientCommandProcessor, gui_enabled, logger, get_base_parser, server_loop
from NetUtils import ClientStatus

from .data import CHARACTERS, LEVELS, GOAL_LEVEL, upgrade_grants, clear_locations
from .pine import GAME_ID, Pine
from . import LOCATION_IDS, ITEM_IDS

GAME = "Lord of the Rings Return of the King"
PROFILE = 0x2F2390          # profile base (mode 0 = single player)
CHAR_REC = 0x244            # per-character records start
CHAR_STRIDE = 0x3C
LEVEL_MASK = (1 << len(LEVELS)) - 1   # bits 0..12 = level table index


GRANTS = upgrade_grants()
CLEARS = clear_locations()
ITEM_NAMES = {v: k for k, v in ITEM_IDS.items()}


LOCK_CHARS = 0x2F7E04       # masks read by the pnach hook (bit set = locked, 0 = open)
LOCK_LEVELS = 0x2F7E08


def apply_locks(pine: Pine, chars: list[str], levels: list[str]) -> None:
    # Bits above the 13 story levels stay open: the game refuses to start King of the Dead if they are locked.
    """Tell the game's character/level checks what has been received (needs the pnach patch)."""
    want_c = sum(1 << i for i, c in enumerate(CHARACTERS) if c not in chars)
    want_l = LEVEL_MASK & ~sum(1 << i for i, (n, _) in enumerate(LEVELS) if n in levels)
    cur = pine.read32_many([LOCK_CHARS, LOCK_LEVELS])
    if cur[0] != want_c:
        pine.write32(LOCK_CHARS, want_c)
    if cur[1] != want_l:
        pine.write32(LOCK_LEVELS, want_l)


def grant_upgrades(pine: Pine, received_names: set[str]) -> int:
    """Set the owned bit for every received upgrade, in all three profile copies. Returns bits written.
    Only touches a record whose first eight upgrades (always owned) are present, i.e. a loaded profile."""
    todo = []   # (addr, bit)
    for name in received_names:
        chars, gid = GRANTS[name]
        word = 2 + (gid >> 5)
        for c in chars:
            for m in range(3):
                base = PROFILE + m * BLOCK + CHAR_REC + c * CHAR_STRIDE
                todo.append((base, base + word * 4, 1 << (gid & 31)))
    if not todo:
        return 0
    cur = pine.read32_many([a for _, a, _ in todo] + [b + 8 for b in sorted({b for b, _, _ in todo})])
    guard = dict(zip(sorted({b for b, _, _ in todo}), cur[len(todo):]))
    written = 0
    for (base, addr, bit), val in zip(todo, cur):
        if (guard[base] & 0xFF) != 0xFF:
            continue                      # profile not loaded yet
        if not val & bit:
            pine.write32(addr, val | bit)
            written += 1
    return written


class RotkCommandProcessor(ClientCommandProcessor):
    def _cmd_unlocked(self):
        """List the characters and levels you have received (the rest are off limits)."""
        chars, levels = self.ctx.owned()
        self.output("Characters: " + (", ".join(chars) or "none"))
        self.output("Levels: " + (", ".join(levels) or "none"))

    def _cmd_game(self):
        """Show the PCSX2 connection state."""
        self.output(f"PCSX2: {'connected' if self.ctx.pine_ok else 'not connected'}")


class RotkContext(CommonContext):
    game = GAME
    items_handling = 0b111
    command_processor = RotkCommandProcessor

    def __init__(self, server_address, password):
        super().__init__(server_address, password)
        self.pine = Pine()
        self.pine_ok = False
        self.sent_ids: set[int] = set()
        self.goal_sent = False

    async def server_auth(self, password_requested: bool = False):
        if password_requested and not self.password:
            await super().server_auth(password_requested)
        await self.get_username()
        await self.send_connect()

    def owned(self):
        got = {ITEM_NAMES.get(i.item) for i in self.items_received}
        return ([c for c in CHARACTERS if c in got], [n for n, _ in LEVELS if n in got])

    def on_package(self, cmd: str, args: dict):
        if cmd == "Connected":
            self.sent_ids = set(self.checked_locations)
        elif cmd == "ReceivedItems":
            for item in args["items"]:
                logger.info("Received: " + self.item_names.lookup_in_game(item.item))


BLOCK = 0x988   # the profile holds 3 copies; clears show up in the live copies first


def read_clears(pine: Pine) -> list[int]:
    """Return the cleared-level bitmask for each character (9 values), OR-ed over the profile copies."""
    n = len(CHARACTERS)
    vals = pine.read32_many([PROFILE + m * BLOCK + CHAR_REC + c * CHAR_STRIDE
                             for m in range(3) for c in range(n)])
    return [vals[c] | vals[n + c] | vals[2 * n + c] for c in range(n)]


def clears_to_locations(masks: list[int]) -> tuple[set[str], bool]:
    names: set[str] = set()
    goal = False
    for c, mask in enumerate(masks):
        for bit, (level, _) in enumerate(LEVELS):
            if mask & (1 << bit):
                names.add(f"{level} Clear" if level == "Helm's Deep" else f"{level} Clear ({CHARACTERS[c]})")
                if level == GOAL_LEVEL:
                    goal = True
    return names, goal


async def game_watcher(ctx: RotkContext):
    last = None
    while not ctx.exit_event.is_set():
        await asyncio.sleep(1.0)
        if not ctx.server or not ctx.slot:
            continue
        try:
            if not ctx.pine_ok:
                if not ctx.pine.connect():
                    continue
                if ctx.pine.game_id() != GAME_ID:
                    logger.warning("PCSX2 is running a different game")
                    ctx.pine.close()
                    continue
                ctx.pine_ok = True
                logger.info("Connected to PCSX2")
            masks = read_clears(ctx.pine)
            if ctx.items_received:
                apply_locks(ctx.pine, *ctx.owned())
        except (OSError, ConnectionError):
            if ctx.pine_ok:
                logger.info("Lost connection to PCSX2")
            ctx.pine_ok = False
            ctx.pine.close()
            last = None
            continue
        if any(m & ~0x3FFFF for m in masks) or masks != last:   # sanity + require 2 identical reads
            last = masks
            continue
        names, goal = clears_to_locations(masks)
        ids = [LOCATION_IDS[n] for n in names if LOCATION_IDS[n] not in ctx.sent_ids]
        if ids:
            chars, levels = ctx.owned()
            for name, level, char in CLEARS:
                if LOCATION_IDS[name] in ids and (level not in levels or (char and char not in chars)):
                    logger.warning(f"{name}: you have not received "
                                   f"{level if level not in levels else char} yet (the check still counts).")
            ctx.sent_ids.update(ids)
            await ctx.send_msgs([{"cmd": "LocationChecks", "locations": ids}])
            logger.info("Sent %d check(s)" % len(ids))
        got = {ITEM_NAMES[i.item] for i in ctx.items_received if ITEM_NAMES.get(i.item) in GRANTS}
        try:
            n = grant_upgrades(ctx.pine, got)
        except (OSError, ConnectionError):
            n = 0
        if n:
            logger.info("Granted %d upgrade bit(s)" % n)
        if goal and not ctx.goal_sent and len(ctx.owned()[1]) == len(LEVELS):
            ctx.goal_sent = True
            await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])


def launch_client(*launch_args: str) -> None:
    async def main(args):
        ctx = RotkContext(args.connect, args.password)
        ctx.auth = args.name
        ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")
        if gui_enabled:
            ctx.run_gui()
        ctx.run_cli()
        watcher = asyncio.create_task(game_watcher(ctx), name="ROTK watcher")
        await ctx.exit_event.wait()
        ctx.server_address = None
        await watcher
        await ctx.shutdown()

    import colorama
    parser = get_base_parser(description="Return of the King client")
    parser.add_argument("--name", default=None, help="Slot name")
    args, _ = parser.parse_known_args(launch_args)
    colorama.init()
    asyncio.run(main(args))
    colorama.deinit()
