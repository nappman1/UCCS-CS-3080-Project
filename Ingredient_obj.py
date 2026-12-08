'''
Pick to Plate - CS 3080 Final Project
Nathaniel Perry
The ingredient class uses the constructor to automatically tag ingredient objects
Objects do not stay ingredients, the DBHandling class converts ingredients from new recipies, then pulls the tags up to the Recipe_Tags
When an ingredient change is made in a recipe, all ingredient stings go back through this class to retag the recipe, the reason replacements are made before filtering and blacklisting in the search.
'''
import DBHandling as fh
import re
import importlib
from pandas import isna

importlib.reload(fh)


importIngred = fh.IngredientRepository()
ingredDict = importIngred.load_ingred_sets()
###############################################################################     Ingredient Class       ###################################################################
class ingredient:
    #class for adding a string tag based on the outcome of the check
    def addTag (self,*tagName):
        for tag in tagName:
         self.tags.add(tag)

    #Returns a tuple of tags assigned to the ingredient
    def getTags (self):
        if not self.tags:
            return ()
        return tuple(self.tags)

    #Boolean to check if an ingredient already has a specific tag
    def isTagged (self,checkTag):
        return checkTag in self.tags

    #Comparison method to determine if an ingredient is listed in the associated dataframe
    def compareList (self,list,format = 0):
         tempName = self.name.lower()
         match format:
             #Compares ingredient name to list of strings with raw formatting, and each word in a string is seperate
              case 0:
                 return any(re.search(rf"\b{word}\b", tempName, re.IGNORECASE)
                 for word in list)
             #Compares name to list and list to name for any exsistance of the name, even as a subset of a string
              case 1:
                   return any(name.lower() in tempName for name in list)

#======================================================     FISH TAG        ==================================================================================
    def tagFish (self):
        whitelist = set()
        blacklist = {"rum","mushroom",r"^water$","mascarpone","peeled"}

        if self.compareList(whitelist):
            self.addTag("Fish")
            return True
        
        if self.compareList(blacklist): return False
        
        if self.compareList(ingredDict["Fish"],1):
             self.addTag("Fish")
             return True
        return False

#======================================================     SAUCE TAG        ==================================================================================
    def tagSauce (self):
        whitelist = set()
        blacklist = {"ground","applesauce"}
        
        if self.compareList(blacklist): return False
        
        if self.compareList(whitelist):
            self.addTag("Sauce")
            return True
        
        if self.compareList(ingredDict["Sauces"],1):
             self.addTag("Sauce")
             return True
        return False

#======================================================     FAT/OIL/ACID TAG        ==================================================================================
    def tagFatOils (self):
        whitelist = set()
        blacklist = {r"fish$",r"bean$"}

        if self.compareList(whitelist):
            self.addTag("Fats and Oils")
            return True
        
        if self.compareList(blacklist): return False
        
        if self.compareList(ingredDict["FatOilAcid"],1):
             self.addTag("Fats and Oils")
             return True
        return False

#======================================================     EGG TAG        ==================================================================================
    def tagEgg (self):
        whitelist = set()
        blacklist = set()

        if self.compareList(whitelist):
            self.addTag("Eggs")
            return True
        
        if self.compareList(blacklist): return False
        
        if self.compareList(ingredDict["Egg"],1):
             self.addTag("Eggs")
             return True
        return False

#======================================================     HERB TAG        ==================================================================================
    def tagHerb (self):
        if not self.isTagged("Sauce"):
            whitelist = {"crushed red pepper","dehydrated"}
            blacklist = {"corn","salted","onion","rana","dressing",r"^asparagus$","burdock","bass",r"lemon(| juice)","bell","radish",r"^water$","saltines",r"(red|green|yellow) pepper","sun-dried"}
            
            if self.compareList(whitelist):
                self.addTag("Herbs and Spices")
                return True
            
            if self.compareList(blacklist): return False
            
            if self.compareList(ingredDict["Herbs"],1):
                self.addTag("Herbs and Spices")
                return True
            return False

