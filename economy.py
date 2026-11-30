import random
from utils import get_valid_option, save_to_json, get_save_data, typewriter


def add_item(save_data, game_data, item_name, amount, price, message=True):
    """
    Add item to players inventory.
    """

    player_data = get_save_data(save_data)
    player_inventory = player_data.get("PlayerInventory")
    player_equipment = player_data.get("PlayerEquipment")

    item_data = game_data.get("ItemData")

    if message:
        typewriter(
            f"{player_data.get("PlayerProfile").get("Name")} "
            f"got {amount} {item_name}{"s" if item_name != "coins" and amount > 1 else ""}!"
        )

    player_inventory[item_name] = {
        "Amount": player_inventory.get(item_name, {}).get("Amount", 0) + amount,
        "Price": price
    }

    if item_data.get(item_name).get("Type") in ["Weapon", "Armour"]:
        player_equipment[item_name] = {
            "Type": item_data.get(item_name).get("Type")
        }

        if item_data.get(item_name).get("Type") == "Weapon":
            player_equipment[item_name]["DamageIncrease"] = item_data.get(
                item_name).get("DamageIncrease")

        elif item_data.get(item_name).get("Type") == "Armour":
            player_equipment[item_name]["DamageNegation"] = item_data.get(item_name).get("DamageNegation")

    save_to_json(save_data, "save_data.json")


def aquire(save_data, game_data, item_name, spawn_percentage=20, max_spawn_amount=5, spawn_all=False, item_price=10):
    """
    Aquire item from gathering action (mine or gather).
    """

    if random.uniform(0, 100 / spawn_percentage) <= 1:
        if spawn_all:
            spawn_amount = max_spawn_amount
        else:
            spawn_amount = random.randint(1, max_spawn_amount)

        add_item(save_data, game_data, item_name, spawn_amount, item_price)

    save_to_json(save_data, "save_data.json")


def buy(save_data, game_data):
    """
    Buy item from shop.
    """

    player_data = get_save_data(save_data)
    player_inventory = player_data.get("PlayerInventory")

    player_name = player_data.get("PlayerProfile").get("Name")

    shop_data = game_data.get("ShopData")
    item_data = game_data.get("ItemData")

    item = get_valid_option(
        shop_items := shop_data,
        f"What item would {player_name} like to browse?\n> "
    )

    item_price = item_data.get(item).get("Price")

    typewriter(f"\nEach {item} costs {item_price} coins.")

    max_buy_amount = min(99, (player_inventory.get("coins").get("Amount") // item_price))

    if max_buy_amount < 1:
        typewriter(f"{player_name} doesn't have enough coin.")
        return

    buy_amount = get_valid_option(
        range(1, max_buy_amount + 1),
        f"How much of {item} would you like to buy?\n> ",
    )

    buy_confirmation = get_valid_option(
        ("y", "n"),
        f"Would {player_name} like to buy the {item}{"s" if buy_amount > 1 else ""}?\n> "
    )

    if buy_confirmation == "y":
        add_item(save_data, game_data, item, buy_amount, item_price, False)
        player_inventory["coins"]["Amount"] -= item_price * buy_amount

        typewriter(f"{player_name} bought {buy_amount} "
                   f"{item}{"s" if buy_amount > 1 else ""} "
                   f"for {buy_amount * item_price} coins!")

    elif buy_confirmation == "n":
        return

    save_to_json(save_data, "save_data.json")


def sell(save_data, game_data):
    """
    Sell item to shop.
    """

    player_data = get_save_data(save_data)
    player_inventory = player_data.get("PlayerInventory")

    player_name = player_data.get("PlayerProfile").get("Name")

    if len(player_inventory.keys()) > 1:
        item = get_valid_option(
            inventory_items := list(player_inventory.keys())[1:],
            f"What item would {player_name} like to sell?\n> "
        )
    else:
        typewriter(f"{player_name} has nothing to sell!")
        return

    item_price = player_inventory.get(item).get("Price") * 0.8

    typewriter(
        f"Each {item} sells for "
        f"{item_price} coins.\n"
    )

    max_sell_amount = player_inventory.get(item).get("Amount")

    sell_amount = get_valid_option(
        range(1, max_sell_amount + 1),
        f"How much of {item} would you like to sell?\n> "
    )

    sell_confirmation = get_valid_option(
        ("y", "n"),
        f"Would {player_name} like to sell the {item}{"s" if sell_amount > 1 else ""}?\n> "
    )

    if sell_confirmation == "y":
        if player_inventory.get(item).get("Amount") > 0:
            add_item(save_data, game_data, "coins", item_price * sell_amount, item_price, False)
            player_inventory[item]["Amount"] -= sell_amount

            typewriter(
                f"\n{player_name} sold {sell_amount} "
                f"{item}{"s" if sell_amount > 1 else ""} "
                f"for {item_price * sell_amount} coins!"
            )

            if player_inventory[item].get("Amount") <= 0:
                player_inventory.pop(item)
        else:
            typewriter(f"{player_name} doesn't have enough {item}.")

    elif sell_confirmation == "n":
        return

    save_to_json(save_data, "save_data.json")


def shop(save_data, game_data):
    """
    Choose shop action (buy, sell, leave).
    """

    player_data = get_save_data(save_data)

    action = get_valid_option(
        ("buy", "sell", "leave"),
        f"What would {player_data.get("PlayerProfile").get("Name")} "
        f"like to do in the shop?\n> "
    )

    match action:
        case "buy":
            buy(save_data, game_data)
        case "sell":
            sell(save_data, game_data)
        case "leave":
            return

    player_data.get("PlayerProgress")["DaysPassed"] += 0.5

    save_to_json(save_data, "save_data.json")


def crafting(save_data, game_data):
    """
    Craft item.
    """

    player_data = get_save_data(save_data)
    player_name = player_data.get("PlayerProfile").get("Name")
    player_inventory = player_data.get("PlayerInventory")

    item_data = game_data.get("ItemData")

    craftable_items = tuple(key for key, value in item_data.items() if value.get("Recipe", {}) != {})

    item_to_craft = item_data.get(get_valid_option(
        craftable_items,
        f"What item would {player_name} like to craft?\n> "
    ))

    item_name = list(item_to_craft.values())[0].lower()

    recipe = item_to_craft.get("Recipe")

    typewriter(
        f"\nTo craft the {item_name} you will need:\n"
        f"{"\n".join([f"{value}x {key}" for key, value in recipe.items()])}"
    )

    materials_list = []

    for key, value in recipe.items():
        if key in player_inventory.keys():
            material_amount = player_inventory.get(key).get("Amount")
            if material_amount < value:
                typewriter(f"{player_name} does not have enough {key}!")
                return

            materials_list.append(material_amount // value)
        else:
            typewriter(f"{player_name} does not have any {key}!")
            return

    max_craft_amount = min(materials_list)

    craft_amount = get_valid_option(
        range(1, max_craft_amount + 1),
        f"\nHow much of {item_name} would you like to craft?\n> "
    )

    craft_confirmation = get_valid_option(
        ("y", "n"),
        f"Would {player_name} like to craft the {item_name}{"s" if craft_amount > 1 else ""}?\n> "
    )

    if craft_confirmation == "y":
        for key, value in recipe.items():
            player_inventory[key]["Amount"] -= value * craft_amount

            if player_inventory[key].get("Amount") <= 0:
                player_inventory.pop(key)

        add_item(save_data, game_data, item_name, craft_amount, item_data.get(item_name).get("Price"), False)
        typewriter(f"\n{item_name} crafted!")

    elif craft_confirmation == "n":
        return

    save_to_json(save_data, "save_data.json")
