from utils import load_from_json, get_valid_option, save_to_json, dice_roll, slow_print, clear_terminal
from player import log_action, get_player_data
from economy import aquire, add_item
from combat import combat, death
import random


def adventure() -> None:
    """
    Go on an adventure, chance to discover events.
    """

    save_data = load_from_json("save_data.json")

    player_data = get_player_data(save_data)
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

        print()

        return

    if (player_condition["Stamina"] - stamina_cost) < 0:
        slow_print(
            f"{player_name} doesn't have enough stamina to adventure, "
            f"{player_name} should rest!"
        )

        print()

        return

    player_condition["Stamina"] -= stamina_cost

    event_found = dice_roll(20) <= 10 + \
        player_attributes.get("Intelligence") // 2

    if event_found:
        clear_terminal()

    slow_print(
        f"{player_name} has used {stamina_cost} stamina points to adventure.")
    log_action(f"{player_name} adventured.")

    player_progress["DaysPassed"] += 0.5
    save_to_json(save_data, "save_data.json")

    if event_found:
        if random.choice(("event", "fight")) == "fight":
            combat()
        else:
            run_event(pick_event(player_progress))

        slow_print(f"{player_name} has advanced to next map zone!")

        print()

        # The fight or event saved its own changes, so load them before advancing
        save_data = load_from_json("save_data.json")
        player_progress = get_player_data(save_data).get("PlayerProgress")

        player_progress["MapZone"] += 1

        player_progress["DaysPassed"] += 0.5

        zones = ("Overworld", "Caverns", "Sift")
        player_progress["MapDimension"] = zones[min(
            (player_progress.get("MapZone") - 1) // 6, len(zones) - 1)]

        log_action(
            f"{player_name} advanced to map zone {player_progress.get("MapZone")}, in the {player_progress.get("MapDimension")} dimension."
        )

        save_to_json(save_data, "save_data.json")
    else:
        slow_print(f"{player_name} encountered nothing.")

        print()


def mine() -> None:
    """
    Mine for ores.
    """

    save_data = load_from_json("save_data.json")
    game_data = load_from_json("game_data.json")

    player_data = get_player_data(save_data)
    player_attributes = player_data.get("PlayerAttributes")
    player_condition = player_data.get("PlayerCondition")

    player_name = player_data.get("PlayerProfile").get("Name")

    loot_data = game_data.get("LootData").get("Mine")
    item_data = game_data.get("ItemData")

    stamina_cost = 10

    if (player_condition["Stamina"] - stamina_cost) < 0:
        slow_print(
            f"{player_name} doesn't have enough stamina to mine, "
            f"{player_name} should rest!"
        )

        print()

        return

    player_condition["Stamina"] -= stamina_cost

    slow_print(
        f"{player_name} has used {stamina_cost} stamina points to mine, "
        f"and now has {player_condition.get("Stamina")} stamina left."
    )

    print()

    tool_speed = max(
        [item_data.get(name, {}).get("MineSpeedIncrease", 1)
         for name in player_data.get("PlayerEquipment")],
        default=1
    )

    mine_factor = (0.5 + player_attributes.get("Strength") / 20) * tool_speed

    for item_name in loot_data.keys():
        aquire(
            item_name,
            min(100, loot_data[item_name].get("Spawn Chance") * mine_factor),
            loot_data[item_name].get(
                "Max Spawn Amount") + int((tool_speed - 1) * 2),
            save_data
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

    player_data = get_player_data(save_data)
    player_attributes = player_data.get("PlayerAttributes")
    player_condition = player_data.get("PlayerCondition")

    player_name = player_data.get("PlayerProfile").get("Name")

    loot_data = game_data.get("LootData").get("Forest")
    item_data = game_data.get("ItemData")

    stamina_cost = 10

    if (player_condition["Stamina"] - stamina_cost) < 0:
        slow_print(
            f"{player_name} doesn't have enough stamina to adventure, "
            f"{player_name} should rest!"
        )

        print()

        return

    player_condition["Stamina"] -= stamina_cost

    slow_print(
        f"{player_name} has used {stamina_cost} stamina points to gather, "
        f"and now has {player_condition.get("Stamina")} stamina left."
    )

    print()

    tool_speed = max(
        [item_data.get(name, {}).get("GatherSpeedIncrease", 1)
         for name in player_data.get("PlayerEquipment")],
        default=1
    )

    gather_factor = (
        0.5 + player_attributes.get("Dexterity") / 20) * tool_speed

    for item_name in loot_data.keys():
        aquire(
            item_name=item_name,
            spawn_percentage=min(100, loot_data[item_name].get(
                "Spawn Chance") * gather_factor),
            max_spawn_amount=loot_data[item_name].get(
                "Max Spawn Amount") + int((tool_speed - 1) * 2),
            save_data=save_data
        )

    log_action(f"{player_name} gathered.")

    player_data.get("PlayerProgress")["DaysPassed"] += 0.5

    save_to_json(save_data, "save_data.json")


def rest(set_time: str = "", days_rested: int = -1) -> None:
    """
    Rest to restore stamina and HP.
    """

    save_data = load_from_json("save_data.json")

    player_data = get_player_data(save_data)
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

    regenerated_health = (
        max_health * 1) if action == "long" else (max_health * 0.25)
    regenerated_stamina = (
        max_stamina * 1) if action == "long" else (max_stamina * 0.5)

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
        f"{player_name} now has {current_stamina} stamina."
    )

    print()

    player_condition["Health"] = current_health
    player_condition["Stamina"] = current_stamina

    if days_rested == -1:
        days_rested = 1 if action == "long" else 0.5

    player_data.get("PlayerProgress")["DaysPassed"] += days_rested

    log_action(f"{player_name} rested for {days_rested} days.")

    save_to_json(save_data, "save_data.json")


def game_tutorial() -> None:
    slow_print("Welcome to the greatest game of all time.\n"
               "There are multiple classes: Barbarian, Cleric, Bard, and etc.\n"
               "After picking your class and character name, you can use the following options: Adventure, Crafting, Tavern, Manage equipment, Manage vault, Status, Mine, Gather, Shop, Rest, Switch, Options, and Restart.\n"
               "With Adventure, you can either find an enemy or get a random event, and there's also a chance that you get combat. After combat, you advance to the next zone, and there's a total of 6 zones per map, and we have 3 total maps.\n"
               "Mine gives you resources like gold, diamonds, and etc. How much you get depends on the strength stat. What you can do with the resources is sell them for coins in the shop or use them for crafting.\n"
               "Gather is basically the same as mine, but instead, you get stuff you would get from looting, like trees, instead of hitting rocks.\n"
               "Crafting ties right into the mine and gather options. You can craft stuff like armor, weapons, and potions with the resources you got from the mine and gather.\n"
               "Shop lets you buy stuff like new armor, potions for healing, and swords, and also sell items you have collected.\n"
               "Tavern lets you talk to NPCs and get quests from them, and also finish quests you have started.\n"
               "Manage equipment lets you equip and unequip stuff like armor and weapons.\n"
               "Manage vault lets you store coins and transfer them to ur other save files.\n"
               "Status lets you see your stats and skills, and also your health and stamina.\n"
               "The rest option gives you back energy, which you need to do all actions, and also heals you back your health. There's long rest and short resting.\n"
               "Switch lets you create multiple save files and switch between them whenever you want.\n"
               "Restart deletes a save file.")

    print()


def apply_outcome(outcome, event_name, save_data, game_data, player_data):
    """
    Do what one event outcome says. Returns True if a fight should start.
    """

    inventory = player_data.get("PlayerInventory")
    condition = player_data.get("PlayerCondition")
    attributes = player_data.get("PlayerAttributes")

    if "text" in outcome:
        slow_print(outcome["text"])

    # Pick one outcome at random
    if "random" in outcome:
        return apply_outcome(random.choice(outcome["random"]), event_name, save_data, game_data, player_data)

    # Dice check against an attribute
    if "check" in outcome:
        passed = dice_roll(20) < attributes[outcome["check"]]
        branch = outcome["win"] if passed else outcome["lose"]
        return apply_outcome(branch, event_name, save_data, game_data, player_data)

    # Rewards (add_item prints the message and saves)
    rewards = dict(outcome.get("items", {}))

    if "coins" in outcome:
        rewards["coins"] = outcome["coins"]

    for item, (low, high) in rewards.items():
        add_item(item, random.randint(low, high), save_data)

    # Losses
    if "lose_coins" in outcome:
        stolen = min(inventory["coins"]["Amount"],
                     random.randint(*outcome["lose_coins"]))
        inventory["coins"]["Amount"] -= stolen

    condition["Health"] = max(
        0, min(condition["MaxHealth"], condition["Health"] + outcome.get("health", 0)))
    condition["Stamina"] = max(0, min(
        condition["MaxStamina"], condition["Stamina"] + outcome.get("stamina", 0)))

    if "attribute" in outcome:
        attribute = random.choice(("Strength", "Dexterity", "Intelligence"))
        attributes[attribute] = max(
            1, attributes[attribute] + outcome["attribute"])

    # events are remembered so they never come up again
    if outcome.get("once"):
        player_data.get("PlayerProgress").setdefault(
            "CompletedEvents", []).append(event_name)

    return outcome.get("combat", False)


def pick_event(player_progress):
    """
    Pick 1 random event from the current map, skipping one-time events already done.
    """

    game_data = load_from_json("game_data.json")
    events = game_data.get("EventData").get(
        player_progress.get("MapDimension"))
    completed = player_progress.get("CompletedEvents", [])

    pool = [name for name in events if name not in completed]

    return random.choice(pool)


def run_event(event_name):
    save_data = load_from_json("save_data.json")
    game_data = load_from_json("game_data.json")
    player_data = get_player_data(save_data)

    map_dimension = player_data.get("PlayerProgress").get("MapDimension")
    event = game_data.get("EventData").get(map_dimension).get(event_name)

    fight = apply_outcome(event, event_name, save_data, game_data, player_data)

    log_action(
        f"{player_data.get('PlayerProfile').get('Name')} had the {event_name} event.")
    save_to_json(save_data, "save_data.json")

    # Save first, because death() and combat() load their own copy of the save
    if player_data.get("PlayerCondition").get("Health") <= 0:
        death()
    elif fight:
        combat()
    else:
        print()
