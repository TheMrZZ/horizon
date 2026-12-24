"""`armor stand dismount`: where a vehicle lets an armor stand off (#28273)."""

GROUP = 'armor stand dismount'


def cases(cmd, setup):
    """`LivingEntity.dismountVehicle` for an armor stand: beside a minecart, a pig, a horse or a boat, on top of a
    vehicle with no search of its own, and at the nearest free position off a vehicle that is removed."""
    stand, vehicle = '@e[tag=sd_s,limit=1]', '@e[tag=sd_v,limit=1]'
    ops = setup('/fill 0 219 12 16 226 28 minecraft:air', '/fill 0 219 12 16 219 28 minecraft:stone')
    still = 'NoAI:1b,Silent:1b,PersistenceRequired:1b,'
    seats = (('minecart', ''), ('oak_boat', ''), ('pig', still), ('horse', still), ('zombie', still),
             ('armor_stand', ''), ('interaction', ''))
    for size in ('', 'Small:1b,'):
        for kind, nbt in seats:
            for leave in (f'/ride {stand} dismount', f'/kill {vehicle}'):
                if size and leave.startswith('/kill'):
                    continue
                ops += setup(f'/summon {kind} 8.5 220 20.5 {{{nbt}Tags:["sd_v"]}}',
                             f'/summon armor_stand 4.5 220 20.5 {{{size}Tags:["sd_s"]}}')
                ops += [cmd(f'/ride {stand} mount {vehicle}'), {'op': 'tick', 'n': 3}, cmd(leave),
                        # A killed vehicle keeps its passenger until it is gone: read where the stand lands.
                        *([] if leave.startswith('/kill') else [cmd(f'/data get entity {stand} Pos')]),
                        {'op': 'tick', 'n': 60},
                        cmd(f'/data get entity {stand} Pos'),
                        *setup('/kill @e[tag=sd_s]', '/kill @e[tag=sd_v]', '/kill @e[type=item]'),
                        {'op': 'tick', 'n': 25}]
    return ops + setup('/fill 0 219 12 16 219 28 minecraft:air')
