'''
Pick to Plate - CS 3080 Final Project
Nathaniel Perry
ConsoleGUI holds most of the GUI interaction. Some of the GUI functions lead to the other classes as of right now
For example, removing a chef passes to the kitchen class which contains the chefs to remove. May modify this in the future
Also, this will all be depreciated why PySide6 is implemented as the GUI
'''
from Kitchen_obj import Kitchen as kitch
from Chef_obj import Chef
from FoodPlanner import PlannedWeek,PlannedDay
import FoodPlanner as fp
import sys,operator,re
from config import clear_con,width,cursor_cent,left_just_cent,program_title


###############################################################################     Main Menu      ###################################################################
#Main Menu Title, shows the current Kitchen (great for debugging file saving, swapping Kitchens, etc.)
def console_mm_title(curr_kitch:kitch):
    border = "═="*int(((11+len(curr_kitch.name))/2))
    print(border.center(width))
    print(f"Main Menu: {curr_kitch.name}".center(width))
    print(border.center(width))

#Main Menu - Links to the Kitchen Menu, Shopping List maker, and program exit
def main_menu(curr_kitch:kitch):
    while True:
        program_title()
        console_mm_title(curr_kitch)
        print(left_just_cent + "[1] Make Shopping List")
        print(left_just_cent + "[2] Edit Kitchens")
        print(left_just_cent + "[X] Exit Program")
        men_select = input(cursor_cent).lower().strip()
        match men_select:
            case "make shopping list" | "1":
                create_shopping_list(curr_kitch)
            case "edit kitchens" | "2":
                clear_con() #clear_con is clear console, used to refresh the GUI, disable in config to assist in debugging 
                curr_kitch = edit_kitch_menu(curr_kitch)
            case "exit program" | "x":
                clear_con()
                print("\nThank you for using Pick to Plate!\n")
                sys.exit()
            case _:
                print("Not a Valid Entry!".center(width))
        

###############################################################################     Kitchen Menu      ###################################################################
#Kitchen Title holds the title and the name of the current kitchen
def kitch_title(kit_name:str):
    border = "─"*int((14+len(kit_name))/2) + "◆" + "─"*int((14+len(kit_name))/2)
    print(border.center(width))
    print(f"Kitchen Menu: {kit_name}".center(width))
    print(border.center(width))

#kitchen menu allows the user to modify all kitchen settings and links to the chef menu
def edit_kitch_menu(selected_kit:kitch = None):
    og_name = selected_kit.name
    while True:
        program_title()
        kitch_title(selected_kit.name)
        print(left_just_cent +"[1] Swap Active Kitchen")
        print(left_just_cent +"[2] Add Kitchen")
        print(left_just_cent +"[3] Remove Kitchen\n")

        print(left_just_cent +"[4] Change Name")
        print(left_just_cent +"[5] Change Start Day")
        print(left_just_cent +"[6] Change Number of days")
        print(left_just_cent +"[7] Edit Chefs")
        print(left_just_cent +"[X] Back to Main Menu")
        menu_select = input(cursor_cent).lower().strip()
        match menu_select:
            case "1" | "swap active kitchen":
                clear_con()
                selected_kit,og_name = kitch_swap(selected_kit,og_name)
            case "2" | "add kitchen":
                clear_con()
                selected_kit,og_name = kitch_swap(selected_kit,og_name,createKitch())
            #Remove Kitchen allows the current kitchen to be removed, will automatically swap to the next available,
            #if more than one it will go to kitchen selector, if none availble, will go to default Kitchen
            case "3" | "remove kitchen":
                clear_con()
                kit_list = kitch.importKitchen() or []

                if len(kit_list) <= 1:
                    kitch.del_kitch(selected_kit)
                    selected_kit = kitch()
                    og_name = selected_kit.name  # Keep og_name synced with the new default kitchen
                else:
                    target = kit_select()
                    if target:
                        kitch.del_kitch(target)
                        # Compare names instead of object instances
                        if target.name == selected_kit.name:
                            selected_kit, og_name = kitch_swap(selected_kit, og_name, save=False)
            case "4" | "change name":
                clear_con()
                #Keeping og_name the same will tell the file export to delete the old file
                selected_kit.name = console_rename()
            case "5" | "change start day":
                selected_kit.startDay = console_strt_day()
            case "6" | "change number of days":
                selected_kit.weekLength = console_num_days()
            case "7" |"edit chefs":
                clear_con()
                edit_chef_menu(selected_kit.chef_selector(),selected_kit)
            case "back to main menu" | "x":
                clear_con()
                selected_kit.exportKitchen(og_name)
                return selected_kit
            case _:
                print("Invalid Input!".center(width))

