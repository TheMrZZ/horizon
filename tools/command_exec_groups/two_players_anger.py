"""`two players anger`: a neutral mob both players hit, and what it does when its target is gone."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _two_players import arena, click, leave_arena, saved, summon, target, tick  # noqa: E402

GROUP = 'two players anger'

HEALTH = (',Health:1000.0f,attributes:[{id:"minecraft:movement_speed",base:0.0d},'
          '{id:"minecraft:max_health",base:1000.0d}]')
MOBS = {'zombified_piglin': (), 'enderman': (), 'wolf': ('angry_at',), 'iron_golem': ('angry_at',),
        'bee': ('angry_at',)}


def cases(cmd, setup):
    """`HurtByTargetGoal` keeps its target while it runs, so the second hitter gets no attention until the first
    is gone. `NeutralMob` keeps its anger by UUID: a player who leaves takes it with them."""
    ops = [{'op': 'second_join'}]
    seed = 28950
    for kind, paths in MOBS.items():
        for first, other in (('Player', 'Second'), ('Second', 'Player')):
            seed += 1

            def watch(number=seed, paths=paths):
                return [tick(20), target(number), *(saved(cmd, number, path) for path in paths)]

            ops += arena(setup, seed) + [summon(cmd, kind, seed, '8.0 210 8.5', HEALTH, still=False), tick(5)]
            ops += watch() + [click(first, seed), tick(5), *watch(), click(other, seed), tick(5), *watch()]
            ops += setup('/gamemode creative Second') + watch() + setup('/gamemode survival Second') + watch()
            ops += [click('Second', seed), *watch(), {'op': 'second_leave'}, *watch(), {'op': 'second_join'}]
            if kind != 'bee':  # it has stung by now
                ops += setup('/tp Second 10.5 210 8.5') + watch() + [click('Second', seed), *watch()]
                ops += setup('/kill Second') + watch() + [{'op': 'second_respawn'}]
    return ops + leave_arena(setup)
