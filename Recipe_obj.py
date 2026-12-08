from Ingredient_obj import ingredient as ing
import re
###############################################################################     Recipe Class       ###################################################################
# Three types of recipies supported:
#    1 (selfSearch) Single ingredient recipes with taggable indredients (i.e "carrots" as a snack recipe will fill out with "1 pack carrots" as ingredList, with Vegetable tag)
#    2 (None) Single ingredient recipes with manual tag ingredients (i.e "Costco Alfredo,Dairy,Oats and Grains" will make a manual tag ingredient then add those tags,"Misc" tag if no tags provided)
#    3 (Multi) Multiple ingredient recipies (A list of ingredient names with amounts and unit can be fed to the constructor)
class Recipe:
    def __init__(self,category:str,name:str,*tags,time = "0",portion:int = 1,ing_intake_type:str = None,unit = "pack",ready_ingreds:list[tuple[float,str,str]] = None):
        self.name = name.title().strip()
        self.tags = set()
        self.ingredList = []
        self.category = category
        self.portion = portion

        if time != "0":
          self.time = Recipe.timeConvert(time)
        else:
            self.time = 0
        if tags:
         for tag in tags:
          self.add_tags(tag)

        match ing_intake_type:
         case "selfSearch":
            newIng = ing(name)
            self.tags.extend(newIng.getTags())
            self.ingredList.extend((portion,unit,name))

         case "single":
            self.ingredList.extend((portion,unit,name))

         case "Multi":
              self.ingredList.extend(ready_ingreds)

    #Tag generation is kept seperate so a new list can have tags generated while an already tagged list can directly import the tags
    def generateTags (self):
       ingred_tags = {}
       self.tags.clear()

       for _, _, ingName in self.ingredList:
          newIng = ing(ingName)
          ingTags = newIng.getTags()
          for tag in ingTags:
            self.add_tags(tag)
          ingred_tags[ingName] = ", ".join(ingTags)
          
       return ingred_tags

   #Method used to ensure that the correct data types are imported
    def set_ingred_list(self,ready_ingreds:list[tuple[float,str,str]]):
       self.ingredList.extend(ready_ingreds)

   #If the Recipe has no tags and this is called it will try to generate the tags
    def getRTags(self):
        if len(self.tags) == 0:
           self.generateTags()
        return tuple(self.tags)

   #Not all ingredient tags will be pertinent to the recipe, for example, a "hide Ingredient" type tag (not yet made)
    def add_tags(self,*tags):
       blacklist = {"Breads","Misc","Sauce","Non-alcholic Beverages"}
       for tag in tags:
         if not any(re.search(rf"\b{word}\b", tag, re.IGNORECASE) for word in blacklist):
            self.tags.add(tag)

    def getRIngreds (self):
        return self.ingredList

   #Used to replace the ingredient in the recipe object
    def replaceIngred (self,removeIng,replIng,unit = None,amount = None):
       removeIng = removeIng.title().strip()
       replIng = replIng.title().strip()

       for i, ingred in enumerate(self.ingredList):
          if ingred[2] == removeIng:
            finalAmount = ingred[0] if amount is None else amount
            finalUnit = ingred[1] if unit is None else unit
            self.ingredList[i] = (finalAmount, finalUnit, replIng)
            self.generateTags()
            return True
          
       return False

   #Converts time a recipe takes into minutes
    @staticmethod
    def timeConvert (time:str):
        if ":" in time:
            hours , minutes = time.split(":")
            return int(minutes) + int(hours) * 60
        else:
            return int(time)

    def __str__(self):
     return self.name
    
    def __repr__(self):
        return self.__str__()

    def __format__(self, format_spec):
           if format_spec == "info":
                return f"{self.catagory} {self.name} {self.time} {self.portion} Tags: {self.__format__("tags")}"
           
           if format_spec ==  "tags":
                return ", ".join(self.getRTags())

           if format_spec == "standard":
              return f"{self.__format__("info")}\n{self.__format__("ingreds")}" 


           if format_spec == "ingreds":
              return f"\n".join(ingredient[2] for ingredient in self.getRIngreds)

           return str(self)

###############################################################################     Book Class       ###################################################################
#Same instance variables as a recipie, but with book number and page number added
class Book(Recipe):
    def __init__(self,category:str,bookNum,pageNum,name:str,*tags,time = "0",portion:int = 1,ing_intake_type:str = None,unit = "pack",ready_ingreds:list[tuple[int,str,str]] = None):
        super().__init__(category, name, *tags, time=time, portion=portion, ing_intake_type=ing_intake_type, unit=unit, ready_ingreds=ready_ingreds)
        self.bookNum = bookNum
        self.pageNum = pageNum


if __name__ == "__main__":
    newRec = Recipe("Pre-Packaged","costco alfredo")
    print(f"{newRec.name}: " + ", ".join(newRec.getRTags()))
    print(f"{newRec.getRIngreds()}")