'''
Pick to Plate - CS 3080 Final Project
Nathaniel Perry
config file holds configuration for GUI right now, will eventually hold the Kitchen and Chef default settings
'''
import subprocess,shutil

width = shutil.get_terminal_size().columns
left_just_cent = " "*int(width/2.2)
shopping_list_spacing = " "*int(width/2.27)
cursor_cent = " "*int((width/2))
def clear_con ():
    subprocess.run('cls', shell=True)
    


def program_title():
    print("╔══════ ◈◆◈◆◈◆◈◆◈ ══════╗".center(width))
    print("Pick to Plate".center(width))
    print("╚══════ ◈◆◈◆◈◆◈◆◈ ══════╝".center(width) + "\n")

if __name__ == "__main__":
    program_title()