#Kitchen swap will swap the kitchen and og_name of the current kitchen in the menu
#Turning save to false ensures clean removal of current kitchen while swapping to another kitchen
def kitch_swap(current_kitch:kitch,og_name,swap_kitch:kitch = None,save = True):
    if save:
        current_kitch.exportKitchen(og_name)
    if swap_kitch is None:
        new_select = kit_select()
    else: new_select = swap_kitch
    if new_select is not None:
        current_kitch = new_select
        og_name = current_kitch.name
    return current_kitch,og_name

#Method to fill all Kitchen variables via GUI as desired
#This method will be called by new_kitch which is called if importKitchens finds no files
def createKitch():
    kit_name = console_rename()
    strt_day = console_strt_day()
    num_days = console_num_days()
    made_kitch = kitch(kit_name,strt_day,num_days)

    while True:
        try:
            print(f"Would you also like add a Chef to {made_kitch.name}?".center(width))
            print("[Yes]    [No]".center(width))
            print(left_just_cent +"Your Chef profile holds:")
            print(left_just_cent +"  - Food Preferences")
            print(left_just_cent +"  - Ingredient replacements")
            print(left_just_cent +"  - Blacklisted foods")
            create_chef = input(cursor_cent).lower().strip()
            #Calls to create chef to add if desired
            if not create_chef in {"yes","no"}:
                raise ValueError("Incorrect Input, Please enter Yes or No".center(width))
        except ValueError as e:
            print(f"Invalid input: {e}. Please enter Yes or No".center(width))
        else: break
    if create_chef == "no":
        made_kitch.exportKitchen()
        return made_kitch
    if create_chef == "yes":
        #kitchen is passed to create chef to save both files once a chef is made,
        #ensures that the kitchen file connects to the assosiated chef made via this method
        return createChef(made_kitch,True)

#If the import kitchen finds no files, it'll ask a user to create a new kitchen
def new_kitch():
    while True:
        try:
            print("No Kitchen Found! Would you like to create a kitchen?".center(width))
            print(left_just_cent +"A Kitchen holds:")
            print(left_just_cent +" -The start day for your shoping list")
            print(left_just_cent +" -How many days you shop for")
            print(left_just_cent +" -The chefs in your kitchen")
            print("\n"+"[Yes]\t[No]".center(width))
            to_create = input(cursor_cent).lower().strip()
            if not to_create in {"yes","no"}:
                raise ValueError("Incorrect Input, Please enter Yes or No".center(width))
        except ValueError as e:
            print(f"Invalid input: {e}. Please enter Yes or No".center(width))
        else: break
    if to_create == "no":
        def_kitch = kitch()
        def_kitch.exportKitchen()
        return def_kitch
    if to_create == "yes":
        return createKitch()

#Displays the Kitchens the user can select from to change to, returns the kitchen
def kit_select(selected_kitch:kitch = None):
    if not selected_kitch:
        kit_list = kitch.importKitchen()
        if not kit_list:
            print("No kitchens found.".center(width))
            return None
        if len(kit_list) == 1: return kit_list[0]

        if len(kit_list) > 1:
            print("What Kitchen would you like to select:".center(width))
            for idx, kit in enumerate(kit_list, start=1):
                print(left_just_cent + f"[{idx}] {kit.name}")

            while True:
                choice = input(cursor_cent).lower().strip()
                if choice.isdigit():
                    idx = int(choice) - 1
                    if 0 <= idx < len(kit_list):
                        return kit_list[idx]
                    print("Not a valid number option!".center(width))
                else:
                    match = next((kit for kit in kit_list if kit.name.lower() == choice), None)
                    if match:
                        return match
                    print("Kitchen not found!".center(width))
    return selected_kitch

