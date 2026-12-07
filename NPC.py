from utils import load_from_json, save_to_json, get_valid_option, slow_print
from player import get_player_data, log_action
from economy import add_item


class NPC:
    def __init__(self, name, data):
        self.name = name
        self.data = data

    def talk(self):
        save_data = load_from_json("save_data.json")
        player_data = get_player_data(save_data)

        player_progress = player_data.get("PlayerProgress")

        npc_quests = self.data.get("Quests")

        valid_quests = list(npc_quests.keys())

        if player_progress.get("CompletedQuests"):
            valid_quests = list(
                [quest for quest in npc_quests.keys() if quest not in player_progress.get("CompletedQuests")]
            )

        if not valid_quests:
            slow_print("I have no more quests for you, sorry!\n")
            return

        quest_title = get_valid_option(
            valid_quests,
            "Which quest would you like to talk about?"
        )

        for line in npc_quests[quest_title].get("Introduction"):
            slow_print(f"\"{line}\"")

        print()

        start_quest_confirmation = get_valid_option(
            ("Y", "N"),
            "Would you like to start this quest?"
        )

        if start_quest_confirmation == "Y":
            self.start_quest(npc_quests.get(quest_title))

    def start_quest(self, quest):
        save_data = load_from_json("save_data.json")
        player_data = get_player_data(save_data)

        player_progress = player_data.get("PlayerProgress")
        player_quests = player_progress.get("ActiveQuests")
        player_name = player_data.get("PlayerProfile").get("Name")

        npc_quests = self.data.get("Quests")

        quest_description = quest.get("Description")
        quest_title = next(
            key for key, value in npc_quests.items() if value.get("Description") == quest_description
        )

        if quest_title in player_quests:
            slow_print("This quest is already active!\n")
        else:
            player_progress["ActiveQuests"].append(quest_title)
            slow_print(f"Started quest: {quest_title}\n")

            log_action(f"{player_name} started quest: {quest_title}")

            save_to_json(save_data, "save_data.json")

    def check_quest(self):
        save_data = load_from_json("save_data.json")
        player_data = get_player_data(save_data)

        player_name = player_data.get("PlayerProfile").get("Name")
        player_quests = player_data.get("PlayerProgress").get("ActiveQuests")

        npc_quests = self.data.get("Quests")

        checked_quests = []

        with open("character_log.txt", "r", encoding="utf-8") as file:
            lines = list([line.strip() for line in file])

        for quest_title, quest in npc_quests.items():
            quest_description = quest.get("Description")

            if quest_title not in player_quests:
                continue

            checked_quests.append(quest_title)

            # Loop list backwards, check last log of starting quest
            for index in range(len(lines) - 1, -1, -1):
                if lines[index] == f"{player_name} started quest: {quest_title}":
                    quest_index = index
                    break

            action, amount, *value = quest_description.split(" ")
            value = " ".join(value)

            value = value.rstrip("s.")  # also s so "goblins." becomes "goblin" which can be filtered

            match action:
                case "Kill":
                    enemy_to_kill = value
                    amount_to_kill = int(amount)

                    lines_to_check = list([line for line in lines[quest_index:] if "killed" in line])
                    valid_lines = []

                    for line in lines_to_check:
                        # log format: "name killed enemy"

                        _, _, *enemy_killed = line.split()
                        enemy_killed = " ".join(enemy_killed).rstrip(".")

                        if enemy_killed == enemy_to_kill:
                            valid_lines.append(line)

                    enemies_killed = len(valid_lines)

                    if enemies_killed >= amount_to_kill:
                        self.finish_quest(save_data, npc_quests.get(quest_title))
                    else:
                        slow_print(f"You still need to kill {amount_to_kill - enemies_killed} {enemy_to_kill}s!\n")
                case "Collect":
                    item_to_collect = value
                    amount_to_collect = int(amount)

                    player_inventory = player_data.get("PlayerInventory")
                    item_amount = player_inventory.get(item_to_collect.lower(), {}).get("Amount", 0)

                    if item_amount >= amount_to_collect:
                        self.finish_quest(save_data, npc_quests.get(quest_title))

                        player_inventory[item_to_collect.lower()]["Amount"] -= amount_to_collect

                        if player_inventory.get(item_to_collect.lower()).get("Amount") == 0:
                            del player_inventory[item_to_collect]
                    else:
                        slow_print(f"You still need to collect {amount_to_collect - item_amount} {item_to_collect}!\n")

        if len(checked_quests) < 1:
            slow_print(f"{player_name} does not have any active quests!")

        save_to_json(save_data, "save_data.json")

    def finish_quest(self, save_data, quest):
        game_data = load_from_json("game_data.json")

        player_data = get_player_data(save_data)
        player_name = player_data.get("PlayerProfile").get("Name")

        item_data = game_data.get("ItemData")

        npc_quests = self.data.get("Quests")

        player_progress = player_data.get("PlayerProgress")

        quest_description = quest.get("Description")
        quest_title = next(
            key for key, value in npc_quests.items() if value.get("Description") == quest_description
        )

        quest_reward_dict = quest.get("Reward")

        item = item_data.get(quest_reward_dict.get("Item"))

        item_name = item.get("Name")

        item_amount = quest_reward_dict.get("Amount")

        slow_print(quest.get("Response"))
        save_data = add_item(item_name, item_amount, save_data)

        print()

        log_action(f"{player_name} completed quest: {quest_title}")

        player_progress["ActiveQuests"].remove(quest_title)
        player_progress["CompletedQuests"].append(quest_title)

        save_to_json(save_data, "save_data.json")
