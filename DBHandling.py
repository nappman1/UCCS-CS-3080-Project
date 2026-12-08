'''
Pick to Plate - CS 3080 Final Project
Nathaniel Perry
Database (DB)Handling imports the Recipe database files into dataframes and converts them to Recipe object and vice versa.
Contains the classes for different recipe types (only book class for now) and the File Parse to retreive those class types from the database
'''
from pathlib import Path
from fractions import Fraction
import pandas as pd
import itertools,Recipe_obj

###############################################################################     Ingredient Repository       ###################################################################
class IngredientRepository:
    # Since Alcoholic is inside Non-Alcoholic, the dictionary contains what to look for and if load_sets should perform an exact match or contains
    # Also makes new tags easy to add, since the dictionary is used to make the sets sent to the ingredient class
    TAG_RULES = {
        "Fish": ("Fish", False),
        "OatGrains": ("Oat", False),
        "Fruit": ("Fruit", False),
        "Breads": ("Bread", False),
        "Meats": ("Meat", False),
        "Pork":("Pork", False),
        "Beef":("Beef", False),
        "Chicken":("Chicken", False),
        "Turkey":("Turkey", False),
        "Dairy": ("Dairy", False),
        "NutSeeds": ("Nuts", False),
        "Sauces": ("Sauce", False),
        "FatOilAcid": ("Fats", False),
        "Confec": ("Confect", False),
        "Veg": ("veg", False),
        "Herbs": ("herbs", False),
        "Alc": ("Alcoholic Beverages", True),
        "NonAlc": ("Non-alc", False),
        "Egg": ("Eggs", False),
    }

    def __init__(self,file_name = "Ingredients"):
        self.folder_path = Path(__file__).resolve().parent / "Ingredient" 
        self.file_name = file_name
        self.file_path = self.folder_path / f"{file_name}.csv"

#Reads the file and creates a dictionary of sets based on the TAG_RULES keys
    def load_ingred_sets(self):
        self.ingred_df = pd.read_csv(self.file_path, encoding="cp1252")
        names_lower = self.ingred_df["Name"].dropna().str.lower()
        tags = self.ingred_df["Tags"].fillna("")

        sets = {}
        for key, (pattern, exact) in self.TAG_RULES.items():
            mask = (tags == pattern) if exact else tags.str.contains(pattern, case=False, na=False)
            sets[key] = set(names_lower[mask].dropna())
        return sets

###############################################################################     Book Repository Class       ###################################################################
#This class loads the book-class recipie files and creates a set to pass to the search file
class BookRepository:
    def __init__(self,file_name = "Book Recipes"):
        self.folder_path = Path(__file__).resolve().parent / "Recipes" 
        self.file_name = file_name
        self.file_path = self.folder_path / f"{file_name}.csv"
        self.books = FileParse(file_name)
        #Using load_books in the constructor allows the book recipe set to be created without needing the dataframe, can be accessed later
        self.load_book_df()

    #Loads the file into a dataframe, which is stored as an instance variable
    #Dataframe can be used in the search class for advanced searches
    def load_book_df(self):
        if not hasattr(self, 'book_df'):
            self.book_df = pd.read_csv(self.file_path, encoding="cp1252")
            self.book_df.columns = self.book_df.columns.str.replace(".", "_", regex=False)
        return self.book_df

    #Sends the dataframe to the parse function to convert df into a set of BookRecipe objects
    #Set can be used in the search class for simple, fast searches
    def load_book_set(self):
        self.book_set = self.books.parse_df(self.book_df,"Book",df_type="Standard",file_type="Exists")
        return self.book_set

    def retag_books(self):
        self.book_df = self.books.retag_df(self.book_df,"Book",file_type = "Exists")

    def print_books(self,file_name = "Book Recipes",overwrite = False):
        self.books.print_report(self.book_df,file_name,overwrite=overwrite)