#======================================================     NUT TAG        ==================================================================================
    def tagNut (self):
        whitelist = {"extract"}
        blacklist = {"corn","squash","water chestnut",r"^gin$","pineapple","seedless"}
        
        if self.compareList(blacklist): return False
        
        if self.compareList(whitelist):
            self.addTag("Nuts and Seeds")
            return True
        
        if self.compareList(ingredDict["NutSeeds"],1):
             self.addTag("Nuts and Seeds")
             return True
        return False

#======================================================     OAT AND GRAIN TAG        ==================================================================================
    def tagOat (self):
        whitelist = {r"noodles?","cornmeal"}
        blacklist = {"goat",r"(chocolate|baking) chips?","sauce","chipotle"}
        altlist ={r"gluten(-| )free","rice flour","almond flour"}
        
        if self.compareList(blacklist): return False
        
        if self.compareList(whitelist):
            self.addTag("Oats and Grains")
            return True
        
        if self.compareList(ingredDict["OatGrains"],1) and not self.isTagged("Fruit"):
             if self.compareList(altlist):
                 self.addTag("Gluten Free")
             else:
                self.addTag("Oats and Grains")
                return True
        return False

#======================================================     DAIRY TAG        ==================================================================================
    def tagDairy (self):
        whitelist = set()
        blacklist = {r"butter(nut|bur| flavored)$","cocoa butter",r"ice cream cones?"}
        altlist = {r"dairy(-| )free",r"lactose(-| )free",r"(coconut|almond|soy|oat|lactaid) milk"}
        if self.isTagged("Nuts and Seeds") and "butter" in self.name:
            return False
        
        if self.compareList(blacklist):  return False

        if self.compareList(whitelist):
            self.addTag("Dairy")
            return True
        
        if self.compareList(ingredDict["Dairy"],1):
                if not self.compareList(altlist):
                 self.addTag("Dairy")
                 return True
                else:
                 self.addTag("Dairy Alternative")
                 return True
        return False

#======================================================     FRUIT TAG        ==================================================================================
    def tagFruit (self):
        whitelist = {"fruit salad","fruit","jam","preserve"}
        blacklist = {"lemonade","pearl","rana","buffalo",r"tomato|tomatoes",r"^water$","pine"}
        
        if self.compareList(blacklist): return False

        if self.compareList(whitelist):
            self.addTag("Fruit")
            return True
        
        if self.compareList(ingredDict["Fruit"],1):
                self.addTag("Fruit")
                return True
        return False

#======================================================     MEAT TAG        ==================================================================================
    def tagMeat (self):
        whitelist = {"meat","liver","beef","pork","turkey","porkchop","boneless"}
        blacklist = {"champagne","chrysanthemum","cheese","oat","pea","meatless","buns"}
        subtags = {"Pork","Beef","Chicken","Turkey"}
        
        if self.compareList(blacklist): return False

        #Does not return True, since a sub-tag may be added
        if self.compareList(whitelist):
            self.addTag("Meat")
        
        if self.compareList(ingredDict["Meats"],1):
                self.addTag("Meat")

        if self.isTagged("Meat"):
            for subtag in subtags:
                if self.compareList(ingredDict[subtag],1):
                 self.addTag(subtag)
                 return True
            return True

        return False

#======================================================     CONFECTIONARY TAG        ==================================================================================
    def tagConfec (self):
        whitelist = {"cacao","candied","sorbet",r"cookies?",r"chips?","bar"}
        blacklist = {r"sugar apple",r"^cream","liquor"}
        if "frozen yogurt" in self.name: whitelist.append("frozen yogurt")
        elif "yogurt" in self.name: blacklist.append("yogurt")
        
        if self.compareList(blacklist):  return False

        if self.compareList(whitelist):
            self.addTag("Confectioneries")
            return True
        
        if self.compareList(ingredDict["Confec"],1):
                self.addTag("Confectioneries")
                return True
        return False

