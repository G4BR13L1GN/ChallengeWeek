from utils import save_to_json, load_from_json, get_valid_option, slow_print


def get_save_data(save_data: dict | None = None) -> dict:
    """
    Return player data of the selected save.

    Pass loaded save_data so edits to results (SelectedSave) are saved with it.
    """

    if save_data == None:
        save_data = load_from_json("save_data.json")

    players_data = save_data.get("PlayerData")
    selected_id = players_data.get("SelectedSave", "P00")

    missing = object()

    player_data = players_data.get(selected_id, missing)

    if player_data == missing:
        slow_print("PLAYER NOT FOUND, QUITTING")
        quit()

    return player_data


def restart_characters() -> None:
    """
    Restart characters, 1 or more.
    """

    save_data = load_from_json("save_data.json")
    player_data = save_data.get("PlayerData")

    if get_valid_option(("Y", "N"), "Do you really want to restart?") == "N":
        return

    if get_valid_option(("Y", "N"), "Are you sure?") == "N":
        return

    restart_all = get_valid_option(
        ("current", "all"),
        "Do you want to restart current character or all?"
    )

    if restart_all == "current":
        reset_data(save_data)
        character_setup()
        return

    for char_id in range(1, 4):
        char_name = player_data.get(f"P0{char_id}").get("PlayerProfile").get("Name").lower()

        switch_character(char_name)
        reset_data(save_data)

    switch_character("")
    character_setup()


def reset_data(save_data: dict) -> None:
    """
    Reset all player data.

    Takes save_data as an input so since it gets called from restart_confirmation.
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
    for part in ("Experience", "DaysPassed"):
        player_progress[part] = 0

    player_progress["MapZone"] = 1
    player_progress["Level"] = 1

    player_progress["MapDimension"] = "Overworld"

    player_progress.get("CompletedEvents", []).clear()
    player_progress.get("ActiveQuests", []).clear()
    player_progress.get("CompletedQuests", []).clear()

    player_inventory = player_data.get("PlayerInventory")
    player_inventory["coins"] = {
        "Type": "Item",
        "Amount": 0,
        "Price": 1,
    }

    player_options = player_data.get("PlayerOptions")
    player_options["TypeWriterEffect"] = False

    with open("character_log.txt", "w", encoding="utf-8") as file:
        file.write("")

    save_to_json(save_data, "save_data.json")


def character_setup() -> None:
    """
    Set up new character.
    """

    save_data = load_from_json("save_data.json")
    game_data = load_from_json("game_data.json")

    player_data = get_save_data(save_data)

    player_profile = player_data.get("PlayerProfile")
    player_attributes = player_data.get("PlayerAttributes")
    player_condition = player_data.get("PlayerCondition")
    player_skills = player_data.get("PlayerSkills")

    class_data = game_data.get("ClassData")

    player_name = ""

    while True:
        player_name = str(input("What is your characters name?\n> "))

        print()

        if len(player_name) < 2:
            slow_print("Name must be atleast 2 characters long.")
            print()
            continue

        break

    player_class = get_valid_option(
        (class_data.keys()),
        f"What is your characters class?"
    )

    player_profile["Class"] = player_class

    player_profile["Name"] = player_name

    for attribute in ("Strength", "Dexterity", "Intelligence"):
        player_attributes[attribute] = class_data[player_class][attribute]

    for condition in ("Health", "Stamina"):
        player_condition[condition] = class_data[player_class][condition]

    for condition in ("MaxHealth", "MaxStamina"):
        player_condition[condition] = player_condition[condition[3:]]

    for skill_groups in class_data[player_class]["Skills"].items():
        group = skill_groups[0]
        skills = skill_groups[1]

        player_skills[group] = skills

    log_action(f"Set up character: {player_name}")

    slow_print(
        f"Welcome {player_name} the {player_class}!\n"
        f"Your stats are:\n"
        f"Attributes: {", ".join([f"{key}: {value}" for key,
                                 value in player_attributes.items()])}\n"
        f"Condition: {", ".join([f"{key}: {value}" for key, value in list(
            player_condition.items())[::2]])}\n"
        f"Skills: {", ".join([skill.capitalize() for skill in player_skills])}"
    )

    print()

    save_to_json(save_data, "save_data.json")


def switch_character(char_name: str = "NONE CHOSEN") -> None:
    """
    Switch to different character.
    """

    save_data = load_from_json("save_data.json")

    # Get character saves (P01, P02, P03)
    character_dicts = list(save_data.get("PlayerData").items())[1:]

    names_list = []
    for character in character_dicts:
        character_name = character[0][0]  # First 0 is "PlayerProfile", second 0 is "Name"
        names_list.append(character_name)

    # Set name to empty ID if character name less than 2 characters (invalid name, thus empty character)
    for name in names_list:
        if len(name) < 2:
            name_index = names_list.index(name)
            names_list[name_index] = f"p0{name_index + 1} (character save empty)"

    id_names = list(zip(("p01", "p02", "p03"), names_list))

    selected_name = char_name.lower() if char_name != "NONE CHOSEN" else get_valid_option(
        tuple([name.replace(" (character save empty)", "") for id, name in id_names]),
        f"What character would you like to switch to?"
    )

    # Set SelectedCharacter to character with selected_name, otherwise "P01"
    save_data["PlayerData"]["SelectedSave"] = next(
        (id for id, name in id_names if name == selected_name),
        next((id for id, name in id_names if id in name), "P01")
    ).title()

    save_to_json(save_data, "save_data.json")


def log_action(message: str) -> None:
    """
    Log action into character_log text file.
    """

    with open("character_log.txt", "a", encoding="utf-8") as file:
        file.write(f"{message}\n")


def status() -> None:
    """
    Get player status.
    """

    save_data = load_from_json("save_data.json")

    player_data = get_save_data(save_data)
    player_condition = player_data.get("PlayerCondition")
    player_progress = player_data.get("PlayerProgress")
    player_name = player_data.get("PlayerProfile").get("Name")

    slow_print(
        f"It is currently day {round(player_progress.get("DaysPassed"), 0)}.\n")

    slow_print(
        f"{player_name} currently has {player_condition.get("Health")} HP "
        f"and {player_condition.get("Stamina")} stamina.\n"
    )

    slow_print(
        f"{player_name} currently has {player_progress.get("Experience")} XP points, "
        f"and is located in map zone {player_progress.get("MapZone")} "
        f"in the \"{player_progress.get("MapDimension")}.\""
    )

    print()

    quests = player_progress.get("ActiveQuests")
    if len(quests) >= 1:
        slow_print("Quests:")

        for quest in quests:
            slow_print(f"- {quest}")

            print()


def check_for_level_up() -> None:
    """
    Check for level up, level up if able to.
    """

    save_data = load_from_json("save_data.json")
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

            slow_print(f"Congratulations! You have leveled up to level {player_progress["Level"]}!")

            print()

            log_action(f"{player_data.get("PlayerProfile").get("Name")} leveled up.")
        else:
            break

    save_to_json(save_data, "save_data.json")
