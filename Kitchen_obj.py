'''
Pick to Plate - CS 3080 Final Project
Nathaniel Perry
Holds the Start day and number of days and a list of chefs
Will be used to share blacklists and replacements to meals when creating the foodlist, will also contain autoAdd to shopping List
'''
from pathlib import Path
from Chef_obj import Chef
from config import left_just_cent,cursor_cent,width


###############################################################################     Ingredient Class       ###################################################################
class Kitchen:

    #Establishes Kitchen object 
    def __init__(self, name = "Default", startDay = "Sunday", weekLength = 7):
        self.name = name
        self.startDay = startDay
        self.weekLength = weekLength
        self.chefs = []

#------------------------------------------------ Chef methods ---------------------------------------
    #Adds chef to dict
    def addChef(self, chef=None):
        if chef is None:
            chef = Chef()
        elif self.chefs and self.chefs[0].name == "Default":
            del self.chefs[0]
        elif chef in self.chefs:return None
        self.chefs.append(chef)
        

    #Removes chef from list. If no chefs are present, changes to default chef who embodies default settings
    def removeChef(self, rem_chef: Chef,delete_kitch = False):
        self.chefs.remove(rem_chef)
        kit_list = Kitchen.importKitchen()
        found_elsewhere = False

        if kit_list is not None:
            for kit in kit_list:
                if kit.name == self.name:
                    continue
                for chef in kit.chefs:
                    if chef.name == rem_chef.name:
                        found_elsewhere = True
                        print("\n" + f"{rem_chef} is also a cook in {kit.name}!".center(width))
                        print(f"{rem_chef} will be removed from this kitchen, but will still be in the other".center(width) + "\n")
                        break 

        if not found_elsewhere:
            rem_chef.del_file()

        if len(self.chefs) == 0 and not delete_kitch:
            self.addChef()

#------------------------------------------------ File Handeling Methods ---------------------------------------
    """
What the import and export file look like:
    kitchenName             # Name of Kitchen File
    Sunday                  # Start day of shopping list week
    7                       # Number of days in shopping list
    Default                 # Name of chef
    Default2                # Name of nth chef
    """

    @staticmethod
    def importKitchen():
        kitchens = []
        file_dir = Path(__file__).resolve().parent / "Profiles" / "Kitchens"
        if not any(file_dir.iterdir()):
            return kitchens
        
        for kFile in [f for f in file_dir.glob("*.txt") if not f.name.startswith(".")]:
           with open(kFile, "r") as kitchIn:
               name = kitchIn.readline().strip()
               startDay = kitchIn.readline().strip()
               weekLength = int(kitchIn.readline().strip())

               importKitch = Kitchen(name,startDay,weekLength)
               next = kitchIn.readline().strip()

               if next == "":
                   importKitch.addChef()

               while next != "":
                if next == "Default":
                    break
                importKitch.addChef(Chef.importChef(next))
                next = kitchIn.readline().strip()
                
           kitchens.append(importKitch)
        return kitchens

    def exportKitchen(self, old_name=None):
        base_dir = Path(__file__).resolve().parent
        folder_path = base_dir / "Profiles" / "Kitchens"
        folder_path.mkdir(parents=True, exist_ok=True)

        # Remove the old file if the kitchen was renamed
        if old_name and old_name != self.name:
            old_file = folder_path / f"{old_name}.txt"
            if old_file.exists():
                old_file.unlink()

        file_dir = folder_path / f"{self.name}.txt"

        with open(file_dir, "w") as kitchOut:
            kitchOut.write(self.name + "\n")
            kitchOut.write(self.startDay + "\n")
            kitchOut.write(str(self.weekLength) + "\n")
            if len(self.chefs) == 0:
                self.addChef()
                
            for chef in self.chefs:
                kitchOut.write(f"{chef.name}\n")

    def console_remove_chef(self,rem_type = "select", delete_kitch = False):
        if not self.chefs or self.chefs[0].name == "Default":
            print("No Chefs to remove!".center(width))
            return None
        if rem_type == "select":
            self.removeChef(self.chef_selector(),delete_kitch)
        elif rem_type == "all":
            #The [:] makes a shallow copy, since the list is getting deleted as it's iterated over
            for chef in self.chefs[:]:
                self.removeChef(chef,delete_kitch)

    def del_kitch(self):
        base_dir = Path(__file__).resolve().parent
        folder_path = base_dir / "Profiles" / "Kitchens"
        folder_path.mkdir(parents=True, exist_ok=True)

        file_dir = folder_path / f"{self.name}.txt"
        self.console_remove_chef("all",True)
        file_dir.unlink(missing_ok=True)

    def chef_selector(self,mult = False):
        if not self.chefs or self.chefs[0].name == "Default":
            return None
        elif len(self.chefs) == 1: return self.chefs[0]
        for chef in self.chefs:
            print(left_just_cent + f"[{self.chefs.index(chef)+1}]\t{chef.name}\n")
        if mult: print("Select multiple by typing name or number seperated by a comma [1,2,2,1]")
        while True:
            chef_select = input(cursor_cent).lower().strip().split(",")
            chefs_list = []
            for single_chef in chef_select:
                if single_chef.isdigit():
                    single_chef = int(single_chef)-1
                    if 0 <= single_chef < len(self.chefs):
                        chefs_list.append(self.chefs[single_chef])
                    else:
                        print("Not a valid number option!".center(width))

                elif single_chef in list(chef.name.lower() for chef in self.chefs):
                    chefs_list.append(next((chef for chef in self.chefs if chef.name.lower() == chef_select), None))
                else:
                    print("Invalid choice! Enter a number or chef name.".center(width))
            if len(chefs_list) == 1 or mult == False: return chefs_list[0]
            else: return chefs_list


#------------------------------------------------ Testing  ---------------------------------------
if __name__ == "__main__":
    pass
    




