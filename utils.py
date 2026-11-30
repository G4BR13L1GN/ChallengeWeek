import random
import json
import os
import msvcrt
import time
from InquirerPy import inquirer


def save_to_json(data, path) -> None:
    """
    Open file and save data.
    """

    path = os.path.join(os.path.dirname(__file__), path)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def load_from_json(path) -> list:
    """
    Load file and return data.
    """

    path = os.path.join(os.path.dirname(__file__), path)

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data


def get_valid_option(options: tuple, message: str):
    """
    Return valid option using InquirerPy
    """

    print()

    answer = inquirer.select(
        message=message,
        choices=options
    ).execute()

    print()

    return answer


def clear_terminal():
    """
    Clear terminal.

    os.name for Windows is "nt", for macOS and Linux it is "posix"
    Windows uses "cls" to clear terminal, macOS and Linux use "clear"
    """

    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


def typewriter(text, delay=0.03):
    """
    Print text one letter at a time, enter skips to the full text.
    """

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


def dice_roll(max_roll=20):
    """
    Roll dice from 1 to max roll, 20 if no amount is given.
    """

    return random.randint(1, max_roll)


def get_save_data(save_data, set_id="P00"):
    """
    Return player data based on selected save.
    """

    players_data = save_data.get("PlayerData")

    selected_id = players_data.get("SelectedSave", "P00") if set_id == "P00" else set_id

    player_data = players_data.get(selected_id, {"Message": "Emtpy :("})

    if player_data == {"Message": "Emtpy :("}:
        typewriter("PLAYER NOT FOUND, QUITTING")
        quit()

    return player_data


def quit_game():
    """
    Quit game.
    """

    quit()
