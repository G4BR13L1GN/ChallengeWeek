from InquirerPy import inquirer
from InquirerPy.separator import Separator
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


def get_valid_option(options, message, headers: dict[int, str] | None = None):
    """
    Return valid option using InquirerPy.

    Uses headers between options if header arguments given.
    If options is a range, lists at most 100 amounts and adds an entry for any custom amount.
    """

    slow_print(message)

    custom_amount = "Custom amount: "

    is_amount = isinstance(options, range)

    choices = [custom_amount] if is_amount else []

    for index, option in enumerate(options[:100] if is_amount else options):
        if headers and index in headers:
            choices.append(Separator(f"=== {headers[index]} ==="))

        choices.append(option)

    answer = inquirer.select(
        message="> ",
        choices=choices
    ).execute()

    if answer == custom_amount:
        answer = int(inquirer.number(
            message=f"Amount ({options[0]} - {options[-1]}):",
            min_allowed=options[0],
            max_allowed=options[-1],
            default=None,
            validate=lambda result: result.isdigit() and int(result) in options,
            invalid_message="Type an amount first"
        ).execute())

    print()

    return answer


def slow_print(text: str, delay: float = 0.03) -> None:
    """
    Print text one letter at a time, enter skips to the full text.
    """

    # Imported here so there is no circular import loop :)
    from player import get_player_data

    save_data = load_from_json("save_data.json")
    player_data = get_player_data(save_data)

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
    from player import get_player_data

    save_data = load_from_json("save_data.json")
    player_data = get_player_data(save_data)

    action = get_valid_option(
        player_data.get("PlayerOptions").keys(),
        "What player option would you like to change?"
    )

    player_data["PlayerOptions"][action] = get_valid_option(
        (True, False),
        "What would you like to set this option to?"
    )

    save_to_json(save_data, "save_data.json")


def quit_game() -> None:
    """
    Save and quit the game.
    """

    quit()