#Renames the Kitchen
#TO DO - make sure user cannot name a kitchen the same as another and overwrite it
def console_rename():
    while True:
        print("What do you want to name the kitchen?".center(width))
        kit_name = input(cursor_cent).title().strip()
        if kit_name == "Default": print("Kitchen name cannot be Default!".center(width))
        if  any(char in {"/","<",">","|","?","*"} for char in kit_name):
            print("An invalid symbol was entered! Please enter a valid Kitchen Name".center(width))
        else:return kit_name

#Console interface to change Kitchen start day
def console_strt_day():
    while True:
        print("What day do you want your shopping list to start on?".center(width))
        strt_days = input(cursor_cent).lower().strip()
        if strt_days not in {"monday","tuesday","wednesday","thursday","friday","saturday","sunday"}:
            print("Please type the full day of the week you want the list to start on".center(width))
        else:return strt_days

#Console interface to change number of days the shopping list will generate
def console_num_days():
    while True:
        try:
            print("How many days do you want to shop for?".center(width))
            num_days = int(input(cursor_cent))
        except ValueError as e:
            print(f"Invalid input: {e}. Please enter a whole number".center(width))
        else: return num_days

###############################################################################     Chef Menu      ###################################################################
#Shows the Chef title and current chef selected
def chef_menu_title(cur_chef_name):
    if cur_chef_name is None: cur_chef_name = "Default"
    border = "⋆⋅"*int((12+len(cur_chef_name))/2)
    print(border.center(width))
    print(f"Chef Menu: {cur_chef_name}".center(width))
    print(border.center(width))

#Chef Menu holds all of the changes you can make to the chef object, with the ability to swap and delete
#If the kitchen only has a default chef then this will ask you to create a chef before the menu is available
def edit_chef_menu(selected_chef:Chef,selected_kit:kitch):
    if selected_chef is not None:
        og_name = selected_chef.name
    else:
        print("You can't edit a chef you don't have!".center(width))
        selected_chef,og_name = chef_swap(selected_kit,selected_chef,"Default",createChef(selected_kit))
    while True:
        program_title()
        chef_menu_title(selected_chef)
        print(left_just_cent + "[1] Swap Selected Chef")
        print(left_just_cent + "[2] Add Chef")
        print(left_just_cent + "[3] Remove Chef\n")

        print(left_just_cent + "[4] Change Name")
        print(left_just_cent + "[5] Change Dietary Preferences")
        print(left_just_cent + "[6] Change Ingredient Replacements")
        print(left_just_cent + "[7] Change Blacklisted Foods")
        print(left_just_cent + "[X] Exit")
        menu_select = input(cursor_cent).lower().strip()
        match menu_select:
            case "1" | "swap selected chef":
                clear_con()
                selected_chef,og_name = chef_swap(selected_kit,selected_chef,og_name)
            case "2" | "add chef":
                clear_con()
                selected_chef,og_name = chef_swap(selected_kit,selected_chef,og_name,createChef(selected_kit))
            case "3" | "remove chef":
                clear_con()
                selected_kit.console_remove_chef()
            case "4" | "change name":
                selected_chef.name = console_name_select()
            case "5" | "change dietary preference":
                clear_con()
                console_meat_pref(selected_chef.meatPref)
                if console_yn_select("Are you lactose Intolerant?"):
                    selected_chef.is_dairy_free = True
                else: selected_chef.is_dairy_free = False
                selected_chef.exportChef(og_name)
            case "6" | "change ingredient replacements":
                clear_con()
                console_ingred_change(selected_chef.replaceIngred)
            case "7" | "change blacklisted foods":
                clear_con()
                console_change_blklist(selected_chef.mealBlacklist)
            case "x" | "exit":
                clear_con()
                selected_chef.exportChef(og_name)
                return None
            case _:
                print("Invalid Input!")
        clear_con()

