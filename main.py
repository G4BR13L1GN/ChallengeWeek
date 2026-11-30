import player
from economy import shop, crafting
from world import adventure, mine, gather, rest
from utils import get_valid_option, quit_game, load_from_json, get_save_data, clear_terminal, game_tutorial


def main():
    """
    Main function.
    """

    clear_terminal()

    while True:
        save_data = load_from_json("save_data.json")
        game_data = load_from_json("game_data.json")

        player_data = get_save_data(save_data)
        player_profile = player_data.get("PlayerProfile")

        # Check if character save is empty
        if player_profile.get("Class") == "":
            player.reset_data(save_data)

            player.character_setup(save_data, game_data)

        # Reassign player_data
        player_data = get_save_data(save_data)

        player.check_for_level_up(save_data)

        possible_actions = {
            "adventure": lambda: adventure(save_data, game_data),
            "mine": lambda: mine(save_data, game_data),
            "gather": lambda: gather(save_data, game_data),
            "rest": lambda: rest(save_data),
            "status": lambda: player.status(save_data),
            "shop": lambda: shop(save_data, game_data),
            "crafting": lambda: crafting(save_data, game_data),
            "restart": lambda: player.restart(save_data, game_data),
            "switch character": lambda: player.switch_character(save_data),
            "quit": lambda: quit_game(save_data),
            "tutorial": lambda: game_tutorial()
        }

        action = get_valid_option(
            (possible_actions.keys()),
            f"What would {player_data.get('PlayerProfile').get('Name')} like to do?\n"
            f"adventure, mine, gather\n"
            f"rest, status, shop, crafting\n"
            f"quit, switch character, restart, tutorial\n> "
        )

        possible_actions[action]()


if __name__ == "__main__":
    main()