###############################################################################     FileParse Class       ###################################################################
#This class reads dataframes and converts them into objects, vis-versa, or manipulates the dataframes for export to a file
class FileParse:
    def __init__(self,file_name = "To Be Tagged"):
        self.folder_path = Path(__file__).resolve().parent / "Recipes" 
        self.file_name = file_name
        self.file_path = self.folder_path / f"{file_name}.csv"

    #Creates a dataframe to ingest rows into recipe objects to tag (if needed)
    #   importing_df - if the function is sent a dataframe and file_type = "Exists" it will use that df, otherwise will make a new one from the file set in the constructor
    #   recipe_type - if the file has multiple types of recipes (only has books right now) is meant to help parse what information to look for,or make a df for all types
    #   df_type - changes the dataframe to include the tags of all ingredients instead of only those passed to the recipe, helpful to debug the ingredient tagger
    #   file_type - new files do not have exsisting recipe tags, this tells the parse function if it needs to generate new tags or use exsisting tags
    #   Example usage - setting df_type to "Full" and file_type to "Exists" makes a new df from a recipe file with all ingredient tags expanded
    def parse_df(self,importing_df = None, recipe_type = "All",df_type = "Standard",file_type = "New"):

        self.new_recipe_df = pd.read_csv(self.file_path, encoding="cp1252")
        self.new_recipe_df.columns = self.new_recipe_df.columns.str.replace(".", "_", regex=False)

        self.exported_recipes = set()
        match recipe_type:
         case "Book" | "All":
            if importing_df is not None:
                import_df = importing_df
            elif file_type == "New":
                check = self.new_recipe_df["Recipe_Type"].str.contains("Book", case=False, na=False)
                import_df = self.new_recipe_df[check]
            elif file_type == "Exists":
                import_df = self.new_recipe_df
            else:
                raise ValueError(f"Unsupported file_type: {file_type}")

            if not import_df.empty:
                for row in import_df.itertuples(index = False):
                    food_type = row.Food_Type
                    book_num = int(row.Book_Num)
                    page_num = int(row.Page_Num)
                    time = str(row.Time)
                    portion = 1 if pd.isna(row.Portion) else int(row.Portion)
                    recipe_name = row.Recipe_Name

                    new_recipe = Recipe_obj.Book(category=food_type,bookNum=book_num,pageNum=page_num,name=recipe_name,time=time,portion=portion)
                    if file_type == "Exists": 
                     new_tag_list =  row.Recipe_Tags.split(",")
                     new_recipe.add_tags(*new_tag_list)

                    ingredient_list = self._parse_ingredList_by_row(row)
                    new_recipe.set_ingred_list(ingredient_list)
                    self.exported_recipes.add(new_recipe) 
            exported_rows = self._recipe_df_by_row(self.exported_recipes,recipe_type,df_type,file_type)

        if exported_rows:
            self.export_df = pd.DataFrame(exported_rows)
        return self.exported_recipes

    #Exports the dataframe to a file. If a dataframe is not provided it will print df from the parser
    def print_report(self,print_df = None,file_name = None,overwrite = False):
        if not file_name: file_name = self.file_name
        if print_df is not None: self.export_df = print_df
        if hasattr(self, 'export_df') or print_df:
            file_path = self.folder_path / f"{file_name}.csv"
            count = 1
            if not overwrite:
                while file_path.exists():
                    file_path = self.folder_path / f"{file_name}_{count}.csv"
                    count += 1
            self.export_df.to_csv(file_path, index=False, encoding="cp1252")

    #Clears file of all entries but keep header, to be used once tags have been baked into another file and vetted
    def clear_file(self):
        if not hasattr(self, 'new_recipe_df'):
            self.new_recipe_df = pd.read_csv(self.file_path, encoding="cp1252")
        self.new_recipe_df = self.new_recipe_df.iloc[0:0]
        self.new_recipe_df.to_csv(self.file_path, index=False, encoding="cp1252")

    #converts a df to a set, then re-tags all recipies in the set, then converts back to a dataframe. Mainly used to re-tag already tagged recipies if ingredient tagging changes
    def retag_df(self,importing_df = None, recipe_type = "All",df_type = "Standard",file_type = "New"):
        if importing_df is None: importing_df = self.export_df
        recipe_set = self.parse_df(importing_df, recipe_type,df_type,file_type)
        for recipe in recipe_set:
            recipe.generateTags()
        return  pd.DataFrame(self._recipe_df_by_row(recipe_set,recipe_type,df_type,file_type))

    #Parses the ingredients from a df row and adds them to the ingredient list of the object, returns the ingredient list
    @staticmethod
    def _parse_ingredList_by_row(file_row):
        ingredient_list = []

        # Loop through "" (first item), then "_1", "_2", etc
        suffixes = itertools.chain([""], (f"_{i}" for i in itertools.count(1)))

        for suffix in suffixes:
            raw_amount = getattr(file_row, f"Amount{suffix}", None)
            if pd.isna(raw_amount):
                break

            amount_str = str(raw_amount).strip()
            if not amount_str or amount_str.lower() in {"nan", "none"}:
                break

            # Parse fractions ("1 1/2" or "3/4") or standard numbers
            if "/" in amount_str:
                amount = float(sum(Fraction(part) for part in amount_str.split()))
            else:
                amount = float(amount_str)

            # Grabs Unit and Ingredient, defaulting to empty string if NaN
            raw_unit = getattr(file_row, f"Unit{suffix}", "")
            unit = "" if pd.isna(raw_unit) else str(raw_unit).strip()

            raw_ingred = getattr(file_row, f"Ingredient{suffix}", "")
            ingred_name = "" if pd.isna(raw_ingred) else str(raw_ingred).strip().title()

            ingredient_list.append((amount, unit, ingred_name))
        return ingredient_list

    #Returns a list of dictionaries - this is directly used to create the dataframe from the recipe objects. See parse_df() for input value descriptions
    @staticmethod
    def _recipe_df_by_row(recipe_list,recipe_type,df_type,ingred_type = "New"):
        exported_rows = []
        for new_recipe in recipe_list:
            row_dict = {"Recipe_Type": recipe_type,"Food_Type": new_recipe.category}

            match recipe_type:
                case "book" | "All" :
                    row_dict["Book_Num"] = new_recipe.bookNum
                    row_dict["Page_Num"] = new_recipe.pageNum

            if ingred_type == "New" or df_type == "Full":
                tag_dict = new_recipe.generateTags()#Returns a dictionary {Ingredient:Tags}
                tag_list = new_recipe.getRTags()
            else: tag_list = new_recipe.getRTags()

            row_dict["Time"] = new_recipe.time
            row_dict["Portion"] = new_recipe.portion
            row_dict["Recipe_Name"] = new_recipe.name
            row_dict["Recipe_Tags"] = ", ".join(tag_list) 
            
            ingredient_list = new_recipe.getRIngreds()

            for idx, (amount, unit, ing_name) in enumerate(ingredient_list):
                suffix = "" if idx == 0 else f"_{idx}"
                
                row_dict[f"Amount{suffix}"] = amount
                row_dict[f"Unit{suffix}"] = unit
                row_dict[f"Ingredient{suffix}"] = ing_name
                
                if df_type == "Full":
                    tags = tag_dict.get(ing_name, "")
                    row_dict[f"Tags{suffix}"] = ", ".join(tags) if isinstance(tags, list) else tags

            exported_rows.append(row_dict)

        return exported_rows

#Main can be used to extract the df and sets, and load, print or clear files
if __name__ == "__main__":
    pass