#======================================================     VEGETABLE TAG        ==================================================================================
    def tagVeg (self):
        if self.isTagged("Nuts and Seeds") or self.isTagged("Confectioneries"):
            return False

        whitelist = {"coleslaw","squash",r"tomato(|es)","water chestnut","bell pepper","Salad","Vegetable","spring mix"}#Since blacklist is first "fruit salad" does not proc "salad"
        blacklist = {"crushed red pepper",r"pearl$","acorn","chestnut", "cocoa",r"chips?","fruit","peanut",r"^water$"}

        if self.compareList(blacklist): return False

        if self.compareList(whitelist):
            self.addTag("Vegetables")
            return True       
        
        if self.compareList(ingredDict["Veg"],1):
                self.addTag("Vegetables")
                return True
        return False

#======================================================     BREAD TAG        ==================================================================================
    def tagBread (self):
        whitelist = {r"croutons?",r"rolls?",r"bread$","buns?"}
        blacklist = {"rum",r"^wheat|flour$"}

        if self.compareList(whitelist):
            self.addTag("Breads")
            return True       
        
        if self.compareList(blacklist): return False
        
        if self.compareList(ingredDict["Breads"],1):
                self.addTag("Breads")
                return True
        return False

#======================================================     ALCOHOL TAG        ==================================================================================
    def tagAlc (self):
        whitelist = {"whiskey","schnapps","champagne","hard"}
        blacklist = {r"crumbs?","ginger","gingersnap","vinegar","ham",r"apple$","ginko","liquorice"}

        if self.compareList(whitelist):
            self.addTag("Alcoholic Beverages")
            return True       
        
        if self.compareList(blacklist): return False
        
        if self.compareList(ingredDict["Alc"],1):
                self.addTag("Alcoholic Beverages")
                return True
        return False

#======================================================     NON-ALCOHOL TAG        ==================================================================================
    def tagNonAlc (self):
        whitelist = {"lemonade","juice","coffee","tea","water",r"-?cola"}
        blacklist = {r"(lemon|lime) juice"}
        
        if self.compareList(blacklist): return False
        
        if self.compareList(whitelist):
            self.addTag("Non-alcholic Beverages")
            return True 
        
        if self.compareList(ingredDict["NonAlc"],1):
                self.addTag("Non-alcoholic Beverages")
                return True
        return False

#======================================================     CLASS CONSTRUCTOR        ==================================================================================
#   Two types of ingredinets, those that can be searched, or those that must be manually tagged (search vs. unsearch)
    def __init__(self,unchecked_ingred,ingred_type = "search",*ingredTags):

        unchecked_ingred = unchecked_ingred.title().strip()
        self.name = unchecked_ingred
        self.tags = set()

        if isna(unchecked_ingred) or str(unchecked_ingred).strip().lower() in ("", "nan", "none"):
         return

        if ingred_type == "unsearch":
            if ingredTags:
             self.addTag(*ingredTags)
            else:
             self.addTag("Misc")
        elif ingred_type == "search":
            #Since sauce was checked, compares to other conflicting tags. Sauce supercedes sub ingredients i.e mayo is a sauce not a fat 
            if not self.tagSauce():
                self.tagFatOils()
            
            #Fish have weird names that are challenging to catagorize if compared to other tags
            #Checks if it's a fish, then it's either also a sauce,fat,oil,acid,seasoning then stops checks for anything tagged fish
            if not self.tagMeat():
                if not self.tagFish():
                 self.tagHerb()

            if self.isTagged("Meat") or self.isTagged("Fish"):
                return None
            
            if self.tagEgg():
                return None

            if not self.tagOat():
                self.tagNut()
            
            if not self.tagFruit():
                if not self.isTagged("Meat"):
                    self.tagVeg()

            if not self.tagDairy():
                self.tagHerb()

            if not self.isTagged("Vegetable"):
             self.tagConfec()

            self.tagBread()

            if not self.tagAlc():
                self.tagNonAlc()

            if len(self.getTags()) == 0:
                self.addTag("Misc")

    def __str__(self):
        return self.name + "(" +", ".join(self.getTags()) + ")"
    
    def __repr__(self):
        return self.__str__()

    def __format__(self, format_spec):
           if format_spec == "name":
                return self.name
           
           if format_spec ==  "tags":
                return ", ".join(self.getTags())
           return str(self)
       

if __name__ == "__main__":

    Testingred = ingredient("carrot")
    print(f"{Testingred}: {Testingred:tags}")

    