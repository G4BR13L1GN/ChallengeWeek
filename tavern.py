from utils import load_from_json, get_valid_option
from NPC import NPC


def tavern():
    """
    Tavern to speak to NPCs and get quests.
    """

    game_data = load_from_json("game_data.json")
    npc_data = game_data.get("NPCData")

    while True:
        action = get_valid_option(
            ("start quest", "finish quest", "leave"),
            "What would you like to do in the tavern?"
        )

        if action == "leave":
            break

        npc_name = get_valid_option(
            npc_data.keys(),
            "Which NPC would you like to speak to?"
        )

        npc_object = NPC(npc_name, npc_data.get(npc_name))

        match action:
            case "start quest":
                npc_object.talk()
            case "finish quest":
                npc_object.check_quest()