#Allows the user to swap chefs either by passing another chef, or by using the chefselector method
def chef_swap(current_kitch:kitch,current_chef:Chef,og_name,swap_chef:Chef = None):
    if current_chef is not None:
        current_chef.exportChef(og_name)
    if swap_chef is None:
        new_select = current_kitch.chef_selector()
    else: new_select = swap_chef
    if new_select is not None:
        current_chef = new_select
        og_name = current_chef.name
    return current_chef,og_name

#Console class to create a chef using the GUI
def createChef(made_kitch:kitch,return_kitch:bool = False):
    chef_name = console_name_select(made_kitch.chefs)
    new_chef = Chef(chef_name)

    console_meat_pref(new_chef.meatPref)

    if console_yn_select("Are you lactose Intolerant?"):
       new_chef.is_dairy_free = True

    made_kitch.addChef(new_chef)
    new_chef.exportChef(new_chef.name)
    clear_con()
    print("Awesome! Your profile is set up! You can add any ingredient replacements or blacklist meals later!".center(width))

    if not return_kitch:
        made_kitch.exportKitchen()
        return new_chef
    else: return made_kitch

#Converts a dictionary of value-weight pairings to a bar scale of the weights
def display_perc_dicts(instance_dict):
    for key,value in instance_dict.items():
        filled_bar = round(value/5)
        empty_bar = 20 - filled_bar
        bar = "▮"*filled_bar + "▯"*empty_bar
        if value > 0:
            days = round(100 / value)
            chance_days = "Every day" if days == 1 else f"1 in every {days} days"
        else: chance_days = ""

        print(f"{left_just_cent}{key:<8} {value:>5}%  {bar} {chance_days}")
            
#This method takes % changes and updates the rest of the weights in the dictionary to keep the total value at 100%
def update_percent(instance_dict, key, oper, value):
    key = key.title()
    target_dict = instance_dict
    total = sum(target_dict.values())  # Usually 100

    #Converts string operators entered from the GUI into actual operations
    operators = {"+": operator.add,"-": operator.sub,"=": lambda _, v: v}

    #converts the old value to the new value, then provides the difference and new total to redistribute
    old_val = target_dict[key]
    new_val = max(0, min(total, operators[oper](old_val, value)))
    diff = new_val - old_val
    other_total = total - old_val
    
    target_dict[key] = new_val
    
    if other_total > 0:
        for meat in target_dict:
            if meat != key:
                share = target_dict[meat] / other_total
                target_dict[meat] = round(target_dict[meat] - (diff * share))
    else:
        other_keys = [m for m in target_dict if m != key]
        for meat in other_keys:
            target_dict[meat] = round(-diff / len(other_keys))

    #This ensures the values add up to 100, if it's not, then weights are corrected
    drift = total - sum(target_dict.values())
    if drift != 0:
        other_keys = [m for m in target_dict if m != key]
        if other_keys:
            largest_other = max(other_keys, key=lambda m: target_dict[m])
            target_dict[largest_other] += drift

#Console renames the chef
def console_name_select(chef_list:list = None):
    while True:
        print("What's your name Chef?".center(width))
        chef_name = input(cursor_cent).lower().strip()
        if  any(char in {"/","<",">","|","?","*"} for char in chef_name):
            print("An invalid symbol was entered! Please enter a valid Name")
        elif chef_list and chef_name in chef_list:
            print("Invalid name! A Chef with that name is already in the Kitchen!".center(width))
        else:return chef_name

