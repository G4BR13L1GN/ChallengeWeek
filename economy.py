import random
from utils import save_to_json, load_from_json, get_valid_option, save_to_json, slow_print
from player import get_player_data, log_action


def add_item(item_name: str, amount: int, save_data: dict | None = None, message: bool = True):
    """
    Add item to players inventory.
    """

    if save_data == None:
        save_data = load_from_json("save_data.json")

    game_data = load_from_json("game_data.json")

    player_data = get_player_data(save_data)
    player_inventory = player_data.get("PlayerInventory")

    item_data = game_data.get("ItemData")

    item_price = item_data.get(item_name).get("Price")
    item_type = item_data.get(item_name).get("Type")

    player_inventory[item_name] = {
        "Amount": player_inventory.get(item_name, {}).get("Amount", 0) + amount,
        "Price": item_price,
        "Type": item_type
    }

    if item_type in ("Weapon", "Armour", "Tool"):
        slow_print(f"Item added to inventory, but you still have to equip it!")

        print()

    if message:
        slow_print(
            f"{player_data.get("PlayerProfile").get("Name")} "
            f"got {amount} {item_name}{"s" if item_name != "coins" and amount > 1 else ""}!"
        )

    log_action(f"{item_name.title()} added to inventory.")

    save_to_json(save_data, "save_data.json")

    if save_data:
        return save_data


def aquire(item_name: str, spawn_percentage: int = 20, max_spawn_amount: int = 5, save_data: dict | None = None) -> None:
    """
    Aquire item from gathering action (mine or gather).
    """

    if random.uniform(0, 100 / spawn_percentage) <= 1:
        spawn_amount = random.randint(1, max_spawn_amount)

        add_item(item_name, spawn_amount, save_data)


def buy() -> None:
    """
    Buy item from shop.
    """

    save_data = load_from_json("save_data.json")
    game_data = load_from_json("game_data.json")

    player_data = get_player_data(save_data)
    player_inventory = player_data.get("PlayerInventory")

    player_name = player_data.get("PlayerProfile").get("Name")

    shop_data = game_data.get("ShopData")
    item_data = game_data.get("ItemData")

    item_name = get_valid_option(
        shop_data,
        f"What item would {player_name} like to browse?",
        headers={
            0: "Potions",
            4: "Materials",
            10: "Swords",
            16: "Daggers",
            22: "Axes",
            28: "Bows",
            34: "Staffs",
            40: "Special Weapons",
            45: "Armour",
            53: "Pickaxes",
            59: "Sickles"
        }
    )

    item_price = item_data.get(item_name).get("Price")

    slow_print(f"Each {item_name} costs {item_price} coins.")

    print()

    max_buy_amount = player_inventory.get("coins").get("Amount") // item_price

    if max_buy_amount < 1:
        slow_print(f"{player_name} doesn't have enough coin.")

        print()

        return

    buy_amount = get_valid_option(
        range(1, max_buy_amount + 1),
        f"How much of {item_name} would you like to buy?"
    )

    buy_confirmation = get_valid_option(
        ("Y", "N"),
        f"Would {player_name} like to buy the {item_name}{"s" if buy_amount > 1 else ""}?"
    )

    if buy_confirmation == "Y":
        save_data = add_item(item_name, buy_amount, save_data, False)
        player_inventory["coins"]["Amount"] -= item_price * buy_amount

        slow_print(
            f"{player_name} bought {buy_amount} "
            f"{item_name}{"s" if buy_amount > 1 else ""} "
            f"for {buy_amount * item_price} coins!"
        )

        print()

    elif buy_confirmation == "N":
        return

    save_to_json(save_data, "save_data.json")


