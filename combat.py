from economy import add_item
from player import log_action, get_player_data
from utils import load_from_json, save_to_json, slow_print, get_valid_option, dice_roll, clear_terminal
from enemy import Enemy
import random


def apply_effect(player_health: int, player_debuffs: dict) -> int:
    game_data = load_from_json("game_data.json")
    save_data = load_from_json("save_data.json")

    player_data = get_player_data(save_data)
    player_name = player_data.get("PlayerProfile").get("Name")

    effect_data = game_data.get("EffectData")

    updated_player_health = player_health

    # Loop over copy, expired debuffs can be deleted from original
    for effect, turns in list(player_debuffs.items()):
        damage = effect_data.get(effect)

        updated_player_health = max(updated_player_health - damage, 0)

        slow_print(
            f"{player_name} got hit with {effect}!\n"
            f"It dealt {damage} damage!\n"
        )

        if turns <= 1:
            del player_debuffs[effect]
        else:
            player_debuffs[effect] = turns - 1

    return (updated_player_health, player_debuffs)


def combat() -> None:
    """
    Fight multiple enemies based on zone player is in.
    """

    save_data = load_from_json("save_data.json")
    game_data = load_from_json("game_data.json")
    player_data = get_player_data(save_data)

    player_attributes = player_data.get("PlayerAttributes")
    player_equipment = player_data.get("PlayerEquipment")
    player_inventory = player_data.get("PlayerInventory")
    player_skills = player_data.get("PlayerSkills")
    player_progress = player_data.get("PlayerProgress")
    player_condition = player_data.get("PlayerCondition")
    player_dimension = player_progress.get("MapDimension")
    player_name = player_data.get("PlayerProfile").get("Name")

    player_health = player_condition.get("Health")
    player_max_health = player_condition.get("MaxHealth")

    player_stamina = player_condition.get("Stamina")
    player_max_stamina = player_condition.get("MaxStamina")

    enemy_data = game_data.get("EnemyData")
    enemy_class = "Bosses" if player_progress.get("MapZone") % 6 == 0 else "Monsters"

    max_enemies = min(3, max(1, int(player_progress.get("Level")) // 2))
    enemy_amount = 1 if enemy_class == "Bosses" else random.randint(1, max_enemies)

    enemy_pool = list(enemy_data[player_dimension][enemy_class].items())

    enemies = []

    for _ in range(1, enemy_amount + 1):
        enemy_name, enemy_data = random.choice(enemy_pool)

        enemy_to_add = Enemy(enemy_name, enemy_data)
        enemies.append(enemy_to_add)

    slow_print(f"{player_name} encountered:\n{"\n".join(list([f"- {enemy.name}" for enemy in enemies]))}\n")

    offence_buff_turns, defence_buff_turns = 0, 0
    offence_buff_multipliers = [1, 1, 1]  # strength, intelligence, dexterity
    defence_buff_multiplier = 1

    player_debuffs = {}

    while player_health > 0 and any(enemy.health > 0 for enemy in enemies):
        # Apply debuffs
        player_health, player_debuffs = apply_effect(player_health, player_debuffs)

        # Check health after debuffs
        if player_health <= 0:
            save_to_json(save_data, "save_data.json")
            death()

            return

        action = get_valid_option(
            ("attack", "defence", "support", "items"),
            f"What would {player_name} like to do?"
        )

        stat_multipliers = [1, 1, 1]  # strength, intelligence, dexterity
        defence_multiplier = 1

        for key in player_equipment.keys():
            # Read stats from game data, so equipped items follow balance changes
            equipment = game_data.get("ItemData").get(key)

            if equipment.get("Type") == "Weapon":
                for index, damage_multipler in enumerate(equipment.get("DamageScaling").values()):
                    if damage_multipler > stat_multipliers[index]:
                        stat_multipliers[index] = damage_multipler
            elif equipment.get("Type") == "Armour":
                if equipment.get("DamageNegation") > defence_multiplier:
                    defence_multiplier = equipment.get("DamageNegation")

        if offence_buff_turns > 0:
            stat_multipliers = [
                value * buff
                for value, buff in zip(stat_multipliers, offence_buff_multipliers)
            ]

        if defence_buff_turns > 0:
            defence_multiplier *= defence_buff_multiplier

        # Unpack only after all changes to the list are done
        str_multiplier, int_multiplier, dex_multiplier = stat_multipliers

        offence_buff_turns = max(offence_buff_turns - 1, 0)
        defence_buff_turns = max(defence_buff_turns - 1, 0)

        match action:
            case "attack":
                enemy_to_attack = get_valid_option(
                    [enemy.name for enemy in enemies],
                    f"Which enemy would {player_name} like to attack?"
                )

                enemy = next(enemy for enemy in enemies if enemy.name == enemy_to_attack)

                available_types = list(player_skills.get("Attacks"))

                attack_type = get_valid_option(
                    available_types,
                    f"How would {player_name} like to attack?"
                )

                player_damage = 0

                match attack_type:
                    case "melee":
                        print(str_multiplier)
                        player_damage = round(
                            ((player_attributes.get("Strength") * (dice_roll(20) / 10)) * str_multiplier),
                            0
                        )
                    case "spell":
                        print(int_multiplier)
                        player_damage = round(
                            ((player_attributes.get("Intelligence") * (dice_roll(20) / 10)) * int_multiplier),
                            0
                        )
                    case "ranged":
                        print(dex_multiplier)
                        player_damage = round(
                            ((player_attributes.get("Dexterity") * (dice_roll(20) / 10)) * dex_multiplier),
                            0
                        )

                enemy.health = max(enemy.health - player_damage, 0)

                slow_print(
                    f"{player_name} did {player_damage} damage!\n"
                    f"The {enemy.name} has {enemy.health} HP left."
                )

            case "defence":
                available_types = list(player_skills.get("Defence"))

                defend_type = get_valid_option(
                    available_types,
                    f"How would {player_name} like to defend?"
                )

                dice_roll_result = dice_roll(20)

                match defend_type:
                    case "block":
                        defence_multiplier *= 2 if (
                            player_attributes.get("Strength") * (dice_roll_result / 10)
                        ) > 10 else 1

                        slow_print(
                            f"{player_name} successfully parried the attack! Damage negation increased by 2x for this turn!"
                            if dice_roll_result > 10
                            else f"{player_name} failed to parry the attack! No damage negation bonus this turn!"
                        )

                    case "dodge":
                        defence_multiplier *= 2 if (
                            player_attributes.get("Dexterity") * (dice_roll_result / 10)
                        ) > 10 else 1

                        slow_print(
                            f"{player_name} swiftly dodged the attack! Damage negation increased by 2x for this turn!"
                            if dice_roll_result > 10
                            else f"{player_name} failed to dodge the attack! No damage negation bonus this turn!"
                        )

                    case "ward":
                        defence_multiplier *= 2 if (
                            player_attributes.get("Intelligence") * (dice_roll_result / 10)
                        ) > 10 else 1

                        slow_print(
                            f"{player_name} conjured a magical barrier! Damage negation increased by 2x for this turn!"
                            if dice_roll_result > 10
                            else f"{player_name}'s barrier failed! No damage negation bonus this turn!"
                        )

            case "support":
                available_types = list(player_skills.get("Support"))

                support_type = get_valid_option(
                    available_types,
                    f"What buff would {player_name} like to use?"
                )

                match support_type:
                    case "warcry":
                        offence_buff_turns = 4
                        offence_buff_multipliers = [1.15, 1, 1]

                        slow_print(
                            f"{player_name} unleashed a Warcry! Strength based damage increased by 1.15x for 4 turns!"
                        )
                    case "focus":
                        offence_buff_turns = 2
                        offence_buff_multipliers = [1, 1.3, 1]

                        slow_print(
                            f"{player_name} focused their mind! Intelligence based damage increased by 1.3x for 2 turns!"
                        )
                    case "concentrate":
                        offence_buff_turns = 3
                        offence_buff_multipliers = [1, 1, 1.2]

                        slow_print(
                            f"{player_name} took aim! Ranged damage increased by 1.2x for 3 turns!"
                        )

            case "items":
                types = (
                    "health potion",
                    "stamina potion",
                    "strength potion",
                    "defence potion"
                )

                available_types = [item for item in types if item in player_inventory]

                if not available_types:
                    slow_print(f"{player_name} has no usable items!")
                    print()
                    continue

                item_type = get_valid_option(
                    available_types,
                    f"What item would {player_name} like to use?"
                )

                player_inventory[item_type]["Amount"] -= 1
                if player_inventory.get(item_type).get("Amount") <= 0:
                    player_inventory.pop(item_type)

                match item_type:
                    case "health potion":
                        regenerated_health = 10 + dice_roll(20)

                        if (player_health + regenerated_health) > player_max_health:
                            regenerated_health = player_max_health - player_health

                        player_health += regenerated_health

                        slow_print(
                            f"{player_name} healed {regenerated_health} HP!\n"
                            f"{player_name} has {player_health} HP left."
                        )

                    case "stamina potion":
                        regenerated_stamina = 20 + dice_roll(20)

                        if (player_stamina + regenerated_stamina) > player_max_stamina:
                            regenerated_stamina = player_max_stamina - player_stamina

                        player_stamina += regenerated_stamina

                        slow_print(
                            f"{player_name} regained {regenerated_stamina} stamina!\n"
                            f"{player_name} has {player_stamina} stamina left."
                        )

                    case "strength potion":
                        offence_buff_turns = 3
                        offence_buff_multipliers = [1.2, 1.2, 1.2]

                        slow_print(
                            f"{player_name} applied buff, weapon damage * 1.2 for 3 turns!"
                        )

                    case "defence potion":
                        defence_multiplier *= 2

                        slow_print(
                            f"{player_name} applied buff, damage negation * 2!"
                        )

        save_to_json(save_data, "save_data.json")

        for enemy in enemies:
            if enemy.health <= 0:
                experience_gained = enemy.data.get("Experience", 0)

                print()

                slow_print(
                    f"{player_name} defeated the {enemy.name} "
                    f"and gained {experience_gained} XP!"
                )

                add_item("coins", experience_gained, save_data)

                enemies.remove(enemy)

                player_progress = player_data.get("PlayerProgress")
                player_progress["Experience"] += experience_gained

                log_action(f"{player_name} killed {enemy.name}.")

            else:
                action = random.choice(("deal_damage", "special_attack"))

                if action == "special_attack":
                    effect_to_add = enemy.special_attack()
                    player_debuffs[effect_to_add.get("Type")] = effect_to_add.get("Turns")

                enemy_damage_dealt = round(
                    ((enemy.deal_damage() / defence_multiplier) * (dice_roll(20) / 10)),
                    0
                )

                player_health = max(player_health - enemy_damage_dealt, 0)

                slow_print(
                    f"The {enemy.name} did {enemy_damage_dealt} damage!\n"
                    f"{player_name} has {player_health} HP left."
                )

                print()

            if player_health <= 0:
                save_to_json(save_data, "save_data.json")
                death()

                return

        save_to_json(save_data, "save_data.json")
        clear_terminal(False)

    player_condition["Health"] = player_health

    save_to_json(save_data, "save_data.json")


def death() -> None:
    """
    Consequences for when dying in combat.

    Player loses 20% of coins, and a random equipment piece if they have any. 5 Days pass.
    """

    # Imported here so there is no circular import loop :)
    from world import rest

    coins_lost_percentage = 20

    save_data = load_from_json("save_data.json")
    player_data = get_player_data(save_data)

    player_inventory = player_data.get("PlayerInventory")
    player_equipment = player_data.get("PlayerEquipment", {})
    player_name = player_data.get("PlayerProfile").get("Name")

    coins_lost = min(player_inventory.get("coins").get("Amount") * (coins_lost_percentage / 100), 200)

    player_inventory["coins"]["Amount"] -= coins_lost

    equipment_pieces = list(player_equipment)
    equipment_to_lose = "NONE"

    if equipment_pieces:
        equipment_to_lose = random.choice(equipment_pieces)

        for inventory in (player_inventory, player_equipment):
            inventory.pop(equipment_to_lose, None)

    print()
    slow_print(f"{player_name} has died!")
    slow_print(
        f"{player_name} has lost {coins_lost} coins"
        f"{"!" if equipment_to_lose == "NONE" else f", and lost a {equipment_to_lose}!"}"
    )

    slow_print(f"{player_name} was unconscious for five days before finally recovering.")
    print()

    save_to_json(save_data, "save_data.json")

    rest("long", 5)
