"""Has the bot play many levels, along the shortest way and along each planned route.

    python -m tests.survey [seeds] [max level] [all]

With "all" it visits every platform of every level instead (slow).
"""
import sys
import time
from multiprocessing import Pool

from game.game_state import Mode
from tests.bot import play

args = [int(a) for a in sys.argv[1:] if a != "all"]
seeds, top = (args + [3, 12][len(args):])[:2]
tours = ["all"] if "all" in sys.argv else [None, 0, 1, 2]


def one_level(job):
    level, seed = job
    out = []
    for tour in tours:
        g, bot = play(level, seed, tour)
        ok = g.mode is Mode.LEVEL_COMPLETE and (tour != "all" or len(bot.visited) == len(g.level.platforms))
        text = f"{g.time:.0f}s" + (f" ({g.falls} falls)" if g.falls else "")
        if not ok:
            text += (f" STUCK(seed {seed} tour {tour}: {bot.here.kind}>{bot.next and bot.next.kind}, "
                     f"{len(g.level.platforms) - len(bot.visited)} unvisited)")
        out.append((ok, g.falls, bot.log, text, g.time))
    return level, seed, len(g.level.platforms), g.level.climb, out


if __name__ == "__main__":
    runs = bad = falls = 0
    reasons = {}
    start = time.time()
    with Pool() as pool:
        for level, seed, size, climb, out in pool.imap(one_level, [(n, s) for n in range(1, top + 1) for s in range(seeds)]):
            for ok, fell, log, _, _ in out:
                runs, bad, falls = runs + 1, bad + (not ok), falls + fell
                for why in log:
                    reasons[why] = reasons.get(why, 0) + 1
            print(f"L{level} seed {seed}: {size} platforms, climb {climb:.0f} m |", ", ".join(o[3] for o in out), flush=True)
    print(f"{runs} runs, {bad} unfinished, {falls} falls into the void, {time.time() - start:.0f}s")
    print("missed jumps:", dict(sorted(reasons.items(), key=lambda r: -r[1])))
