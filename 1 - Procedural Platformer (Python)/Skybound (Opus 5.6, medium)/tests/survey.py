"""Has the bot play many levels: python -m tests.survey [seeds] [max level]"""
import sys
import time

from game.game_state import Mode
from tests.bot import play

seeds, top = (int(a) for a in (sys.argv[1:] + ["3", "12"][len(sys.argv) - 1:]))
bad = falls = 0
reasons = {}
start = time.time()
for level in range(1, top + 1):
    row = []
    for seed in range(seeds):
        g, bot = play(level, seed)
        falls += g.falls
        ok = g.mode is Mode.LEVEL_COMPLETE
        bad += not ok
        for why in bot.fall_log:
            reasons[why] = reasons.get(why, 0) + 1
        row.append(f"{g.time:4.0f}s/{g.level.par_time} f{g.falls}" + ("" if ok else
                   f" STUCK@{bot.index}/{len(g.level.path)}:{g.level.path[bot.index].kind}>{g.level.path[min(bot.index + 1, len(g.level.path) - 1)].kind}"))
    print(f"L{level:2} tries {g.level.attempts:3}", " | ".join(row), flush=True)
print(f"{seeds * top} levels, {bad} unfinished, {falls} falls, {time.time() - start:.0f}s")
print('falls by jump:', reasons)