def sell() -> None:
    """
    Sell item to shop.
    """

    save_data = load_from_json("save_data.json")

    player_data = get_player_data(save_data)
    player_inventory = player_data.get("PlayerInventory")

    player_name = player_data.get("PlayerProfile").get("Name")

    if len(player_inventory.keys()) > 1:
        item = get_valid_option(
            list(player_inventory.keys())[1:],
            f"What item would {player_name} like to sell?"
        )
    else:
        slow_print(f"{player_name} has nothing to sell!")

        print()

        return

    item_price = player_inventory.get(item).get("Price") * 0.8

    slow_print(
        f"Each {item} sells for "
        f"{item_price} coins."
    )

    max_sell_amount = player_inventory.get(item).get("Amount")

    sell_amount = get_valid_option(
        range(1, max_sell_amount + 1),
        f"How much of {item} would you like to sell?"
    )

    sell_confirmation = get_valid_option(
        ("Y", "N"),
        f"Would {player_name} like to sell the {item}{"s" if sell_amount > 1 else ""}?"
    )

    if sell_confirmation == "Y":
        if player_inventory.get(item).get("Amount") > 0:
            sell_total = int(item_price * sell_amount)
            save_data = add_item("coins", sell_total, save_data, False)
            player_inventory[item]["Amount"] -= sell_amount

            slow_print(
                f"{player_name} sold {sell_amount} "
                f"{item}{"s" if sell_amount > 1 else ""} "
                f"for {sell_total} coins!"
            )

            if player_inventory[item].get("Amount") <= 0:
                player_inventory.pop(item)
        else:
            slow_print(f"{player_name} doesn't have enough {item}.")

        print()

    elif sell_confirmation == "N":
        return

    save_to_json(save_data, "save_data.json")


def shop():
    """
    Choose shop action (buy, sell, leave).
    """

    player_data = get_player_data()

    action = get_valid_option(
        ("buy", "sell", "leave"),
        f"What would {player_data.get("PlayerProfile").get("Name")} "
        f"like to do in the shop?"
    )

    match action:
        case "buy":
            buy()
        case "sell":
            sell()
        case "leave":
            return

    player_data.get("PlayerProgress")["DaysPassed"] += 0.5


