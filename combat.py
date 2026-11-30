from economy import add_item
from enemy import Enemy
import random
import utils


def combat():
    """
    Fight multiple enemies based on zone player is in.
    """

    utils.clear_terminal()

    save_data = utils.load_from_json("save_data.json")
    game_data = utils.load_from_json("game_data.json")
    player_data = utils.get_save_data(save_data)

    player_attributes = player_data.get("PlayerAttributes")
    player_equipment = player_data.get("PlayerEquipment")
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

    utils.typewriter(f"{player_name} encountered:\n{"\n".join(list([f"- {enemy.name}" for enemy in enemies]))}")

    buff_turns = 0

    while player_health > 0 and any(enemy.health > 0 for enemy in enemies):
        print(f"\n{"-" * len(player_name)}-------------")

        action = utils.get_valid_option(
            ("attack", "defence", "support"),
            f"What would {player_name} like to do?\n> "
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

        attack_multiplier *= 1.2 if buff_turns > 0 else 1
        defence_multiplier *= 1.2 if buff_turns > 0 else 1

        buff_turns -= 1 if buff_turns > 0 else 0

        match action:
            case "attack":
                enemy_to_attack = utils.get_valid_option(
                    [enemy.name for enemy in enemies],
                    f"Which enemy would {player_name} like to attack?\n> "
                )

                enemy = next(enemy for enemy in enemies if enemy.name == enemy_to_attack)

                types = ("melee", "ranged", "spell")
                available_types = [skill for skill in types if skill in player_skills]

                attack_type = utils.get_valid_option(
                    available_types,
                    f"How would {player_name} like to attack?\n> "
                )

                player_damage = 0

                match attack_type:
                    case "melee":
                        player_damage = round(
                            ((player_attributes.get("Strength") * (utils.dice_roll(20) / 10)) * attack_multiplier),
                            0
                        )
                    case "ranged":
                        player_damage = round(
                            ((player_attributes.get("Dexterity") * (utils.dice_roll(20) / 10)) * attack_multiplier),
                            0
                        )
                    case "spell":
                        player_damage = round(
                            ((player_attributes.get("Intelligence") * (utils.dice_roll(20) / 10)) * attack_multiplier),
                            0
                        )

                enemy.health -= player_damage
                enemy.health = max(enemy.health, 0)

                utils.typewriter(
                    f"{player_name} did {player_damage} damage!\n"
                    f"The {enemy.name} has {enemy.health} HP left."
                )

            case "defence":
                types = ("block", "dodge", "ward")
                available_types = [skill for skill in types if skill in player_skills]

                defend_type = utils.get_valid_option(
                    available_types,
                    f"How would {player_name} like to defend?\n> "
                )

                dice_roll_result = utils.dice_roll(20)

                match defend_type:
                    case "block":
                        defence_multiplier *= 2 if (
                            player_attributes.get("Strength") * (dice_roll_result / 10)
                        ) > 10 else 1

                    case "dodge":
                        defence_multiplier *= 2 if (
                            player_attributes.get("Dexterity") * (dice_roll_result / 10)
                        ) > 10 else 1

                    case "ward":
                        defence_multiplier *= 2 if (
                            player_attributes.get("Intelligence") * (dice_roll_result / 10)
                        ) > 10 else 1

                utils.typewriter(
                    f"{player_name} performed a succesful block, damage negation * 2 for this turn!"
                    if dice_roll_result > 10
                    else f"{player_name} failed the defence action, no damage negation bonus this turn!"
                )

            case "support":
                types = ("buff", "heal")  # add warcry, focus, concentrate instead of general buff
                available_types = [skill for skill in types if skill in player_skills]

                support_type = utils.get_valid_option(
                    available_types,
                    f"How would {player_name} like to defend?\n> "
                )

                match support_type:
                    case "buff":
                        buff_turns = 3
                        utils.typewriter(
                            f"{player_name} applied buff, weapon damage and damage negation * 1.2!"
                        )

                    case "heal":
                        regenerated_health = 10 + utils.dice_roll(20)

                        if (player_health + regenerated_health) > player_max_health:
                            regenerated_health = player_max_health - player_health

                        player_health += regenerated_health

                        utils.typewriter(
                            f"{player_name} healed {regenerated_health} HP!\n"
                            f"{player_name} has {player_health} HP left."
                        )

        for enemy in enemies:
            if player_health <= 0:
                utils.typewriter(f"{player_name} has died!")

                utils.save_to_json(save_data, "save_data.json")

                return

            if enemy.health <= 0:
                experience_gained = enemy.data.get("Experience", 0)

                print()

                utils.typewriter(
                    f"{player_name} defeated the {enemy.name} "
                    f"and gained {experience_gained} XP!"
                )

                add_item(save_data, game_data, "coins", experience_gained, 1)

                enemies.remove(enemy)

                player_progress = player_data.get("PlayerProgress")
                player_progress["Experience"] += experience_gained

            else:
                enemy_damage_dealt = round(
                    ((enemy.damage / defence_multiplier) * (utils.dice_roll(20) / 10)),
                    0
                )

                player_health -= enemy_damage_dealt

                print()

                utils.typewriter(
                    f"The {enemy.name} did {enemy_damage_dealt} damage!\n"
                    f"{player_name} has {player_health} HP left."
                )

    player_condition["Health"] = player_health

    utils.typewriter(f"{player_name} has advanced to next map zone!")
    player_progress["MapZone"] += 1

    player_progress["DaysPassed"] += 0.5

    zones = ("Overworld", "Caverns", "Sift")
    player_progress["MapDimension"] = zones[min((player_progress.get("MapZone") - 1) // 6, len(zones) - 1)]

    utils.save_to_json(save_data, "save_data.json")
