'''
Pick to Plate - CS 3080 Final Project
Nathaniel Perry
Recipe Search uses the sets and dataframes from DBHandling to complete multi-variable searches and applies filters to get a recipe
'''
import DBHandling as db
from Chef_obj import Chef
import pandas as pd
import random,operator,re

#Setting the dataframes and sets from the DBHandling
book_repo = db.BookRepository()
book_df = book_repo.load_book_df()
book_set = book_repo.load_book_set()
master_df = book_df #will concat df as they are added, or just import the master df from DBHandeling in the future
master_set = set()
master_set = master_set | book_set #Add more sets as more recipe types get made
food_types = {"Dinner","Dessert","Snack"}

#Makes sets by food
#Not really used right now, might be OBE by MealSearcher
books_by_food_type = {}
master_by_food_type = {}

for types in food_types:
    books_by_food_type[types] = set(food for food in book_set if food.category == types)
    master_by_food_type[types] = set(food for food in master_set if food.category == types)

###############################################################################     MealSearcher Class       ###################################################################
#The MealSearcher is passed the chef so the replacements and blacklists can be applied, so most of the rest of the searching can be handled in Dataframes
class MealSearcher():
    def __init__(self,filt_chef:Chef):
        pre_filtered_set = master_set.copy()
        replace_dict = filt_chef.replaceIngred
        meal_blklist = filt_chef.mealBlacklist
        all_meats = filt_chef.meatPref.copy()
        all_meats.pop("Non-Meat") #Removes Non-Meat, so it isn't checked as a possible tag
        meat_pref_key = list(all_meats.keys())
        meat_str = "|".join(re.escape(meat) for meat in meat_pref_key)

        #Filters for Ingredient Replacements
        for meal in pre_filtered_set:
            for ingred_to_replace,ingred_replacement in replace_dict.items():
                meal.replaceIngred(ingred_to_replace,ingred_replacement)

        #Filters for name of a meal and removes from the search pool if it matches the blacklist entry
        #This will have to be clarified in the future what it means for something to be blacklisted
        for meal in pre_filtered_set:
            if meal.name in meal_blklist:
                pre_filtered_set.discard(meal)
        chef_parse = db.FileParse()
        self.pre_filtered_df = pd.DataFrame(chef_parse._recipe_df_by_row(pre_filtered_set,"All","Standard","old"))

        #Filters out all meat if Non-Meat is set to 100 (vegetarian)
        if filt_chef.meatPref["Non-Meat"] == 100:
            self.pre_filtered_df = self.pre_filtered_df[~self.pre_filtered_df["Recipe_Tags"].str.contains(meat_str, case=False, na=False)]

        #Removes all recipes tagged with dairy
        if filt_chef.is_dairy_free:
            self.pre_filtered_df = self.pre_filtered_df[~self.pre_filtered_df["Recipe_Tags"].str.contains("Dairy", case=False, na=False)]

#Passes the arguments straight to the dataframe filter functions. All the dataframe functions are completed before set ones to ensure efficiency
#Since the ingredients are not constant across columns (i.e some recipes have 3 ingredients, others have 5) they are handled better by the sets then the Dataframe
def meal_search(df_to_use:pd.DataFrame = None,time_req = None,portion = None,recipe_name = None,recipe_tag = None,ingredient = None,food_type = "Dinner",amount = 1):
 
  filtered_df = master_df if df_to_use is None else df_to_use

  if food_type is not None:
    ft_list = [food_type] if isinstance(food_type, str) else food_type
    filtered_df = filtered_df[filtered_df["Food_Type"].isin(ft_list)]

  if time_req is not None:
    filtered_df = filtered_df[filtered_df["Time"] <= time_req]

  if portion is not None:
    filtered_df = filtered_df[filtered_df["Portion"] == portion]

  if recipe_name is not None:
    names = [recipe_name] if isinstance(recipe_name, str) else recipe_name
    pattern = "|".join(re.escape(n) for n in names)
    filtered_df = filtered_df[
        filtered_df["Recipe_Name"].str.contains(pattern, case=False, na=False)
    ]

  if recipe_tag is not None:
    if recipe_tag != "Non-Meat":
        tags = [recipe_tag] if isinstance(recipe_tag, str) else recipe_tag
        pattern = "|".join(re.escape(t) for t in tags)
        filtered_df = filtered_df[filtered_df["Recipe_Tags"].str.contains(pattern, case=False, na=False)]
    else:
        filtered_df = filtered_df[~filtered_df["Recipe_Tags"].str.contains("Meat|Fish", case=False, na=False)]


  make_new_set = db.FileParse()
  filtered_set = make_new_set.parse_df(filtered_df, file_type="Exists")

  if ingredient is not None:
    ingred_target = ingredient.lower()
    filtered_set = {meal for meal in filtered_set if any(ingred_target in item[2].lower() for item in meal.ingredList)}

  results = tuple(filtered_set)
  return random.sample(results, k=min(amount, len(results)))
    
#This was the original set-only search to be used, will likely be deleted or modified -
#Right now the currently used search does not have the ability to modify the operators for value-based searches, but this does
def single_var_search(instance_var,var_to_find,compare = "==",food_type = "All",recipe_type = "All",amount = 1):
    if instance_var in {"bookNum","pageNum"}: recipe_type = "Book"
    
    match recipe_type:
        case "Book":
            search_set = book_set
        case "All":
            search_set = master_set
    if not food_type == "All":
        search_set = search_set & set(food for food in search_set if food.category == food_type)

    attr_instance = getattr(next(iter(search_set)),instance_var)

    if isinstance(attr_instance,str):
        var_to_find = var_to_find.lower()
        search_set = {food for food in search_set if getattr(food,instance_var).lower() == var_to_find}

    if isinstance(attr_instance,set):       
        search_set = {food for food in search_set if var_to_find in getattr(food,instance_var).lower()}

    if isinstance(attr_instance,list): 
            search_set = {food for food in search_set if any(var_to_find in ingred[2].lower() for ingred in food.ingredList)}

    operators = {"==": operator.eq,">": operator.ge,"<": operator.le}

    if isinstance(attr_instance, int) and compare in operators:
        operator_func = operators[compare]
        search_set = {food for food in search_set if operator_func(getattr(food, instance_var), var_to_find)}

    if not search_set: return []
    
    return random.sample(tuple(search_set), k=min(amount, len(search_set)))



    