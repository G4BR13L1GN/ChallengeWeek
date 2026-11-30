import random
import json
import os
import msvcrt
import time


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


# Ask input until user input in valid options
def validate(options: tuple, message, data_type=str):
    user_input = ""

    # Loop until valid
    while user_input not in options:
        # Strip and lower player input
        user_input = input(message).strip().lower()

        # Try to convert value, give error if not able to
        try:
            user_input = data_type(user_input)
        except (ValueError, TypeError):
            typewriter("Invalid input, wrong data type\n")
            continue

        # user input not in available options
        if user_input not in options:
            typewriter("Invalid input, not in available options\n")

    # Return valid user input
    return user_input


# Roll dice from 1 to max roll, 20 if no amount is given
def dice_roll(max_roll=20):
    return random.randint(1, max_roll)


# Return player data based on selected save
def get_save_data(save_data, set_id="P00"):
    # Assign player data
    players_data = save_data.get("PlayerData")

    # Get id from function argument, else "SelectedSave", and 1 if not found
    selected_id = players_data.get("SelectedSave", "P00") if set_id == "P00" else set_id

    # Assign player_data and class_data
    player_data = players_data.get(selected_id, {"Message": "Emtpy :("})

    if player_data == {"Message": "Emtpy :("}:
        typewriter("PLAYER NOT FOUND, QUITTING")
        quit()

    return player_data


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

    # New line at end
    print()


# Save and quit the game
def quit_game(save_data):
    # Update save_data json file
    save_to_json(save_data, "save_data.json")

    # Quit game
    quit()
