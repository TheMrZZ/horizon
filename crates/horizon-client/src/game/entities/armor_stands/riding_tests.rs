//! `Entity.rideTick` for an armor stand (#28274). The values are what vanilla 26.4.1 reads for the same commands
//! (`tools/command_exec_groups/stand_riding.py`).

#[test]
#[ignore = "daily"]
fn a_riding_stand_sits_at_the_carts_seat_and_keeps_one_tick_of_gravity() {
    let mut resources = None;
    let mut game = super::loaded_stand_game(&mut resources);
    for (own, motion) in [("", -0.0784000015258789), ("Marker:1b,", 0.0)] {
        for command in [
            "summon minecart 8.5 200 8.5 {NoGravity:1b,Tags:[\"v\"]}".to_owned(),
            format!("summon armor_stand 4.5 200 8.5 {{{own}Tags:[\"s\"]}}"),
            "ride @e[tag=s,limit=1] mount @e[tag=v,limit=1]".to_owned(),
        ] {
            assert!(game.run_command(&command), "{command}");
        }
        for _ in 0..3 {
            game.tick_armor_stands().unwrap();
            game.position_riders();
            game.position_saved_passengers();
        }
        let stand = game.armor_stands.iter().next().unwrap();
        assert_eq!(stand.position.y, 200.1875, "{own}");
        assert_eq!(stand.velocity.y, motion, "{own}");
        assert_eq!(stand.enchantment_fall_distance, 0.0, "{own}");
        assert!(game.run_command("kill @e[tag=s]"));
        assert!(game.run_command("kill @e[tag=v]"));
    }
}
