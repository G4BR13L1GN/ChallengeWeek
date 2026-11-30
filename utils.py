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


def game_tutorial():
    typewriter("Welcome to the greatest game of all time\n"
               "There are multiple classes: Barbarian, Cleric, Bard and etc\n"
               "After picking ur class and character name u can use the following options: Adventure, Crafting, Mine, Gather, Shop, Rest, Switch and Restart\n"
               "With Adventure you can encounter enemies in zones 1-5 of the maps and on zone 6 you encounter the maps final boss there are 3 maps and then u enter combat\n"
               "each map has 6 zones\n"
               "Mine gives u resources like gold diamonds and etc which u can sell for coins in the shop and u can also craft stuff with it\n"
               "Gather is basically the same as mine but instead u get stuff u would get from looting like trees instead of hitting rocks\n"
               "Shop lets u buy stuff like new armor potions for healing and swords\n"
               "The rest option gives u back energy which u need to do all actions and also heals u back ur health theres long rest and short resting\n"
               "Switch lets u create multiple save files and switch between them whenever u want\n"
               "Restart deletes a save file.\n")


def quit_game(save_data):
    """
    Save and quit the game.
    """

    save_to_json(save_data, "save_data.json")

    quit()
