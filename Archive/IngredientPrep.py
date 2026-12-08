import pandas as pd
from pathlib import Path
import fnmatch

file_dir = Path(__file__).resolve().parent / "Ingredient"
df = pd.read_csv(file_dir / "Food.csv")
df = df.drop(columns=['id'])
df = df[~df['food_group'].str.contains('Baby foods', case=False, na=False)]
df['name'] = df['name'].str.lower()


breads = df[df["food_subgroup"].str.contains("bread", case=False, na=False)]
dough = df[df["name"].str.contains("dough|bread|cake|biscuit", case=False, na=False)]
breads = pd.concat([breads,dough]).drop_duplicates().reset_index(drop=True)
breads = breads.drop(columns=['food_group'])
breads['food_subgroup'] = "Breads"

fish = df[df["food_group"].str.contains("aquatic", case=False, na=False)]
fish = fish.drop(columns=['food_group'])
fish['food_subgroup'] = "Fish"

dairyGroup = df[df["food_group"].str.contains("milk", case=False, na=False)]
dairyName = df[df["name"].str.contains("milk|cheese|cream|yogurt", case=False, na=False)& ~df['name'].str.contains('non-dairy|non dairy', case=False, na=False)]
dairy = pd.concat([dairyGroup,dairyName]).drop_duplicates().reset_index(drop=True)
dairy = dairy.drop(columns=['food_group'])
dairy['food_subgroup'] = "Dairy"

fruits = df[df["food_group"].str.contains("fruit", case=False, na=False)]
fruits = fruits.drop(columns=['food_group'])
fruits['food_subgroup'] = "Fruit"

herbSpices = df[df["food_group"].str.contains("herb|spice", case=False, na=False)]
seasonings = df[df["food_subgroup"].str.contains("seasoning", case=False, na=False)]
seasonName = df[df["name"].str.contains("seasoning", case=False, na=False)]
herbSpices = pd.concat([herbSpices,seasonings,seasonName]).drop_duplicates().reset_index(drop=True)
herbSpices = herbSpices.drop(columns=['food_group'])
herbSpices['food_subgroup'] = "Herbs and Spices"

vegetables = df[df["food_group"].str.contains("vegetable|gourd|pulses", case=False, na=False)]
vegName = df[df["name"].str.contains("bean", case=False, na=False)]
vegetables = pd.concat([vegetables,vegName]).drop_duplicates().reset_index(drop=True)
vegetables = vegetables.drop(columns=['food_group'])
vegetables['food_subgroup'] = "Vegetables"

meats = df[df["food_group"].str.contains("Animal foods", case=False, na=False)]
meats = meats.drop(columns=['food_group'])
meats['food_subgroup'] = "Meat"

nonalc_bevGroup = df[df["food_group"].str.contains("coffee|tea", case=False, na=False)]
nonalc_bevSub = df[df["food_subgroup"].str.contains("other beverages|nutritional beverages", case=False, na=False)]
nonalc_bevs = pd.concat([nonalc_bevGroup,nonalc_bevSub]).drop_duplicates().reset_index(drop=True)
nonalc_bevs = nonalc_bevs.drop(columns=['food_group'])
nonalc_bevs['food_subgroup'] = "Non-alcholic Beverages"

alc_bevs = df[df["food_subgroup"].str.contains("Fermented beverage|fortified|distilled|alcoholic", case=False, na=False)]
alc_bevName = df[df["name"].str.contains("liquor", case=False, na=False)& ~df['name'].str.contains('liquorice', case=False, na=False)]
alc_bevs = pd.concat([alc_bevs,alc_bevName]).drop_duplicates().reset_index(drop=True)
alc_bevs = alc_bevs.drop(columns=['food_group'])
alc_bevs['food_subgroup'] = "Alcoholic Beverages"
bevs = pd.concat([alc_bevs,nonalc_bevs])

nonex_Bev = df[~df["name"].isin(bevs['name'])]

leftover_bevs = nonex_Bev[nonex_Bev["food_group"].str.contains("beverage", case=False, na=False)]
leftover_bevs = leftover_bevs.drop(columns=['food_group'])
leftover_bevs['food_subgroup'] = "Non-alcoholic Beverages"
bevs = pd.concat([bevs,leftover_bevs])

