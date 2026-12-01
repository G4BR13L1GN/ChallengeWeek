from utils import load_from_json, get_valid_option, save_to_json, dice_roll, slow_print, clear_terminal
from player import log_action, get_save_data
from economy import aquire
from combat import combat


def adventure() -> None:
    """
    Go on an adventure, chance to discover events.
    """

    save_data = load_from_json("save_data.json")

    player_data = get_save_data(save_data)
    player_attributes = player_data.get("PlayerAttributes")
    player_condition = player_data.get("PlayerCondition")
    player_progress = player_data.get("PlayerProgress")

    player_name = player_data.get("PlayerProfile").get("Name")

    stamina_cost = 10

    if player_condition["Health"] <= 0:
        slow_print(
            f"{player_name} doesn't have enough health to adventure, "
            f"{player_name} should rest!"
        )
        return

    if (player_condition["Stamina"] - stamina_cost) < 0:
        slow_print(
            f"{player_name} doesn't have enough stamina to adventure, "
            f"{player_name} should rest!"
        )
        return

    player_condition["Stamina"] -= stamina_cost

    event_found = player_attributes.get("Intelligence") > dice_roll(20)

    if event_found:
        clear_terminal()

    slow_print(f"{player_name} has used {stamina_cost} stamina points to adventure.")
    log_action(f"{player_name} adventured.")

    player_progress["DaysPassed"] += 0.5
    save_to_json(save_data, "save_data.json")

    if event_found:
        # Combat, other events that can happen here
        combat()
    else:
        slow_print(f"{player_name} encountered nothing.")
        print()


def mine() -> None:
    """
    Mine for ores.
    """

    save_data = load_from_json("save_data.json")
    game_data = load_from_json("game_data.json")

    player_data = get_save_data(save_data)
    player_attributes = player_data.get("PlayerAttributes")
    player_condition = player_data.get("PlayerCondition")

    player_name = player_data.get("PlayerProfile").get("Name")

    loot_data = game_data.get("LootData").get("Mine")

    stamina_cost = 10

    if (player_condition["Stamina"] - stamina_cost) < 0:
        slow_print(
            f"{player_name} doesn't have enough stamina to mine, "
            f"{player_name} should rest!"
        )
        return

    player_condition["Stamina"] -= stamina_cost

    slow_print(
        f"{player_name} has used {stamina_cost} stamina points to mine, "
        f"and now has {player_condition.get("Stamina")} stamina left."
    )

    mine_factor = player_attributes.get("Strength") / 10

    for item_name in loot_data.keys():
        aquire(
            item_name,
            loot_data[item_name].get("Spawn Chance") / mine_factor,
            loot_data[item_name].get("Max Spawn Amount"),
            game_data.get("ItemData").get(item_name).get("Price")
        )

    log_action(f"{player_name} mined.")

    player_data.get("PlayerProgress")["DaysPassed"] += 0.5

    save_to_json(save_data, "save_data.json")


def gather() -> None:
    """
    Gather for treasure.
    """

    save_data = load_from_json("save_data.json")
    game_data = load_from_json("game_data.json")

    player_data = get_save_data(save_data)
    player_attributes = player_data.get("PlayerAttributes")
    player_condition = player_data.get("PlayerCondition")

    player_name = player_data.get("PlayerProfile").get("Name")

    loot_data = game_data.get("LootData").get("Forest")

    stamina_cost = 10

    if (player_condition["Stamina"] - stamina_cost) < 0:
        slow_print(
            f"{player_name} doesn't have enough stamina to adventure, "
            f"{player_name} should rest!"
        )
        return

    player_condition["Stamina"] -= stamina_cost

    slow_print(
        f"{player_name} has used {stamina_cost} stamina points to gather, "
        f"and now has {player_condition.get("Stamina")} stamina left."
    )

    gather_factor = player_attributes.get("Dexterity") / 10

    for item_name in loot_data.keys():
        aquire(
            item_name=item_name,
            spawn_percentage=loot_data[item_name].get("Spawn Chance") / gather_factor,
            max_spawn_amount=loot_data[item_name].get("Max Spawn Amount"),
            item_price=game_data.get("ItemData").get(item_name).get("Price")
        )

    log_action(f"{player_name} gathered.")

    player_data.get("PlayerProgress")["DaysPassed"] += 0.5

    save_to_json(save_data, "save_data.json")


def rest(set_time: str = "", days_rested: int = -1) -> None:
    """
    Rest to restore stamina and HP.
    """

    save_data = load_from_json("save_data.json")

    player_data = get_save_data(save_data)
    player_condition = player_data.get("PlayerCondition")

    player_name = player_data.get("PlayerProfile").get("Name")

    current_health = player_condition.get("Health")
    max_health = player_condition.get("MaxHealth")

    current_stamina = player_condition.get("Stamina")
    max_stamina = player_condition.get("MaxStamina")

    action = set_time if set_time else get_valid_option(
        ("long", "short"),
        f"How long would {player_name} like to rest?"
    )

    regenerated_health = (max_health * 1) if action == "long" else (max_health * 0.25)
    regenerated_stamina = (max_stamina * 1) if action == "long" else (max_stamina * 0.5)

    if (current_health + regenerated_health) > max_health:
        regenerated_health = max_health - current_health

    if (current_stamina + regenerated_stamina) > max_stamina:
        regenerated_stamina = max_stamina - current_stamina

    current_health += regenerated_health
    current_stamina += regenerated_stamina

    slow_print(
        f"{player_name} regenerated {regenerated_health} health.\n"
        f"{player_name} now has {current_health} HP.\n"
        f"{player_name} regained {regenerated_stamina} stamina.\n"
        f"{player_name} now has {current_stamina} stamina.\n"
    )

    player_condition["Health"] = current_health
    player_condition["Stamina"] = current_stamina

    if days_rested == -1:
        days_rested = 1 if action == "long" else 0.5

    player_data.get("PlayerProgress")["DaysPassed"] += days_rested

    log_action(f"{player_name} rested for {days_rested} days.")

    save_to_json(save_data, "save_data.json")
