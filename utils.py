from InquirerPy import inquirer
from InquirerPy.base.control import Choice
import random
import json
import os
import msvcrt
import time


def save_to_json(data, path) -> None:
    """
    Open file at path and save data.
    """

    path = os.path.join(os.path.dirname(__file__), path)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def load_from_json(path) -> list:
    """
    Load file from path and return data.
    """

    path = os.path.join(os.path.dirname(__file__), path)

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data


def get_valid_option(options: tuple, message: str, custom_max: int | None = None):
    """
    Return valid option using InquirerPy.
    If custom_max is given, user can also input custom amount, from 1 to custom_max.
    """

    slow_print(message)

    choices = list(options)

    if custom_max != None:
        choices.append(Choice(value="custom", name="Custom amount"))

    answer = inquirer.select(
        message="> ",
        choices=choices
    ).execute()

    # Choose custom amount from 1 to custom_max
    if answer == "custom":
        answer = inquirer.number(
            message="Amount: ",
            min_allowed=1,
            max_allowed=custom_max,
            validate=lambda value: 1 <= int(value) <= custom_max,
            invalid_message=f"Please enter a whole number between 1 and {custom_max}",
        ).execute()

        answer = int(answer)

    print()

    return answer


def slow_print(text: str, delay: float = 0.03) -> None:
    """
    Print text one letter at a time, enter skips to the full text.
    """

    # Imported here so there is no circular import loop :)
    from player import get_save_data

    save_data = load_from_json("save_data.json")
    player_data = get_save_data(save_data)

    if player_data.get("PlayerOptions").get("TypeWriterEffect"):
        print(text)
        return

    for index in range(len(text)):
        # Check if any key was pressed
        if msvcrt.kbhit():
            # Check which key it was
            key = msvcrt.getwch()
            # Check if key was enter key
            if key == "\r":
                print(text[index:], end="")  # print everything that is left
                break

        # Print one letter
        print(text[index], end="", flush=True)
        # Delay before next letter
        time.sleep(delay)

    print()


def clear_terminal(instant: bool = True) -> None:
    """
    Clear terminal.

    os.name for Windows is "nt", for macOS and Linux it is "posix"
    Windows uses "cls" to clear terminal, macOS and Linux use "clear"
    """

    if not instant:
        time.sleep(1)

    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


def dice_roll(max_roll: int = 20) -> int:
    """
    Roll dice from 1 to max roll, 20 if no amount is given.
    """

    return random.randint(1, max_roll)


def options():
    """
    Change game options.
    """

    # Imported here so there is no circular import loop :)
    from player import get_save_data

    save_data = load_from_json("save_data.json")
    player_data = get_save_data(save_data)

    action = get_valid_option(
        player_data.get("PlayerOptions").keys(),
        "What player option would you like to change?"
    )

    player_data["PlayerOptions"][action] = get_valid_option(
        (True, False),
        "What would you like to set this option to?"
    )

    save_to_json(save_data, "save_data.json")


def game_tutorial() -> None:
    slow_print("Welcome to the greatest game of all time\n"
               "There are multiple classes: Barbarian, Cleric, Bard and etc\n"
               "After picking ur class and character name u can use the following options: Adventure, Crafting, Mine, Gather, Shop, Rest, Switch and Restart\n"
               "With Adventure you can encounter enemies in zones 1-5 of the maps and on zone 6 you encounter the maps final boss there are 3 maps and then u enter combat\n"
               "each map has 6 zones\n"
               "Mine gives u resources like gold diamonds and etc which u can sell for coins in the shop and u can also craft stuff with it\n"
               "Gather is basically the same as mine but instead u get stuff u would get from looting like trees instead of hitting rocks\n"
               "Shop lets u buy stuff like new armor potions for healing and swords\n"
               "The rest option gives u back energy which u need to do all actions and also heals u back ur health theres long rest and short resting\n"
               "Switch lets u create multiple save files and switch between them whenever u want\n"
               "Restart deletes a save file.")


def quit_game() -> None:
    """
    Save and quit the game.
    """

    quit()
