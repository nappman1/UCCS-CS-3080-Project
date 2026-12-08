'''
Pick to Plate - CS 3080 Final Project
Nathaniel Perry
The Food planner controls the organization of the information from the kitchen and chefs and organizes it for the search.
'''
from itertools import cycle, islice
from datetime import date,timedelta
from fractions import Fraction
import Kitchen_obj as kitch
from Chef_obj import Chef
import RecipeSearch as rs
from config import shopping_list_spacing

#The date and timedelta work off of 0-6 index of the weekdays, so this list is matched to that
alldays_list = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
today = date.today()

#Converts the starting day and number of days to a list of day strings
def planned_days(start_day, num_days):
    start_index = alldays_list.index(start_day.title())
    return islice(cycle(alldays_list), start_index, start_index + num_days)

#Converts the days to upcoming dates (including today)
def get_upcoming_date(day_name, reference_date=None):
    if reference_date is None:
        reference_date = date.today()
    target_idx = alldays_list.index(day_name.title())
    days_ahead = (target_idx - reference_date.weekday()) % 7
    return reference_date + timedelta(days=days_ahead)

def next_weekday(start_date, *target_weekdays):
    if isinstance(start_date, str):
        start_date = get_upcoming_date(start_date)

    dates_ahead = []
    current_date = start_date

    for target_day in target_weekdays:
        if isinstance(target_day, str):
            target_day = alldays_list.index(target_day.title())

        num_days_ahead = (target_day - current_date.weekday()) % 7
        current_date = current_date + timedelta(days=num_days_ahead)
        dates_ahead.append(current_date.strftime("%d/%m"))

    return dates_ahead

###############################################################################     PlannedWeek Class       ###################################################################
#PlannedWeek asks for the remaining variable information needed from the user to create the shopping list
#All information is zipped and passed to their respective PlannedDays
class PlannedWeek ():

    def __init__(self,curr_kitch:kitch):
        self.curr_kitch = curr_kitch
        self.day_list = list(planned_days(curr_kitch.startDay, curr_kitch.weekLength))
        self.week_dates = next_weekday(curr_kitch.startDay, *self.day_list)
        self.max_hours_list = [] #Populated via console
        self.chef_per_day = [] #Populated via console

    #Once the hours_list and chefs are determined this method creates the PlannedDays
    def create_plan_days(self):
        week_data = zip(self.day_list,self.week_dates,self.chef_per_day,self.max_hours_list)
        self.plan_day_list = []
        for day in week_data:
            self.plan_day_list.append(PlannedDay(*day))

    #Calls the search function to fill the recipes in the PlannedDay
    #Note: Was thinking of multi-threading this, but keeping the days in order seemed problematic
    def fill_plan_foods(self):
        for day in self.plan_day_list:
            day.pre_filt_search = rs.MealSearcher(day.assigned_chef)
            meat_pref = day.assigned_chef.meatPref
            planned_food = rs.meal_search(day.pre_filt_search.pre_filtered_df,time_req = day.time_req,recipe_tag = Chef.return_weight_pref(meat_pref))
                
            day.planned_food = planned_food[0]

    #Prints the Shopping List to the console, will likely be converted to a print method
    def print_week(self):
        for day in self.plan_day_list:
            plan_food = day.planned_food
            print(f"{shopping_list_spacing}{day:Basic}")
            print(f"{shopping_list_spacing}" + "-"*len(f"{day:Basic}"))
            for ingred_info in plan_food.ingredList:
                num,unit,name = ingred_info
                format_ingredients(num,unit,name)
            print("\n")

#Reformats the ingredients for printing
def format_ingredients(num:float,unit:str,name:str):
    num = decimal_to_mixed(num)
    unit = unit.strip()
    unit_str = f"{unit} " if unit and unit.lower() != "whole" else ""
    print(f"{shopping_list_spacing}  ·{num} {unit_str}{name.strip()}")

#converts floats to mixed fraction strings
def decimal_to_mixed(num):
    # Convert to a reduced fraction (limit_denominator prevents float precision issues)
    frac = Fraction(num).limit_denominator()

    # Separate the whole number from the remainder
    whole, remainder = divmod(frac.numerator, frac.denominator)

    # Format the output cleanly
    if whole == 0 and remainder == 0:
        return "0"
    elif whole == 0:
        return f"{remainder}/{frac.denominator}".strip()
    elif remainder == 0:
        return str(whole).strip()
    else:
        return f"{whole} {remainder}/{frac.denominator}".strip()

###############################################################################     PlannedDay Class       ###################################################################
#Holds all the information for an individual day
#Note: Will be used more in the future when a user wants to change something about their day.
class PlannedDay ():
    def __init__(self,day_name,day_date,assigned_chef,time_req):
        self.day_name = day_name
        self.day_date = day_date
        self.assigned_chef = assigned_chef
        self.time_req = time_req
        self.pre_filt_search = None
        self.planned_food = None

    def __format__(self, format_spec):
        if format_spec == "Basic":
            return f"{self.day_name}: {self.planned_food}"
        if format_spec == "Info":
            return f"{self.day_date} {self.day_name} {self.assigned_chef} {self.time_req} {self.planned_food}"