#Standard Yes/No question method, converts answer to a boolean
def console_yn_select(yn_question:str):
    while True:
        try:
            print(yn_question.center(width))
            print("[Yes]\t[No]".center(width))
            is_ans = input(cursor_cent).lower().strip()
            if not is_ans in {"yes","no"}:
                raise ValueError("Incorrect Input, Please enter Yes or No".center(width))
        except ValueError as e:
            print(f"Invalid input: {e}. Please enter Yes or No".center(width))
        else: 
            is_ans = True if is_ans == "yes" else False
            return is_ans

#Displays the bar-chart of the weights and collects the changes to pass to the update_percent method
def console_meat_pref(chef_meat_pref:dict):
    print("Here are the current percentages for Meats:".center(width) + "\n")
    display_perc_dicts(chef_meat_pref)
    valid_meat = {pref.lower() for pref in chef_meat_pref.keys()}
    valid_operand = {"=", "+", "-"}
    while True:
        print("What do you want to change?\t[meat name (=/+/-) #]".center(width))
        print("Type [X] to save changes and move on.".center(width))
        meatchange =  list(input(cursor_cent).lower().split())
        if "x" in meatchange: break
        elif len(meatchange) != 3 or meatchange[0] not in valid_meat or meatchange[1] not in valid_operand or not meatchange[2].isdigit():
            print("Invalid Input! Please format like [pork + 10] or [beef = 30]".center(width))
        else:
            meat,operand,val = meatchange
            update_percent(chef_meat_pref,meat,operand,int(val))
            display_perc_dicts(chef_meat_pref)

#Console method to update the ingredient replacement dictionary
def console_ingred_change(repdict:dict):
    while True:
        if repdict:
            print(left_just_cent + "Here are the current ingredient replacements:")
            for key,value in repdict.items():
                print(left_just_cent + f"{key:<10}\t------->\t{value}\n")
        else: print("No Ingredient Replacements yet".center(width))
        print("[add pork to beef] [delete pork] [change pork replace to ham] [X] Exit".center(width))
        print("What would like to do?".center(width))
        user_entry = input(cursor_cent).lower().strip()

        #Breaks down the string entered to interpet action requested and parse dictionary keys vs. values
        if re.fullmatch(r"x|exit", user_entry):
            break
        if user_entry.startswith("add"):
            user_entry = user_entry.replace("add ","")
            user_entry = user_entry.split("to")
            Chef.change_ingred(repdict,user_entry[0].strip(),user_entry[1].strip(),"add")
        elif user_entry.startswith("delete"):
            user_entry = user_entry.replace("delete ","")
            Chef.change_ingred(repdict,user_entry.strip(),None,"delete")
        elif user_entry.startswith("change"):
            user_entry = user_entry.replace("change ","")
            user_entry = user_entry.replace("replace","")
            user_entry = user_entry.split("to")
            Chef.change_ingred(repdict,user_entry[0].strip(),user_entry[1].strip(),"replace")

#Console method to add or remove from the blacklist
#What exactly it means to be blacklisted is still in-progress, does it apply to only the ingredients in a recipe, or to the name as well
#For example, if I blacklist pickles, all recipes with pickles will be removed, but instead the ingredient could be removed unless it's
#core to the recipie i.e pickles on a hamburger recipe vs. making homemade pickles
def console_change_blklist (blklist:list):
    while True:
        if blklist:
            print(left_just_cent + "Here are the current blacklisted foods:")
            for food in blklist:
                print(f"\t{food}".center(width) + "\n")
        else: print(left_just_cent + "No Blacklisted foods found\n")
        print("[add pork] [delete pork] [X] Exit".center(width))
        print("What would like to do?".center(width))
        user_entry = input(cursor_cent).lower().strip()
        if re.fullmatch(r"x|exit", user_entry):
            break
        if user_entry.startswith("add"):
            user_entry.replace("add ","")
            blklist.extend(user_entry)
        if user_entry.startswith("delete"):
            user_entry.replace("delete ","")
            blklist.remove(user_entry)