confec = df[df["food_group"].str.contains("confectioneries|cocoa", case=False, na=False)]
confecName = df[df["name"].str.contains("sugar|candy", case=False, na=False)]
confec = pd.concat([confec,confecName]).drop_duplicates().reset_index(drop=True)
confec = confec.drop(columns=['food_group'])
confec['food_subgroup'] = "Confectioneries"

misc = df[df["food_group"].str.contains("dishes", case=False, na=False)]
misc = misc.drop(columns=['food_group'])
misc['food_subgroup'] = "Misc"

eggs = df[df["food_group"].str.contains("eggs", case=False, na=False)]
eggs = eggs.drop(columns=['food_group'])
eggs['food_subgroup'] = "Eggs"

fatsOils = df[df["food_group"].str.contains("fats", case=False, na=False)]
oilName = df[df["name"].str.contains("oil", case=False, na=False)]
fatsOils = pd.concat([fatsOils,oilName]).drop_duplicates().reset_index(drop=True)
fatsOils = fatsOils.drop(columns=['food_group'])
fatsOils['food_subgroup'] = "Fats and Oils"

sauces = df[df["food_subgroup"].str.contains("sauce|dressing|condiment", case=False, na=False)]
sauceName = df[df["name"].str.contains("sauce|dressing|condiment", case=False, na=False)]
sauces = pd.concat([sauces,sauceName]).drop_duplicates().reset_index(drop=True)
sauces = sauces.drop(columns=['food_group'])
sauces['food_subgroup'] = "Sauce"


acids = df[df["name"].str.contains("vinegar|vinaigrette", case=False, na=False)]
acids = acids.drop(columns=['food_group'])
acids['food_subgroup'] = "Acid"

nutSeedGroup = df[df["food_group"].str.contains("nuts", case=False, na=False)]
seedName = df[df["name"].str.contains("seed|nut", case=False, na=False) & ~df['name'].str.contains('oil|seedless|butternut|water chestnut|nutri', case=False, na=False)]
nutSeeds = pd.concat([nutSeedGroup,seedName]).drop_duplicates().reset_index(drop=True)
nutSeeds = nutSeeds.drop(columns=['food_group'])
nutSeeds['food_subgroup'] = "Nuts and Seeds"

snacks = df[df["food_group"].str.contains("snack", case=False, na=False)]
snacks = snacks.drop(columns=['food_group'])
snacks['food_subgroup'] = "Snacks"

soy = df[df["food_group"].str.contains("soy", case=False, na=False)]
soyName = df[df["name"].str.contains("soy", case=False, na=False)]
soy = pd.concat([soy,soyName]).drop_duplicates().reset_index(drop=True)
soy = soy.drop(columns=['food_group'])
soy['food_subgroup'] = "Soy"

oatGrain = df[df["name"].str.contains("oat|wheat|grain|rice|barley|millet|rye|cereal|flour", case=False, na=False)& ~df['name'].str.contains('goat|liquorice', case=False, na=False)]
oatGrain = oatGrain.drop(columns=['food_group'])
oatGrain['food_subgroup'] = "Oats and Grains"


extracted_Foods = pd.concat([dairy, fish, breads,fruits,herbSpices,vegetables,meats,bevs,confec,misc,eggs,fatsOils,nutSeeds,snacks,soy,sauces,acids,oatGrain])
extracted_Foods = extracted_Foods.drop_duplicates()
extracted_Foods = extracted_Foods.dropna(how='all')
nonex_Foods = df[~df["name"].isin(extracted_Foods['name'])]
nonex_Foods = nonex_Foods.dropna(how='all')

extracted_Foods = extracted_Foods.groupby('name', as_index=False).agg({
    'food_subgroup': lambda x: ','.join(dict.fromkeys(x.dropna().astype(str)))
})

nonex_Foods.to_csv(file_dir/"Nonex Foods.csv",index=False)
extracted_Foods.to_csv(file_dir/"Extracted Foods.csv",index=False)

#for val in nonex_Foods["food_group"].unique():
#    print(val)