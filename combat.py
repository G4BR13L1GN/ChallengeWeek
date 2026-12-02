from economy import add_item
from player import log_action, get_save_data
from utils import load_from_json, save_to_json, slow_print, get_valid_option, dice_roll, clear_terminal
from enemy import Enemy
import random


def apply_effect(player_health: int, player_debuffs: dict) -> int:
    game_data = load_from_json("game_data.json")
    save_data = load_from_json("save_data.json")

    player_data = get_save_data(save_data)
    player_name = player_data.get("PlayerProfile").get("Name")

    effect_data = game_data.get("EffectData")

    updated_player_health = player_health

    for debuff in player_debuffs.items():
        debuff = list(debuff)

        # [Effect, Turns]
        effect = debuff[0]
        damage = effect_data.get(effect)

        debuff[1] -= 1

        player_health -= damage

        slow_print(
            f"{player_name} got hit with {effect}!\n"
            f"It dealt {damage} damage!\n"
        )

        if debuff[1] <= 0:
            del player_debuffs[debuff[0]]

    return (updated_player_health, player_debuffs)


def combat() -> None:
    """
    Fight multiple enemies based on zone player is in.
    """

    save_data = load_from_json("save_data.json")
    game_data = load_from_json("game_data.json")
    player_data = get_save_data(save_data)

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

    enemy_data = game_data.get("EnemyData")
    enemy_class = "Monsters" if player_progress.get("MapZone") < 6 else "Bosses"

    max_enemies = max(1, int(player_progress.get("Level")) // 2)
    enemy_amount = random.randint(1, max_enemies)

    enemy_pool = list(enemy_data[player_dimension][enemy_class].items())

    enemies = []

    for _ in range(1, enemy_amount + 1):
        enemy_name, enemy_data = random.choice(enemy_pool)

        enemy_to_add = Enemy(enemy_name, enemy_data)
        enemies.append(enemy_to_add)

    slow_print(f"{player_name} encountered:\n{"\n".join(list([f"- {enemy.name}" for enemy in enemies]))}\n")

    offence_buff_turns, defence_buff_turns = 0, 0
    offence_buff_multiplier, defence_buff_multiplier = 1, 1

    player_debuffs = {}

    while player_health > 0 and any(enemy.health > 0 for enemy in enemies):
        # Apply debuffs
        player_health, player_debuffs = apply_effect(player_health, player_debuffs)

        action = get_valid_option(
            ("attack", "defence", "support", "items"),
            f"What would {player_name} like to do?"
        )

        attack_multiplier, defence_multiplier = 1, 1

        for key in player_equipment.keys():
            equipment = player_equipment.get(key)

            if equipment.get("Type") == "Weapon":
                if equipment.get("DamageIncrease") > attack_multiplier:
                    attack_multiplier = equipment.get("DamageIncrease")
            elif equipment.get("Type") == "Armour":
                if equipment.get("DamageNegation") > defence_multiplier:
                    defence_multiplier = equipment.get("DamageNegation")

        attack_multiplier *= offence_buff_multiplier if offence_buff_turns > 0 else 1
        defence_multiplier *= defence_buff_multiplier if defence_buff_turns > 0 else 1

        for buff_turns in (offence_buff_turns, defence_buff_turns):
            buff_turns -= 1 if buff_turns > 0 else 0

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
                        player_damage = round(
                            ((player_attributes.get("Strength") * (dice_roll(20) / 10)) * attack_multiplier),
                            0
                        )
                    case "ranged":
                        player_damage = round(
                            ((player_attributes.get("Dexterity") * (dice_roll(20) / 10)) * attack_multiplier),
                            0
                        )
                    case "spell":
                        player_damage = round(
                            ((player_attributes.get("Intelligence") * (dice_roll(20) / 10)) * attack_multiplier),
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
                    f"How would {player_name} like to defend?"
                )

                match support_type:
                    case "warcry":
                        offence_buff_turns = 4
                        offence_buff_multiplier = 1.15

                        slow_print(
                            f"{player_name} unleashed a Warcry! Weapon damage increased by 1.15x for 4 turns!"
                        )
                    case "focus":
                        offence_buff_turns = 2
                        offence_buff_multiplier = 1.3

                        slow_print(
                            f"{player_name} focused their mind! Spell damage increased by 1.3x for 2 turns!"
                        )
                    case "concentrate":
                        offence_buff_turns = 3
                        offence_buff_multiplier = 1.2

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

                    case "strength potion":
                        offence_buff_turns = 3
                        slow_print(
                            f"{player_name} applied buff, weapon damage and damage negation * 1.2!"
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

                add_item("coins", experience_gained)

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
    player_data = get_save_data(save_data)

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
