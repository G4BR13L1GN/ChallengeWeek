from utils import get_valid_option, save_to_json, get_save_data, typewriter


def reset_data(save_data):
    """
    Reset all player data.
    """

    player_data = get_save_data(save_data)

    player_progress = player_data.get("PlayerProgress")

    for part in (player_profile := player_data.get("PlayerProfile")).keys():
        player_profile[part] = ""

    for attribute in (player_attributes := player_data.get("PlayerAttributes")).keys():
        player_attributes[attribute] = 0

    for condition in (player_condition := player_data.get("PlayerCondition")).keys():
        player_condition[condition] = 0

    player_data.get("PlayerSkills").clear()

    player_data.get("PlayerInventory").clear()
    player_data.get("PlayerEquipment").clear()

    player_progress = player_data.get("PlayerProgress")
    for part in ("Experience", "MapZone", "DaysPassed"):
        player_progress[part] = 0

    player_progress["Level"] = 1

    player_progress["MapDimension"] = "Overworld"

    player_inventory = player_data.get("PlayerInventory")
    player_inventory["coins"] = {
        "Amount": 0,
        "Price": 1
    }

    save_to_json(save_data, "save_data.json")


def restart(save_data, game_data):
    """
    Restart characters, 1 or more.
    """

    player_data = save_data.get("PlayerData")

    restart_all = get_valid_option(
        ("current", "all"),
        "Do you want to restart current character or all?\n> "
    )

    if (
        get_valid_option(("y", "n"), "Do you really want to restart?\n> ") == "y" and
        get_valid_option(("y", "n"), "Are you sure?\n> ") == "y"
    ):
        if restart_all == "current":
            reset_data(save_data)
            character_setup(save_data, game_data)
        else:
            for char_id in range(1, 4):
                char_name = player_data.get(f"P0{char_id}").get("PlayerProfile").get("Name").lower()

                switch_character(save_data, char_name)

                reset_data(save_data)

            switch_character(save_data, "")
            character_setup(save_data, game_data)


def character_setup(save_data, game_data):
    """
    Set up character.
    """

    player_data = get_save_data(save_data)

    player_profile = player_data.get("PlayerProfile")
    player_attributes = player_data.get("PlayerAttributes")
    player_condition = player_data.get("PlayerCondition")
    player_skills = player_data.get("PlayerSkills")

    class_data = game_data.get("ClassData")

    player_name = ""

    while True:
        player_name = str(input("\nWhat is your characters name?\n> "))

        if len(player_name) < 2:
            typewriter("Name must be atleast 2 characters long.")
            continue

        break

    player_class = get_valid_option(
        (classes := class_data.keys()),
        f"\nWhat is your characters class?\n> "
    )

    player_profile["Class"] = player_class

    player_profile["Name"] = f"{player_name} the {player_class}"

    for attribute in ("Strength", "Dexterity", "Intelligence"):
        player_attributes[attribute] = class_data[player_class][attribute]

    for condition in ("Health", "Stamina"):
        player_condition[condition] = class_data[player_class][condition]

    for condition in ("MaxHealth", "MaxStamina"):
        player_condition[condition] = player_condition[condition[3:]]

    player_skills.extend(class_data[player_class]["Skills"])

    typewriter(
        f"\nWelcome {player_name} the {player_class}!\n"
        f"Your stats are:\n"
        f"Attributes: {", ".join([f"{key}: {value}" for key,
                                 value in player_attributes.items()])}\n"
        f"Condition: {", ".join([f"{key}: {value}" for key, value in list(
            player_condition.items())[::2]])}\n"
        f"Skills: {", ".join([skill.capitalize() for skill in player_skills])}"
    )

    save_to_json(save_data, "save_data.json")


def switch_character(save_data, char_name="NONE CHOSEN"):
    """
    Switch character to different one.
    """

    character_dicts = list(save_data.get("PlayerData").items())[1:]

    names_list = list(map(lambda name: name.lower(), list(
        [list(char[1].values())[0]["Name"] for char in character_dicts])))

    for name in names_list:
        if len(name) < 2:
            name_index = names_list.index(name)
            names_list[name_index] = f"p0{name_index + 1} (character save empty)"

    id_names = list(zip(("p01", "p02", "p03"), names_list))

    selected_name = char_name.lower() if char_name != "NONE CHOSEN" else get_valid_option(
        tuple([part[1].replace(" (character save empty)", "") for part in id_names]),
        f"What character would you like to switch to?\n> "
    )

    save_data["PlayerData"]["SelectedSave"] = next(
        (id for id, name in id_names if name == selected_name),
        next((id for id, name in id_names if id in name), "P01")).title()

    save_to_json(save_data, "save_data.json")


def status(save_data):
    """
    Get player status.
    """

    player_data = get_save_data(save_data)
    player_condition = player_data.get("PlayerCondition")
    player_progress = player_data.get("PlayerProgress")
    player_name = player_data.get("PlayerProfile").get("Name")

    typewriter(
        f"It is currently day {round(player_progress.get("DaysPassed"), 0)}.")

    typewriter(
        f"{player_name} currently has {player_condition.get("Health")} HP "
        f"and {player_condition.get("Stamina")} stamina."
    )

    typewriter(
        f"{player_name} currently has {player_progress.get("Experience")} XP points, "
        f"and is located in map zone {player_progress.get("MapZone")} "
        f"in the \"{player_progress.get("MapDimension")}.\""
    )


def check_for_level_up(save_data):
    """
    Check for level up, level up if able to.
    """

    player_data = get_save_data(save_data)
    player_progress = player_data.get("PlayerProgress")
    player_stats = player_data.get("PlayerAttributes")
    player_condition = player_data.get("PlayerCondition")

    while True:
        xp_needed = 100 * player_progress["Level"]

        if player_progress["Experience"] >= xp_needed:
            player_progress["Experience"] -= xp_needed
            player_progress["Level"] += 1

            player_condition["MaxHealth"] += 10

            player_stats["Strength"] += 1
            player_stats["Dexterity"] += 1
            player_stats["Intelligence"] += 1

            typewriter(f"Congratulations! You have leveled up to level {player_progress["Level"]}!")
        else:
            break

    save_to_json(save_data, "save_data.json")
