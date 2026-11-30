from utils import get_valid_option, quit_game, load_from_json, clear_terminal, game_tutorial, options
from player import get_save_data, reset_data, character_setup, check_for_level_up, status, restart_characters, switch_character
from economy import shop, crafting
from world import adventure, mine, gather, rest


def main():
    """
    Main function.
    """

    clear_terminal()

    while True:
        save_data = load_from_json("save_data.json")

        player_data = get_save_data()
        player_profile = player_data.get("PlayerProfile")

        # Check if character save is empty, set up character if it is
        if player_profile.get("Class") == "":
            reset_data(save_data)
            character_setup()

        # Reassign player_data
        player_data = get_save_data()

        check_for_level_up()

        possible_actions = {
            "adventure": adventure,
            "mine": mine,
            "gather": gather,
            "rest": rest,
            "status": status,
            "shop": shop,
            "crafting": crafting,
            "restart": restart_characters,
            "switch character": switch_character,
            "tutorial": game_tutorial,
            "options": options,
            "quit": quit_game
        }

        action = get_valid_option(
            (possible_actions.keys()),
            f"What would {player_data.get('PlayerProfile').get('Name')} like to do?"
        )

        possible_actions[action]()


if __name__ == "__main__":
    main()
