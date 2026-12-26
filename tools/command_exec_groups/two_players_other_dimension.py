"""`two players other dimension`: mobs keep the player they fight while another dimension ticks too."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _two_players import arena, click, leave_arena, look, summon, tick  # noqa: E402

GROUP = 'two players other dimension'

HEALTH = ('attributes:[{id:"minecraft:movement_speed",base:0.0d},{id:"minecraft:max_health",base:1000.0d}],'
          'Health:1000.0f')


def cases(cmd, setup):
    """A forced chunk keeps the Nether ticking. In the Overworld the farther player hits a mob, and nobody hits it
    again: `HurtByTargetGoal` and `NeutralMob` keep that one player, not the nearest."""
    nether = '/execute in minecraft:the_nether run forceload'
    ops = [{'op': 'second_join'}] + setup(f'{nether} add 0 0')
    for seed, (kind, hitter) in enumerate(((kind, hitter) for kind in ('zombified_piglin', 'wolf', 'iron_golem')
                                           for hitter in ('Player', 'Second')), 28931):
        # The other player stands nearer to the mob than who hits it.
        near, far = '9.0 210 6.5', '6.0 210 8.5'
        places = dict(player=far, second=near) if hitter == 'Player' else dict(player=near, second=far)
        ops += arena(setup, seed, **places)
        ops += [summon(cmd, kind, seed, '8.0 210 8.5', f',{HEALTH}', still=False), tick(5), click(hitter, seed)]
        for _ in range(4):
            ops += [tick(10), *look(cmd, seed, 'angry_at')]
    return ops + setup(f'{nether} remove 0 0') + leave_arena(setup)
