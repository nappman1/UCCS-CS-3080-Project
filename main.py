'''
Pick to Plate - CS 3080 Final Project
Nathaniel Perry
Used to start the main program
'''
from Kitchen_obj import Kitchen as kitch
import ConsoleGUI as con
from pathlib import Path
from config import clear_con


###############################################################################     PROGRAM START       ###################################################################
if __name__ == "__main__":
    clear_con()
    kitchen_list = kitch.importKitchen()

    #If no kitchen files are found, will prompt the user to create a new kitchen
    if not kitchen_list:
        kitchen_list = [con.new_kitch()]

    #If only one kitchen is found, use that kitchen
    if len(kitchen_list) == 1:
        curr_kitch = kitchen_list[0]

    #If multiple files are found, use the most recent one
    else:
        file_dir = Path(__file__).resolve().parent / "Profiles" / "Kitchens"
        newest_file = max(file_dir.glob("*.txt"), key=lambda file: file.stat().st_mtime)
        curr_kitch = next((k for k in kitchen_list if k.name == newest_file.stem), kitchen_list[0])

    con.main_menu(curr_kitch)


