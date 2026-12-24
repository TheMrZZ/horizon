"""`ender pearl portals`: a pearl through a Nether portal, an End portal and out of the End (#11318)."""

GROUP = 'ender pearl portals'

# The offline UUID of the harness's player `Player`, in both games.
PLAYER = '[I;-1608632253,-450807400,-1786055591,-2146546415]'


def cases(cmd, setup):
    """`ThrownEnderpearl` goes through portals as any projectile does, with the projectiles' 2 ticks of cooldown, and
    takes its thrower to the level it lands in. `canTeleport` keeps it in the End until its owner, a player on the
    server, saw the credits; one with no owner leaves."""
    back = setup('/kill @e[type=!player]', '/execute in overworld run tp @s 4100.0 101 4094.5 0 0',
                 '/effect give @s instant_health 1 10 true')

    def ticks(n):
        return {'op': 'tick', 'n': n, 'pace_ms': 10}

    def reads(position=False):
        keys = ('Dimension', 'SelectedItem', 'Health') + (('Pos',) if position else ())
        return ([cmd(f'/data get entity @s {key}') for key in keys]
                + [cmd(f'/execute in {level} if entity @e[type=ender_pearl,x=0,y=0,z=0,distance=..30000]')
                   for level in ('overworld', 'the_nether', 'the_end')])

    ops = setup('/gamemode survival @s', '/gamerule fall_damage false', '/gamerule natural_health_regeneration false',
                '/forceload add 4080 4080 4112 4112', '/forceload add 0 0',
                '/execute in minecraft:the_nether run forceload add 496 496 528 528',
                '/execute in minecraft:the_end run forceload add 80 -20 120 20')
    ops += [{'op': 'wait_chunks', 'chunks': [[256, 256]]}, ticks(200)]
    ops += setup('/fill 4088 100 4088 4110 120 4110 air', '/fill 4092 100 4090 4108 100 4108 stone',
                 '/fill 4098 100 4100 4101 104 4100 obsidian',
                 '/fill 4099 101 4100 4100 103 4100 nether_portal[axis=x]')
    # One nobody threw: in the Nether, off its cooldown again.
    ops += setup('/kill @e[type=!player]') + [
        cmd('/summon ender_pearl 4100.0 101.2 4100.5 {NoGravity:1b,UUID:[I;1,2,3,86]}'), ticks(60),
        cmd('/execute in overworld if entity @e[type=ender_pearl,x=4096,y=100,z=4096,distance=..400]'),
        cmd('/execute in the_nether if entity @e[type=ender_pearl,x=512,y=100,z=512,distance=..400]'),
        cmd('/execute in the_nether run data get entity 00000001-0000-0002-0000-000300000056 PortalCooldown')]
    # One the player throws takes them to the Nether.
    ops += back + [ticks(40)] + setup('/item replace entity @s weapon.mainhand with ender_pearl 4') + [ticks(2)]
    ops += reads(True) + [{'op': 'use_item', 'sequence': 1, 'yaw': 0.0, 'pitch': 0.0}, ticks(80)] + reads()
    ops += [cmd('/execute at @s if entity @s[x=512,y=100,z=512,distance=..200]')]
    # Theirs through an End portal takes them to the End.
    ops += back + [ticks(40)] + setup('/setblock 4104 104 4104 end_portal')
    ops += [cmd(f'/summon ender_pearl 4104.5 105.5 4104.5 {{Owner:{PLAYER}}}'), ticks(80)] + reads(True)
    # Out of the End: theirs stays, as they never saw the credits, and one with no owner goes.
    ops += back + [ticks(40)] + setup('/execute in the_end run fill 98 160 -2 102 160 2 stone',
                                      '/execute in the_end run setblock 100 163 0 end_portal')
    ops += [cmd(f'/execute in the_end run summon ender_pearl 100.5 163.4 0.5 {{NoGravity:1b,Owner:{PLAYER}}}'),
            ticks(10)] + reads(True)
    ops += back + [cmd('/execute in the_end run summon ender_pearl 100.5 163.4 0.5 {NoGravity:1b,Tags:["lone"]}'),
                   ticks(10)]
    # A selector with no position looks in every level.
    ops += [cmd(f'/execute in {level} if entity @e[tag=lone,x=0,y=0,z=0,distance=..30000]')
            for level in ('the_end', 'overworld')]
    return ops + back + setup(
        '/clear @s', '/fill 4088 100 4088 4110 120 4110 air', '/execute in the_end run setblock 100 163 0 air',
        '/execute in the_end run fill 98 160 -2 102 160 2 air',
        '/forceload remove 4080 4080 4112 4112', '/forceload remove 0 0',
        '/execute in minecraft:the_nether run forceload remove 496 496 528 528',
        '/execute in minecraft:the_end run forceload remove 80 -20 120 20', '/gamemode creative @s',
        '/gamerule fall_damage true', '/gamerule natural_health_regeneration true', '/tp @s 8.5 230 8.5 0 0')