def crafting() -> None:
    """
    Craft item.
    """

    save_data = load_from_json("save_data.json")
    game_data = load_from_json("game_data.json")

    player_data = get_player_data(save_data)
    player_name = player_data.get("PlayerProfile").get("Name")
    player_inventory = player_data.get("PlayerInventory")

    item_data = game_data.get("ItemData")

    craftable_items = tuple(key for key, value in item_data.items() if value.get("Recipe", {}) != {})

    item_to_craft = item_data.get(get_valid_option(
        craftable_items,
        f"What item would {player_name} like to craft?"
    ))

    item_name = list(item_to_craft.values())[0].lower()

    recipe = item_to_craft.get("Recipe")

    slow_print(
        f"To craft the {item_name} you will need:\n"
        f"{"\n".join([f"{value}x {key}" for key, value in recipe.items()])}"
    )

    materials_list = []

    for key, value in recipe.items():
        if key in player_inventory.keys():
            material_amount = player_inventory.get(key).get("Amount")
            if material_amount < value:
                slow_print(f"{player_name} does not have enough {key}!")

                print()

                return

            materials_list.append(material_amount // value)
        else:
            slow_print(f"{player_name} does not have any {key}!")

            print()

            return

    max_craft_amount = min(materials_list)

    craft_amount = get_valid_option(
        range(1, max_craft_amount + 1),
        f"How much of {item_name} would you like to craft?"
    )

    craft_confirmation = get_valid_option(
        ("Y", "N"),
        f"Would {player_name} like to craft the {item_name}{"s" if craft_amount > 1 else ""}?"
    )

    if craft_confirmation == "Y":
        for key, value in recipe.items():
            player_inventory[key]["Amount"] -= value * craft_amount

            if player_inventory[key].get("Amount") <= 0:
                player_inventory.pop(key)

        save_data = add_item(item_name, craft_amount, save_data, False)
        slow_print(f"{item_name} crafted!")

        print()

    elif craft_confirmation == "N":
        return

    save_to_json(save_data, "save_data.json")


def equip_item(item_name: str, save_data: dict | None = None):
    """
    Equip item, add it to PlayerEquipment.
    """

    if save_data == None:
        save_data = load_from_json("save_data.json")

    game_data = load_from_json("game_data.json")

    player_data = get_player_data(save_data)
    player_equipment = player_data.get("PlayerEquipment")

    item_data = game_data.get("ItemData")

    item_type = item_data.get(item_name).get("Type")

    if item_type not in ("Weapon", "Armour", "Tool"):
        return

    # Remove other items with same type
    for existing_item_name, existing_item_value in list(player_equipment.items()):
        if existing_item_value.get("Type") == item_type:
            # Check what kind of tool it is (for mining or for gathering)
            if item_type == "Tool":
                existing_kind, new_kind = (
                    "MineSpeedIncrease" if "MineSpeedIncrease" in item_data.get(name) else "GatherSpeedIncrease"
                    for name in (existing_item_name, item_name)
                )

                if existing_kind != new_kind:
                    continue

            del player_equipment[existing_item_name]

    player_equipment[item_name] = {
        "Type": item_type
    }

    if item_type == "Weapon":
        player_equipment[item_name]["DamageScaling"] = item_data.get(
            item_name).get("DamageScaling")

    elif item_type == "Armour":
        player_equipment[item_name]["DamageNegation"] = item_data.get(
            item_name).get("DamageNegation")

    save_to_json(save_data, "save_data.json")

    if save_data:
        return save_data


def manage_equipment():
    """
    Select which equipment (Weapons, Armour, Tools) you want to use.
    """

    save_data = load_from_json("save_data.json")

    player_data = get_player_data(save_data)
    player_inventory = player_data.get("PlayerInventory")

    valid_equipment = {
        item_name: item_details
        for item_name, item_details in player_inventory.items()
        if item_details.get("Type") in ("Weapon", "Armour", "Tool")
    }

    while True:
        action = get_valid_option(
            ("weapons", "armour", "tools", "leave"),
            "How would you like to manage your equipment?"
        )

        if action == "leave":
            return

        action = action.title().rstrip("s")  # "weapons" -> "Weapon"

        valid_items = []

        for item_name, item_details in valid_equipment.items():
            if item_details.get("Type") == action:
                valid_items.append(item_name)

        if len(valid_items) < 1:
            slow_print(f"You do not have any {action.lower()}!")
            print()

            continue

        item_to_equip = get_valid_option(
            valid_items,
            f"Which {action.lower()} would you like to equip?"
        )

        save_data = equip_item(item_to_equip, save_data)

        save_to_json(save_data, "save_data.json")


def manage_vault():
    """
    Deposit or collect items from vault, shared between all characters.
    """

    save_data = load_from_json("save_data.json")
    game_data = load_from_json("game_data.json")

    player_data = get_player_data(save_data)

    player_inventory = player_data.get("PlayerInventory")

    vault_inventory = save_data.get("VaultInventory")
    item_data = game_data.get("ItemData")

    while True:
        action = get_valid_option(
            ("deposit", "withdraw", "leave"),
            "What would you like to do in the vault?"
        )

        if action == "leave":
            return

        if action == "deposit":
            valid_items = []

            for item_name in player_inventory.keys():
                valid_items.append(item_name)

            item_to_transfer = get_valid_option(
                valid_items,
                f"Which item would you like to transfer?\n"
            )

            max_amount = player_inventory.get(item_to_transfer).get("Amount")

            if max_amount < 1:
                print(f"You do not have any {item_to_transfer}!")
                print()
                continue

            transfer_amount = get_valid_option(
                range(1, max_amount + 1),
                f"How many {item_to_transfer}s would you like to deposit?"
            )

            item_price = item_data.get(item_to_transfer).get("Price")
            item_type = item_data.get(item_to_transfer).get("Type")

            # Deposit to vault
            vault_inventory[item_to_transfer] = {
                "Amount": vault_inventory.get(item_to_transfer, {}).get("Amount", 0) + transfer_amount,
                "Price": item_price,
                "Type": item_type
            }

            # Withdraw from inventory
            player_inventory[item_to_transfer]["Amount"] -= transfer_amount

            if player_inventory[item_to_transfer].get("Amount") <= 0:
                player_inventory.pop(item_to_transfer)

        elif action == "withdraw":
            valid_items = []

            for item_name in vault_inventory.keys():
                valid_items.append(item_name)

            if not valid_items:
                slow_print("The vault is empty!\n")
                continue

            item_to_transfer = get_valid_option(
                valid_items,
                f"Which item would you like to transfer?"
            )

            max_amount = vault_inventory.get(item_to_transfer).get("Amount")

            transfer_amount = get_valid_option(
                range(1, max_amount + 1),
                f"How many {item_to_transfer}s would you like to withdraw?"
            )

            item_price = item_data.get(item_to_transfer).get("Price")
            item_type = item_data.get(item_to_transfer).get("Type")

            # Deposit to inventory
            player_inventory[item_to_transfer] = {
                "Amount": player_inventory.get(item_to_transfer, {}).get("Amount", 0) + transfer_amount,
                "Price": item_price,
                "Type": item_type
            }

            # Withdraw from vault
            vault_inventory[item_to_transfer]["Amount"] -= transfer_amount

            if vault_inventory[item_to_transfer].get("Amount") <= 0:
                vault_inventory.pop(item_to_transfer)

        save_to_json(save_data, "save_data.json")
