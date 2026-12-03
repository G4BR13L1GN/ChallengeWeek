from utils import get_valid_option, quit_game, load_from_json, clear_terminal, options
from player import get_player_data, reset_data, character_setup, check_for_level_up, status, restart_characters, switch_character
from world import adventure, mine, gather, rest, game_tutorial
from economy import shop, crafting, manage_equipment, manage_vault
from tavern import tavern


def main():
    """
    Main function.
    """

    clear_terminal()

    while True:
        save_data = load_from_json("save_data.json")

        player_data = get_player_data()
        player_profile = player_data.get("PlayerProfile")

        # Check if character save is empty, set up character if it is
        if player_profile.get("Class") == "":
            reset_data(save_data)
            character_setup()

        # Reassign player_data
        player_data = get_player_data()

        check_for_level_up()

        possible_actions = {
            # Gameplay
            "adventure": adventure,
            "mine": mine,
            "gather": gather,
            "rest": rest,

            # Economy
            "shop": shop,
            "tavern": tavern,
            "crafting": crafting,
            "manage equipment": manage_equipment,
            "manage vault": manage_vault,

            # Character
            "status": status,
            "switch character": switch_character,

            # System
            "tutorial": game_tutorial,
            "options": options,
            "restart": restart_characters,
            "quit": quit_game
        }

        action = get_valid_option(
            list(possible_actions.keys()),
            f"What would {player_data.get('PlayerProfile').get('Name')} like to do?",
            headers={
                0: "Gameplay",
                4: "Economy",
                9: "Character",
                11: "System"
            }
        )

        possible_actions[action]()


if __name__ == "__main__":
    main()