###############################################################################     Week Planning       ###################################################################
#Contains the order of logic required to make a shopping List - will likely lead to a menu in the future
def create_shopping_list(curr_kitch:kitch):
    new_week = fp.PlannedWeek(curr_kitch)
    new_week.max_hours_list = console_ask_hours(new_week)
    new_week.chef_per_day = console_ask_chefs(curr_kitch)
    clear_con()
    program_title()
    new_week.create_plan_days()
    new_week.fill_plan_foods()
    new_week.print_week()
    print("\n" + "Thank you for using Pick to Plate!".center(width))
    print("End of the program for now! In the future you'll be able to:".center(width))
    print("  - Swap, reroll, or customize recipes".center(width))
    print("  - Add misc items to grab, or automatic, reocurring gets!".center(width))
    print("  - Add for food types, like desserts, drinks, and snacks".center(width))
    sys.exit()

#Asks the user what pm hours they're working to help determine time allowed for cooking.
#May have option in the future for a regular schedule to be set per chef, so this doesn't need to be re-entered for a normal 9-5 
def console_ask_hours(plan_week:PlannedWeek):
    while True:
        clear_con()
        program_title()
        console_display_hor(plan_week.week_dates,plan_week.day_list)
        print("\n" + "What times do you get home? (assumes PM)".center(width))
        print("[8:00,free,3] (means Monday at 8pm, Tuesday don't worry about it, Wednesday at 3pm - ex if 3 day week started on Monday)".center(width))

        work_times = input(cursor_cent).split(",")
        if len(work_times) != len(plan_week.week_dates):
            print("Please enter times for all days seperated by commas, including those free".center(width))
        else:
            clear_con()
            console_display_hor(plan_week.week_dates,plan_week.day_list,work_times)
            times_correct = console_yn_select("\n" + "Do the times above look correct?".center(width))
            if times_correct: return max_cook_time_convert(work_times)

#Displays the days calculated based on information from the PlannedWeek, will also display working hours
def console_display_hor(dates_list,day_list,work_time = None):
    all_dates = f"".join(f"{dates:<14}" for dates in dates_list)
    all_day = f"".join(f"{day:<14}" for day in day_list)
    print("\n" + f"{all_dates}".center(width))
    print(f"{all_day}".center(width))

    if work_time is not None:
        all_times = f"".join(f"{times + "pm":<14}" for times in work_time)
        print(f"{all_times}".center(width))

#converts 12:00pm-11:59pm hours string into max cooking times based on an equation
#may find a way in the future to make this user-editable
def max_cook_time_convert(pm_hours:list[str]):
    x_times = []
    for hour in pm_hours:
        hour = hour.strip().lower()
        if ":" in hour:
            hours,minutes = hour.split(":")
            if hours == "12": hours = "0"
            x_times.append(int(hours) + (int(minutes)/60))
        else:
            if hour in ("12", "free"): hour = "0"
            x_times.append(int(hour))

    max_cook_time = []
    #Uses a non-linear slope to convert time to max_cook time then rounded in 15 minute increments
    #Example: 8pm (8) converts to 30 minute cook time, 5:30pm (5.5) converts to 90 minutes
    #current max is 5.25 hours, min is 15 minutes
    for x in x_times:
        max_time = 3.855912 + (309.476 - 3.855912)/(1 + (x/4.274813)**4.079218)
        max_time = round(max_time/15)*15
        if max_time == 0: max_time = 15
        max_cook_time.append(max_time)

    return max_cook_time

#If the kitchen has more than one chef, will ask for which chefs are cooking on which days.
def console_ask_chefs(curr_kitch:kitch):
    if curr_kitch.chefs is None or len(curr_kitch.chefs) == 0:
        return [Chef()]* curr_kitch.weekLength
    if len(curr_kitch.chefs) == 1:
        return [curr_kitch.chefs[0]]* curr_kitch.weekLength
    while True:
        print("Select the Chefs you want to cook on which day".center(width))
        chefs_list = curr_kitch.chef_selector(mult=True)
        if len(chefs_list) != curr_kitch.weekLength:
            print("Please select Chefs for all days".center(width))
        else: return chefs_list