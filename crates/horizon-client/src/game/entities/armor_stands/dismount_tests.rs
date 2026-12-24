//! `LivingEntity.stopRiding` for an armor stand (#28273). The positions are what vanilla 26.4.1 reads for the
//! same commands (`tools/command_exec_groups/stand_dismount.py`).
use horizon_core::geometry::Vec3;

fn assert_at(at: Vec3, expected: [f64; 3], what: &str) {
    let off = [at.x, at.y, at.z]
        .iter()
        .zip(expected)
        .map(|(a, b)| (a - b).abs())
        .fold(0.0, f64::max);
    assert!(off < 1.0e-9, "{what}: {at:?}, vanilla {expected:?}");
}

/// Seats a stand on `vehicle` at 8.5 200 8.5 above a stone floor, runs `leave`, and returns where it stands.
fn leaves(game: &mut crate::game::Game<'_>, vehicle: &str, leave: &str) -> Vec3 {
    for command in [
        "kill @e[type=!player]",
        "fill 0 199 0 15 199 15 stone",
        &format!("summon {vehicle} 8.5 200 8.5 {{NoAI:1b,Tags:[\"v\"]}}"),
        "summon armor_stand 4.5 200 8.5 {Tags:[\"s\"]}",
        "ride @e[tag=s,limit=1] mount @e[tag=v,limit=1]",
    ] {
        // Nothing to kill, or a floor that is there already, is no failure here.
        let ran = game.run_command(command);
        assert!(
            ran || command.starts_with("kill") || command.starts_with("fill"),
            "{command}"
        );
    }
    game.position_riders();
    assert!(game.run_command(leave), "{leave}");
    let stand = game
        .armor_stands
        .iter()
        .find(|stand| stand.position.y > 0.0)
        .unwrap();
    assert_eq!(stand.vehicle, None, "{vehicle}: {leave}");
    stand.position
}

#[test]
#[ignore = "daily"]
fn a_stand_gets_off_beside_its_vehicle() {
    let mut resources = None;
    let mut game = super::loaded_stand_game(&mut resources);
    assert!(game.run_command("difficulty easy"));
    let dismount = "ride @e[tag=s,limit=1] dismount";
    for (vehicle, expected) in [
        ("minecart", [8.5, 200.0, 7.5]),
        ("oak_boat", [8.5, 200.0, 9.722276800041072]),
        ("pig", [7.5, 200.0, 8.5]),
        ("horse", [7.551752812500126, 200.0, 8.5]),
        ("zombie", [8.5, 201.95000004768372, 8.5]),
        ("interaction", [8.5, 201.0, 8.5]),
    ] {
        let at = leaves(&mut game, vehicle, dismount);
        assert_at(at, expected, vehicle);
    }
}

#[test]
#[ignore = "daily"]
fn a_stand_leaves_a_removed_minecart_above_the_floor() {
    let mut resources = None;
    let mut game = super::loaded_stand_game(&mut resources);
    let at = leaves(&mut game, "minecart", "kill @e[tag=v,limit=1]");
    assert!(at.y >= 200.0, "the stand is in the floor: {at:?}");
}
