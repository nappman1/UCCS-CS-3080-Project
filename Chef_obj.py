'''
Pick to Plate - CS 3080 Final Project
Nathaniel Perry
Chef_obj file holds the chef object, as well as the file import (load) and export (save) functions
'''
from pathlib import Path
import random

###############################################################################     Chef Class      ###################################################################
class Chef:
    def __init__(self, name = "Default"):
        folder_dir = Path(__file__).resolve().parent / "Profiles" / "Chefs"
        self.file_dir = folder_dir / f"{name}.txt"
        self.name = name
        self.is_dairy_free = False
        self.meatPref = {"Pork":25,"Beef":20,"Meat":20,"Turkey":10,"Fish":5,"Chicken":10,"Non-Meat":10}
        self.mealTypePref = {}#This will be used later, not implemented yet
        self.replaceIngred = {}
        self.mealBlacklist = []

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.name

    def __len__(self):
        return len(self.name)

    #This method converts the key:weight values into a correctly weighted return value
    @staticmethod
    def return_weight_pref(pref_dict:dict,num = 1):
        return random.choices(population=list(pref_dict.keys()),weights=list(pref_dict.values()),k=num)[0]

#------------------------------------------------ Name Methods -----------------------------------------------
    def changeName (self, name, Kitchen):
        Kitchen.removeChef(self)
        self.name = name
        Kitchen.addChef(self)

    def setMeatPref(self,key,value):
        self.meatPref[key] = value

#------------------------------------------------ Meal Type Preference Methods -------------------------------
    def setmealTypePref (self, mealType, weight):
        self.mealTypePref[mealType] = weight      

#------------------------------------------------ File Handeling Methods ---------------------------------------
    """
What the file import and export looks like:
    True                                    # The Lactose intolerace bool
    Pork,1                                  # The Meat preference Dictionary 
    Meal Type Pref:                         # List Seperation
    Resturant,2                             # Meal Type Preference Dictionary
    Ingredient Replacements:
    Tomato,Cherry Tomato                    # Ingredient Replacement Dictionary
    Blacklisted Meals:
    Baked Beans                             # Blacklisted Food List
    """
    @staticmethod
    def importChef (name):
        folder_dir = Path(__file__).resolve().parent / "Profiles" / "Chefs"
        file_dir = folder_dir / f"{name}.txt"

        with open(file_dir, "r") as chefIn:
            importChef = Chef(name)

            importChef.is_dairy_free = True if chefIn.readline().strip() == "True" else False
            next = chefIn.readline().strip()
            
            while next != "Meal Type Pref:":
                meat,weight = next.split(',')
                importChef.setMeatPref(meat,int(weight))
                next = chefIn.readline().strip()

            if next == "Meal Type Pref:":
                next = chefIn.readline().strip()

            while next != "Ingredient Replacements:":
              importChef.setmealTypePref(*next.split(','))
              next = chefIn.readline().strip()

            next = chefIn.readline().strip()
                
            while next != "Blacklisted Meals:":
             key,value = next.split(',')
             importChef.change_ingred(importChef.replaceIngred,key,value,"add")
             next = chefIn.readline().strip()

            next = chefIn.readline().strip()
                
            while next != "":
              importChef.mealBlacklist.extend(next)
              next = chefIn.readline().strip()

        return importChef

    #File deletion method for the chef file
    def del_file(self):
        self.file_dir.unlink(missing_ok=True)

    #Exports the Chef Object, uses the old_name to make sure the prior file is deleted if the chef is renamed
    def exportChef(self,old_name = None):
        base_dir = Path(__file__).resolve().parent
        folder_path = base_dir / "Profiles" / "Chefs"
        folder_path.mkdir(parents=True, exist_ok=True)

        # Remove the old file if the kitchen was renamed
        if old_name and old_name != self.name:
            old_file = folder_path / f"{old_name}.txt"
            if old_file.exists():
                old_file.unlink()
        
        self.file_dir = folder_path / f"{self.name}.txt"
    
        with open(self.file_dir,"w") as chefOut:
          chefOut.write(f"{self.is_dairy_free}\n")
          
          for key,value in self.meatPref.items():
            chefOut.write(f"{key},{value}\n")

          chefOut.write("Meal Type Pref:\n")

          for key,value in self.mealTypePref.items():
             chefOut.write(f"{key},{value}\n")

          chefOut.write("Ingredient Replacements:\n")
        
          for key,value in self.replaceIngred.items():
             chefOut.write(f"{key},{value}\n")

          chefOut.write("Blacklisted Meals:\n")

          for meal in self.mealBlacklist:
             chefOut.write(f"{meal}\n")

    #Used to import the replacement ingredient dictionary, may move 
    @staticmethod
    def change_ingred(dict,key,value,change_type):
        if change_type in {"add","replace"}:
            dict[key] = value
        if change_type == "delete":
            del dict[key]

    
