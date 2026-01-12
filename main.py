import copy
import glob
import itertools
import json
import os
import re
import shutil
from PIL import Image, ImageEnhance
import random
from PIL import ImageFont
from PIL import ImageDraw
import pandas as pd
import matplotlib.pyplot as plt
import moviepy.editor as mp
from matplotlib.ticker import MaxNLocator
import sys
from collections import OrderedDict
from typing import Dict
import contextlib

# REQUIRED_IMAGES = 10000
# REQUIRED_IMAGES = 400

REQUIRED_IMAGES = 200
traitsToDist = ['skin']
# traitsToDist = ['skin', 'clothes', 'hair']
# traitsToDist = ['skin', 'clothes']
PRINT_LEVEL = 1
BACKGROUND = "transparent"
NO_BACKGROUND = False
PATTERN_OPACITY = 0.15

# 500 Normal
GIF_SPEED = 150
TWEAK_IMAGE = True
ADD_DEBUG = False

genJSON = True
genImages = True
genGIFMP4 = True
genGraphs = True

OUTPUT_PATH = './output'
OVERLAY = './layers/overlay/overlay_black.png'

# JSON Data
allTraitsJSON = './json/all.json'
individualTraitsJSON = './json/individual/{TOKEN_ID}.json'
jsonFields = ['base', 'back', 'skin', 'clothes', 'hair', 'ear', 'neckwear', 'eyebrow', 'hand', 'handheld', 'nose', 'eye', 'eyewear', 'headwear', 'mouth', 'rarity', 'tokenId']

basePinataURL = "https://gateway.pinata.cloud/ipfs"
collectionPinata = "bafkreick57whxv52g76vgpeqmhowmqxuk2siligzf4bue7niqwnnur5j7a"
pinataURL = f"{basePinataURL}{collectionPinata}/[TOKEN_ID].png"

df = pd.read_csv(r'./data/traits.csv')

df['path'] = df['path'].astype(str)
df.drop('amount', axis=1, inplace=True)

categories = [item.lower() for item in df['category'].unique()]

baseCounts = {
    "common": 60,
    "special": 25,
    "rare": 10,
    "ledgendary": 5
}

sumBase = sum(baseCounts.values())
if (sumBase != 100):
    sys.exit("Base counts do not add up to 100!")
else:
    TOTAL_IMAGES = int(sumBase * (REQUIRED_IMAGES / sumBase))

rule = "dependencies"
start = df.columns.get_loc(f"{categories[1]}{rule.title()}")
end = df.columns.get_loc(f"{categories[-1]}{rule.title()}") + 1
for index, row in df.iterrows():
    deps = ""
    for x in range(start, end):
        val = df.iloc[index][df.columns[x]]
        cat = df.columns[x].replace("Dependencies", "")
        if not pd.isnull(val):

            cat = df.columns[x].replace(f"{rule.title()}", "")

            try:
                if " " in val:
                    val.replace(" ", "")
            except:
                x = 0

            if '!' in val and '!*' not in val:
                notDeps = val.split(",")
                updatedDeps = []

                for dps in notDeps:
                    if '_{COLOR}' in dps:
                        traitName = dps.split("_")[0].replace("!", "")
                        updatedDeps.append(f"!{traitName}")

                notDeps = ([x for x in notDeps if "_{COLOR}" not in x]) + updatedDeps

                indexResults = [i for i, d in enumerate(notDeps) if '!' in d]
                catTraits = df.loc[df['category'] == cat]['trait'].values.tolist()

                for i in indexResults:
                    try:
                        catTraits.remove(notDeps[i].replace("!", ""))
                    except:
                        x = 1

                val = ",".join(catTraits)

            if '*' in val and '!*' not in val:
                wildcardDeps = val.split(",")
                indexResults = [i for i, d in enumerate(wildcardDeps) if '*' in d]
                for i in indexResults:
                    result = ",".join((df[df['trait'].str.contains(wildcardDeps[i])])['trait'].values.tolist())
                    val = val.replace(wildcardDeps[i], result)

            if '!*' in val:
                reverseWildcardDeps = val.split(",")
                indexResults = [i for i, d in enumerate(reverseWildcardDeps) if '!*' in d]
                for i in indexResults:

                    curCat = reverseWildcardDeps[i].split("-")[1]

                    removeTraits = []
                    if "&!" in val:
                        curCat = curCat.split("&!")[0]
                        removeTraits = (val.split("&!")[1]).split(",")

                    x = (reverseWildcardDeps[i].replace("!*", "")).split("?")
                    revWildcardRemoved = x[0]

                    if "&!" in val:
                        excludedTrait = x[1].replace(f"-{curCat}", "").split("-")[0].split("&!")[0]
                    else:
                        excludedTrait = x[1].replace(f"-{curCat}", "").split("-")[0]

                    result = ",".join(
                        df[(df['trait'].str.contains(revWildcardRemoved) == False) & (df['category'] == curCat)][
                            'trait'].values.tolist()
                    )

                    if len(removeTraits) > 0:
                        for rem in removeTraits:
                            lst = result.split(',')
                            if rem in lst:
                                lst.pop(lst.index(rem))
                                result = ",".join(lst)

                    val = result + f",{excludedTrait}"

            if "," in val:
                val = val.replace(",", "|")

            if deps != "":
                deps = f"{deps},{cat}:{val}"
            else:
                deps = f"{cat}:{val}"

    if len(deps) > 0:
        df.at[index, rule] = deps

        splitDeps = deps.split(",")

        for s in splitDeps:

            cat = s.split(":")[0]

            traits = (s.split(":")[1]).split("|")

            if any("{COLOR}" in t for t in traits):
                traits = [t.replace('_{COLOR}', '') for t in traits]
                subset = df.loc[(df['category'] == cat) & (~df['trait'].isin(traits))]['trait'].tolist()

                for trait in traits:
                    incoms = ",".join(str(x) for x in [f"{cat}:" + x for x in subset])
                    if not 'incompatibilities' in df.columns or str(df['incompatibilities'][index]) == "nan":
                        df.at[index, 'incompatibilities'] = incoms
                    else:
                        if not trait in df['incompatibilities'][index]:
                            existingTraits = df['incompatibilities'][index]
                            existingTraits = existingTraits.replace("nan,", "")
                            df.at[index, 'incompatibilities'] = f"{existingTraits},{incoms}"

            else:
                for trait in traits:
                    subset = df.loc[(df['category'] == cat) & (df['trait'] != trait)]['trait'].tolist()
                    incoms = ",".join(str(x) for x in [f"{cat}:" + x for x in subset])
                    if not 'incompatibilities' in df.columns or str(df['incompatibilities'][index]) == "nan":
                        df.at[index, 'incompatibilities'] = incoms
                    else:
                        if not trait in df['incompatibilities'][index]:
                            existingTraits = df['incompatibilities'][index]
                            existingTraits = existingTraits.replace("nan,", "")
                            df.at[index, 'incompatibilities'] = f"{existingTraits},{incoms}"

df = df.fillna('none')

df = df.replace(r'^\s*$', 'none', regex=True)
traits = {}

for category in categories:
    traitDataframe = (df.loc[df['category'] == f"{category}"]).reset_index(drop=True)

    traits[f"{category}"] = \
        {
            "dataframe": traitDataframe,
            "traits": traitDataframe['trait'].tolist(),
            "weights": traitDataframe['weight'].tolist(),
            "colors": traitDataframe['colors'].tolist(),
        }

all_images = []
appliedCategories = []

def ReduceOpacity(im, opacity):
    assert opacity >= 0 and opacity <= 1
    if im.mode != 'RGBA':
        im = im.convert('RGBA')
    else:
        im = im.copy()
    alpha = im.split()[3]
    alpha = ImageEnhance.Brightness(alpha).enhance(opacity)
    im.putalpha(alpha)
    return im

def percentage(percent, num, returnInt = True):
    if returnInt:
        if num % 2 == 0:
            return int((percent * num) / 100.0)
        else:
            sys.exit("Total Images Must Be Even!")
    else:
        return (percent * num) / 100.0


def objectPrint(obj):
    if PRINT_LEVEL > 1:
        print(json.dumps(obj, sort_keys=True, indent=4))


def printLevel(str, level):
    if level <= PRINT_LEVEL:
        print(str)


def applyIncompatibilities(traitIncompatibilities, imageTraits, imageIncompatibilities, choice):
    printLevel("", 2)
    printLevel(f"Applying Incompatibilities...", 2)

    if traitIncompatibilities[0] != 'none':
        for incompatibility in traitIncompatibilities:

            x = incompatibility.split(':')
            incompatibilityCategory = x[0]
            incompatibilityTrait = x[1].split("|")

            for incompatibilityTrait in incompatibilityTrait:

                if incompatibilityTrait in imageTraits[incompatibilityCategory]['traits']:
                    if "{COLOR}" in incompatibilityTrait:
                        incompatibilityTrait = incompatibilityTrait.split('_')[0]
                        incompatibilityIndex = imageTraits[incompatibilityCategory]['traits'].index(
                            incompatibilityTrait)
                        incompatibilityColor = \
                            imageTraits[incompatibilityCategory]['dataframe']['colors'][incompatibilityIndex].split(
                                ',')[0]
                        incompatibilityPath = imageTraits[incompatibilityCategory]['dataframe']['path'][
                            incompatibilityIndex].replace('{COLOR}',
                                                          incompatibilityColor)
                        incompatibilityTrait = f"{incompatibilityTrait}_{incompatibilityColor}"
                    elif "_" in incompatibilityTrait:
                        baseTrait = incompatibilityTrait.split('_')[0]
                        incompatibilityIndex = imageTraits[incompatibilityCategory]['traits'].index(baseTrait)
                        incompatibilityColor = incompatibilityTrait.split('_')[1]
                        incompatibilityPath = imageTraits[incompatibilityCategory]['dataframe']['path'][
                            incompatibilityIndex].replace('{COLOR}',
                                                          incompatibilityColor)
                        incompatibilityTrait = f"{baseTrait}_{incompatibilityColor}"
                    else:
                        incompatibilityIndex = imageTraits[incompatibilityCategory]['traits'].index(
                            incompatibilityTrait)

                        incompatibilityColor = \
                            imageTraits[incompatibilityCategory]['dataframe']['colors'][incompatibilityIndex].split(
                                ',')[0]

                        incompatibilityPath = imageTraits[incompatibilityCategory]['dataframe']['path'][
                            incompatibilityIndex].replace('{COLOR}', incompatibilityColor)

                    incompatibilityObject = {"category": incompatibilityCategory, "trait": incompatibilityTrait,
                                             "path": incompatibilityPath, "color": incompatibilityColor,
                                             "incompatibilityOrigin": choice}

                    printLevel(f"Working on Incompatibility:", 2)
                    objectPrint(incompatibilityObject)

                    if incompatibilityCategory in imageIncompatibilities:
                        if incompatibilityObject not in imageIncompatibilities[incompatibilityCategory]:
                            imageIncompatibilities[incompatibilityCategory].append(incompatibilityObject)
                    else:
                        incomList = []
                        incomList.append(incompatibilityObject)
                        imageIncompatibilities[incompatibilityCategory] = incomList


def applyDependencies(traitDependencies, traitIncompatibilities, imageTraits, imageSoFar, imageDependencies,
                      imageIncompatibilities, choice):
    printLevel("", 2)
    printLevel(f"Applying Dependencies...", 2)

    if traitDependencies[0] != 'none':
        for dependency in traitDependencies:

            x = dependency.split(':')
            dependencyCategory = x[0]
            dependencyTrait = x[1]

            if "|" in dependencyTrait:
                dependencyTrait = random.choice(dependencyTrait.split("|"))

            if dependencyTrait.replace("_{COLOR}", "") in imageTraits[dependencyCategory]['traits']:

                if "{COLOR}" in dependencyTrait:
                    dependencyTrait = dependencyTrait.split('_')[0]
                    dependencyIndex = imageTraits[dependencyCategory]['traits'].index(dependencyTrait)
                    dependencyReadableName = imageTraits[dependencyCategory]['dataframe']['readableName'][dependencyIndex]
                    randomList = imageTraits[dependencyCategory]['dataframe']['colors'][dependencyIndex].split(',')

                    dependencyColor = random.choices(randomList)[0]

                    dependencyPath = imageTraits[dependencyCategory]['dataframe']['path'][dependencyIndex].replace(
                        '{COLOR}', dependencyColor)
                    dependencyTrait = f"{dependencyTrait}_{dependencyColor}"
                elif "_" in dependencyTrait:
                    baseTrait = dependencyTrait.split('_')[0]
                    dependencyIndex = imageTraits[dependencyCategory]['traits'].index(baseTrait)
                    dependencyReadableName = imageTraits[dependencyCategory]['dataframe']['readableName'][dependencyIndex]
                    dependencyColor = dependencyTrait.split('_')[1]
                    dependencyPath = imageTraits[dependencyCategory]['dataframe']['path'][dependencyIndex].replace(
                        '{COLOR}', dependencyColor)
                    dependencyTrait = f"{baseTrait}_{dependencyColor}"
                else:
                    dependencyIndex = imageTraits[dependencyCategory]['traits'].index(dependencyTrait)
                    dependencyReadableName = imageTraits[dependencyCategory]['dataframe']['readableName'][dependencyIndex]
                    dependencyColor = \
                        imageTraits[dependencyCategory]['dataframe']['colors'][dependencyIndex].split(',')[0]
                    dependencyPath = imageTraits[dependencyCategory]['dataframe']['path'][dependencyIndex].replace(
                        '{COLOR}', dependencyColor)

                dependencyObject = {"category": dependencyCategory, "trait": dependencyTrait, "readableName": dependencyReadableName, "path": dependencyPath,
                                    "color": dependencyColor, "dependencyOrigin": choice}

                printLevel(f"Working on Dependency:", 2)
                objectPrint(dependencyObject)

                if dependencyCategory not in imageSoFar:
                    imageSoFar[dependencyCategory] = {}

                if imageSoFar[dependencyCategory] == {} or imageSoFar[dependencyCategory]['isDependency'] is False:

                    imageDependencies[dependencyCategory] = dependencyObject

                    imageSoFar[dependencyCategory]['trait'] = dependencyTrait
                    imageSoFar[dependencyCategory]['path'] = dependencyPath
                    imageSoFar[dependencyCategory]['color'] = dependencyColor
                    imageSoFar[dependencyCategory]['readableName'] = dependencyReadableName
                    imageSoFar[dependencyCategory]['isDependency'] = True

                else:
                    printLevel(f"{dependencyCategory.title()} Trait Already Set - Skipping!", 2)

                applyIncompatibilities(traitIncompatibilities, imageTraits, imageIncompatibilities, choice)


def hardcodeLayer(image, sourceTrait, category, coloured):
    if category not in appliedCategories:
        appliedCategories.append(category)

    fullSource = image[sourceTrait]["trait"]
    source = (fullSource.split("_"))[0]
    traitIndex = traits[category]['traits'].index(source)
    readableName = traits[category]['dataframe']['readableName'][traitIndex]

    if "_none" in fullSource:
        path = f'./layers/{category}/{source}/{category}_{source}.png'
    else:
        path = f'./layers/{category}/{source}/{category}_{fullSource}.png'

    if coloured:
        color = image[sourceTrait]["color"]
        return {'category': category, 'trait': source, 'readableName': readableName, 'path': path, 'color': color,
                'isDependency': True}
    else:
        return {'category': category, 'trait': source, 'readableName': readableName, 'path': path, 'color': 'none',
                'isDependency': True}


def generateStandardLayer(category):
    choice = random.choices(traits[category]['traits'])[0]
    index = traits[category]['traits'].index(choice)
    path = traits[category]['dataframe']['path'][index]
    color = traits[category]['dataframe']['colors'][index]
    return {"trait": choice, "path": path, "color": color}


def generateDependentLayer(category, requiredBase, imageTraits, imageSoFar, applyDependentColor, dependentColor,
                           imageDependencies,
                           imageIncompatibilities):
    if category not in appliedCategories:
        appliedCategories.append(category)

    if category not in imageSoFar or imageSoFar[category] == {}:

        step = appliedCategories.index(category) + 1

        printLevel(f"{step}. Generating {category.title()} trait...", 2)

        imageSoFar[category] = {}

        if requiredBase:
            choice = requiredBase
        else:
            # choice = random.choices(imageTraits[category]['traits'], imageTraits[category]['weights'])[0]
            choice = random.choices(imageTraits[category]['traits'])[0]

        index = imageTraits[category]['traits'].index(choice)
        path = imageTraits[category]['dataframe']['path'][index]
        color = imageTraits[category]['dataframe']['colors'][index].split(',')[0]
        dependencySource = imageTraits[category]['dataframe']['dependencySource'][index]

        if dependencySource != 'none':
            traitsToMatch = imageTraits[category]['dataframe']['traitsToMatch'][index]
            imageSoFar[category]['dependencySource'] = dependencySource
            imageSoFar[category]['traitsToMatch'] = traitsToMatch

        if "{COLOR}" in path:
            if dependentColor != "none" and dependentColor is not None:
                path = path.replace('{COLOR}', dependentColor)
                printLevel(f"Set Dependent Color {dependentColor}!", 2)
            else:
                path = path.replace('{COLOR}', color)

        imageSoFar[category]['trait'] = choice
        imageSoFar[category]['path'] = path
        imageSoFar[category]['color'] = color
        imageSoFar[category]['readableName'] = imageTraits[category]['dataframe']['readableName'][index]

        printLevel(f"Randomly selected the following:", 2)
        objectPrint(imageSoFar[category])

        imageSoFar[category]['isDependency'] = False

        printLevel("", 2)
        printLevel(f"Getting {choice.title()} {category.title()} dependencies and incompatibilities...", 2)

        traitDependencies = imageTraits[category]['dataframe']['dependencies'][index].split(',')
        traitIncompatibilities = imageTraits[category]['dataframe']['incompatibilities'][index].split(',')

        if traitDependencies[0] != 'none':
            printLevel(f"       Dependencies: {traitDependencies}", 2)
        if traitIncompatibilities[0] != 'none':
            printLevel(f"       Incompatibilities: {traitIncompatibilities}", 2)

        if traitDependencies[0] != 'none' or traitIncompatibilities[0] != 'none':
            applyDependencies(traitDependencies, traitIncompatibilities, imageTraits, imageSoFar, imageDependencies,
                              imageIncompatibilities, choice)
        else:
            printLevel(f"No Dependencies or Incompatibilities - NOT Applying ANY!", 2)

        if color == "none" or color == dependentColor or dependentColor is None or dependentColor == 'none':
            return imageSoFar[category]
        else:
            return generateDependentLayer(category, imageTraits, imageSoFar, dependentColor, imageDependencies,
                                          imageIncompatibilities)
    elif applyDependentColor:
        if imageSoFar[category]['color'] != 'none':
            oldColor = imageSoFar[category]['color']
            imageSoFar[category]['category'] = category
            imageSoFar[category]['trait'] = imageSoFar[category]['trait'].replace(oldColor, dependentColor)
            imageSoFar[category]['path'] = imageSoFar[category]['path'].replace(oldColor, dependentColor)
            imageSoFar[category]['color'] = imageSoFar[category]['color'].replace(oldColor, dependentColor)
            imageSoFar[category]['isDependency'] = True
            return imageSoFar[category]
        else:
            return imageSoFar[category]
    else:
        printLevel(f"{category.title()} trait aleady set!", 2)
        return imageSoFar[category]


def addTokens(set):

    addedTokens = []

    # Add token Id to each image
    for item in set:
        num = random.randint(0, REQUIRED_IMAGES)

        while num in addedTokens:
            num = random.randint(0, REQUIRED_IMAGES)

        addedTokens.append(num)
        item["tokenId"] = num




# Returns true if all images are unique
def checkImagesAreUnique(set):
    seen = list()
    isUnique = not any(i in seen or seen.append(i) for i in set)

    if not isUnique:
        sys.exit("Images not unique!")
    else:
        return


def applyDependentColors(image, dependencySource, categorys):
    dependentColor = image[dependencySource]['path'].split("_")[-1].replace(".png", "")

    for cat in categorys:



        oldColor = image[cat]['path'].split("_")[-1].replace(".png", "")
        srcTrait = image[dependencySource]['trait'].split("_")[0]

        if cat == "ear":
            x = 45

        isColored = ((image[cat]['path'].split("/")[-1]).count("_")) > 1
        isBackground = cat == "background"

        if isColored or isBackground:

            skip = False
            isSpecialEyebrow = False
            isSpecialEar = False

            if cat == "eyebrow":

                isSpecialEyebrow = "Scar" in image['eyebrow']['trait']

                if not isSpecialEyebrow:
                    skip = True
                else:
                    skip = False

            if cat == "ear":

                earPathFolders = (image['ear']['path']).count("/")

                if earPathFolders <= 3:
                    isSpecialEar = False
                    skip = True
                elif earPathFolders >= 4:

                    skip = False
                    isSpecialEar = True

            if not skip:
                if oldColor != dependentColor and oldColor != 'none':

                    if isSpecialEyebrow:
                        trt = f'{srcTrait}Scar'
                        pth = f'./layers/eyebrow/scar/{trt}/eyebrow_{trt}_{dependentColor}.png'

                        image[cat]['trait'] = trt
                        image[cat]['path'] = pth
                        image[cat]['color'] = dependentColor
                    elif isSpecialEar:

                        srcTrait = image[cat]['trait']

                        trt = srcTrait
                        pth = f'./layers/ear/{srcTrait}/{cat}_{trt}_{dependentColor}.png'

                        image[cat]['trait'] = trt
                        image[cat]['path'] = pth
                        image[cat]['color'] = dependentColor
                    else:
                        image[cat]['trait'] = image[cat]['trait'].replace(oldColor, dependentColor)
                        image[cat]['path'] = image[cat]['path'].replace(oldColor, dependentColor)
                        image[cat]['color'] = image[cat]['color'].replace(oldColor, dependentColor)

                    image[cat]['isDependency'] = True

    return image


# A recursive function to generate unique image combinations
def create_new_image(new_image, requiredBase, rarityLevel, traitsToRemove, finalImages, traitDistribution,
                     traitDistributionCount, retryCount):
    imageTraits = copy.deepcopy(traits)

    imageDependencies, imageIncompatibilities = {}, {}

    new_image["base"] = generateDependentLayer("base", requiredBase, imageTraits, new_image, False, None,
                                               imageDependencies,
                                               imageIncompatibilities)

    dependencySource = new_image['base']['dependencySource']

    if requiredBase == "robot":
        x = 2

    traitsToMatch = new_image['base']['traitsToMatch'].split(',')

    new_image["back"] = generateDependentLayer("back", None, imageTraits, new_image, False, None, imageDependencies,
                                               imageIncompatibilities)

    new_image["skin"] = generateDependentLayer("skin", None, imageTraits, new_image, False, None, imageDependencies,
                                               imageIncompatibilities)
    if dependencySource == "skin":
        new_image["hand"] = hardcodeLayer(new_image, "skin", "hand", True)
    else:
        new_image["hand"] = hardcodeLayer(new_image, "skin", "hand", False)

    new_image["eyebrow"] = generateDependentLayer("eyebrow", None, imageTraits, new_image, False, None,
                                                  imageDependencies,
                                                  imageIncompatibilities)

    new_image["clothes"] = generateDependentLayer("clothes", None, imageTraits, new_image, False, None,
                                                  imageDependencies,
                                                  imageIncompatibilities)

    new_image["neckwear"] = generateDependentLayer("neckwear", None, imageTraits, new_image, False, None,
                                                   imageDependencies,
                                                   imageIncompatibilities)

    new_image["ear"] = generateDependentLayer("ear", None, imageTraits, new_image, False, None, imageDependencies,
                                              imageIncompatibilities)

    new_image["hair"] = generateDependentLayer("hair", None, imageTraits, new_image, False, None, imageDependencies,
                                               imageIncompatibilities)

    new_image["nose"] = generateDependentLayer("nose", None, imageTraits, new_image, False, None, imageDependencies,
                                               imageIncompatibilities)

    new_image["eye"] = generateDependentLayer("eye", None, imageTraits, new_image, False, None, imageDependencies,
                                              imageIncompatibilities)

    new_image["eyewear"] = generateDependentLayer("eyewear", None, imageTraits, new_image, False, None,
                                                  imageDependencies,
                                                  imageIncompatibilities)

    new_image["headwear"] = generateDependentLayer("headwear", None, imageTraits, new_image, False, None,
                                                   imageDependencies, imageIncompatibilities)

    new_image["mouth"] = generateDependentLayer("mouth", None, imageTraits, new_image, False, None, imageDependencies,
                                                imageIncompatibilities)

    new_image["handheld"] = generateDependentLayer("handheld", None, imageTraits, new_image, False, None,
                                                   imageDependencies,
                                                   imageIncompatibilities)

    new_image["rarity"] = rarityLevel

    new_image["background"] = generateDependentLayer("background", None, imageTraits, new_image, False, None,
                                                     imageDependencies, imageIncompatibilities)

    backPosition = imageTraits['base']['dataframe'].loc[imageTraits['base']['dataframe']['trait'] == requiredBase][
        'backTraitPosition'].values[0]

    correctOrder = [
    'base', 'background', 'pattern', 'texture', 'back', 'skin', 'clothes',
    'hair', 'ear', 'neckwear', 'eyebrow', 'hand', 'handheld', 'nose', 'eye', 'eyewear', 'headwear', 'mouth', 'rarity']



    switchPos = imageTraits['base']['dataframe'].loc[imageTraits['base']['dataframe']['trait'] == requiredBase][
        'switchPosition'].values[0]

    if switchPos != "none":
        originValue = correctOrder[correctOrder.index(switchPos.split("-")[0])]
        correctOrder.remove(originValue)
        dest = correctOrder.index(switchPos.split("-")[1])
        destNxt = dest + 1
        correctOrder.insert(destNxt, originValue)

    new_image = OrderedDict((k, new_image[k]) for k in correctOrder)

    if backPosition == "behind":
        new_image.move_to_end('back', last=False)
    else:
        new_image.move_to_end('back', last=True)

    new_image.move_to_end('texture', last=False)

    new_image.move_to_end('pattern', last=False)

    new_image.move_to_end('background', last=False)

    new_image.move_to_end('base', last=False)

    new_image = applyDependentColors(new_image, dependencySource, traitsToMatch)

    for trait in traitsToRemove:
        del new_image[trait]

    printLevel("Resulting Image:", 2)

    nonUniqueTraits = ["eye", "mouth", "nose", "background", "texture"]
    subNew_image = copy.deepcopy(new_image)
    subAll_images = copy.deepcopy(all_images)

    for tr in nonUniqueTraits:
        del subNew_image[tr]

    if len(subAll_images) > 0:
        for trAll in nonUniqueTraits:
            subAll_images = [{k: v for k, v in d.items() if k != trAll} for d in subAll_images]

    evenDistribution = True

    for key, value in new_image.items():
        if isinstance(value, Dict) and key in traitDistributionCount[requiredBase] and key in traitDistribution[
            requiredBase]:
            traitLimit = traitDistribution[requiredBase][key][value['trait']]
            currentTraitCount = traitDistributionCount[requiredBase][key][value['trait']]

            if currentTraitCount >= traitLimit:
                evenDistribution = False
                break

    if not evenDistribution:
        retryCount = retryCount + 1

    if retryCount >= 100:
        evenDistribution = True

    if subNew_image not in subAll_images and new_image not in all_images and evenDistribution:

        for key, value in new_image.items():
            if isinstance(value, Dict) and key in traitDistributionCount[requiredBase]:
                traitDistributionCount[requiredBase][key][value['trait']] = traitDistributionCount[requiredBase][key][
                                                                                value['trait']] + 1

        return new_image, traitDistributionCount
    else:
        newDict = OrderedDict()

        return create_new_image(newDict, requiredBase, rarityLevel, traitsToRemove, all_images, traitDistribution,
                                traitDistributionCount, retryCount)


handElements = ['hand', 'handheld']
backElements = ['back']

collectionSplits = \
    {
        "hasNoBackAndHand": {
            "traitsToRemove": [elem for elem in categories if elem in (handElements + backElements)],
            "percentage": 25
        },
        "hasBackAndHand": {
            "traitsToRemove": [],
            "percentage": 25
        },
        "hasBack": {
            "traitsToRemove": [elem for elem in categories if elem in handElements],
            "percentage": 25
        },
        "hasHand": {
            "traitsToRemove": [elem for elem in categories if elem in backElements],
            "percentage": 25
        }
    }

printLevel(f"-----------------------------------", 1)
printLevel(f"Generating Images...", 1)
printLevel(f"-----------------------------------", 1)

for rarityLevel, rarityCount in baseCounts.items():

    baseNum = percentage(rarityCount, TOTAL_IMAGES)

    baseList = list(df.loc[df['rarity'] == rarityLevel].trait)
    baseOccur = len(baseList)

    traitDistribution = {}
    traitDistributionCount = {}

    baseDict = {}
    for b in baseList:
        baseDict[b] = int(baseNum / baseOccur)

    for baseKey, vVal in baseDict.items():

        catDf = traits['base']['dataframe']

        catDf.loc[(catDf['category'] == "base") & (catDf['trait'] == baseKey)]['trait'].tolist()

        try:
            baseDeps = catDf.loc[(catDf['category'] == "base") & (catDf['trait'] == baseKey)][
                'dependencies'].item().split(',')
        except:
            x = 4

        for bDep in baseDeps:
            currCat = bDep.split(':')[0]
            if currCat in traitsToDist:
                currDeps = bDep.split(':')[1].split('|')

                colouredDeps = [k for k in currDeps if '_{COLOR}' in k]

                elementsToAdd = []

                if len(colouredDeps) > 0:
                    for coloredDep in currDeps:
                        traitName = coloredDep.split('_')[0]
                        colourDf = traits[currCat]['dataframe']
                        colors = (colourDf.loc[colourDf['trait'] == traitName]['colors'].item()).split(',')
                        for color in colors:
                            elementsToAdd.append(f"{traitName}_{color}")

                    currDeps = ([x for x in currDeps if "_{COLOR}" not in x]) + elementsToAdd

                numOfDeps = len(currDeps)
                isEven = numOfDeps % vVal == 0
                cnt = vVal / numOfDeps
                noDecimal = int(cnt)

                if cnt < 1 or noDecimal < 1:
                    cnt = 1
                    # sys.exit(
                    #     f'ERROR: Zero distribution for Category {currCat} for Base {baseKey} - WTF!')

                if baseKey not in traitDistribution:
                    traitDistribution[baseKey] = {}
                    traitDistributionCount[baseKey] = {}

                for currDep in currDeps:

                    if currCat not in traitDistribution[baseKey]:
                        traitDistribution[baseKey][currCat] = {}
                        traitDistributionCount[baseKey][currCat] = {}

                    if currDep not in traitDistribution[baseKey][currCat]:
                        traitDistribution[baseKey][currCat][currDep] = None
                        traitDistributionCount[baseKey][currCat][currDep] = None

                    if isEven:
                        traitDistribution[baseKey][currCat][currDep] = cnt
                        traitDistributionCount[baseKey][currCat][currDep] = 0
                    else:
                        traitDistribution[baseKey][currCat][currDep] = noDecimal
                        traitDistributionCount[baseKey][currCat][currDep] = 0

                if not isEven:
                    remainder = vVal - (noDecimal * numOfDeps)

                    for i in range(remainder):
                        num = i + 1
                        catToAddTo = random.choices(currDeps)[0]
                        traitDistribution[baseKey][currCat][catToAddTo] = (traitDistribution[baseKey][currCat][
                            catToAddTo]) + 1

                total = sum(traitDistribution[baseKey][currCat].values())

        iterNum = 0

        printLevel(f"Generating {baseKey.title()} Bases ⏳ ", 1)

        for key, value in collectionSplits.items():
            perc = value['percentage']
            traitsToRemove = value['traitsToRemove']
            ttl = percentage(perc, vVal, True) + iterNum
            ttlDec = percentage(perc, vVal, False)

            splitIsEven = (ttlDec % 2) == 0

            splitLen = len(list(collectionSplits.keys()))

            if not splitIsEven and key == "hasNoBackAndHand":
                ttlSplit = ttl * splitLen
                fullSplit = ttlDec * splitLen
                splitRemainder = fullSplit - ttlSplit

                if (splitRemainder % 2) != 0:
                    sys.exit("fuck")

                ttl = ttl + int(splitRemainder)


            newDict = OrderedDict()

            for x in range(iterNum, ttl):
                retryCount = 0
                new_trait_image, traitDistributionCount = create_new_image(newDict, baseKey, rarityLevel,
                                                                           traitsToRemove, all_images,
                                                                           traitDistribution, traitDistributionCount,
                                                                           retryCount)
                all_images.append(new_trait_image)

            iterNum = iterNum + ttl

        printLevel(f"Generated {baseKey.title()} Bases ✅", 1)

        printLevel(f"-------------------------------------", 1)

checkImagesAreUnique(all_images)

addTokens(all_images)

# Get Trait Counts
traitCounts = {}
traitCountsDataframes = {}

appliedCategories.append('texture')
appliedCategories.append('background')
# appliedCategories.append('pattern')

appliedCategories.insert(1, appliedCategories.pop())
appliedCategories.insert(2, appliedCategories.pop())

appliedCategories.pop()

for category in appliedCategories:
    traitCounts[f"{category}"] = {}
    traitCountsDataframes[f"{category}"] = {}
    for item in traits[f"{category}"]["traits"]:
        traitCounts[f"{category}"][item] = 0

for category in appliedCategories:
    for image in all_images:
        if category in image:
            x = image[f"{category}"]["trait"]
            if image[f"{category}"]["color"] != "none" and "_" in x:
                x = x.split("_")[0]
            if x in traitCounts[f"{category}"]:
                traitCounts[f"{category}"][x] += 1
    traitCountsDataframes[f"{category}"] = pd.DataFrame(traitCounts[category].items(), columns=['trait', 'traitCount'])

for filename in os.listdir(OUTPUT_PATH):
    file_path = os.path.join(OUTPUT_PATH, filename)
    try:
        if os.path.isfile(file_path) or os.path.islink(file_path):
            os.unlink(file_path)
        elif os.path.isdir(file_path):
            shutil.rmtree(file_path)
    except Exception as e:
        print('Failed to delete %s. Reason: %s' % (file_path, e))

if genJSON:
    printLevel("Exporting Resulting JSON...", 1)
    printLevel(f"------------------------------------", 1)
    exportJson = []

    for item in all_images:

        trtDict = {}
        trtAttributes = []

        for field in jsonFields:
            indDict = {}
            if field != "rarity" and field != "tokenId":

                traitCat = field.title()
                indDict["trait_type"] = traitCat

                if field in item:
                    readableTraitName = item[field]['readableName']
                    indDict["value"] = readableTraitName
                    trtAttributes.append(indDict)
                else:
                    indDict["value"] = "None"
                    trtAttributes.append(indDict)

        tokenStr = str(item["tokenId"])
        trtDict['image'] = pinataURL.replace("[TOKEN_ID]", tokenStr)
        trtDict["tokenId"] = item["tokenId"]
        trtDict['name'] = f"Clover #{tokenStr}"
        trtDict["rarity"] = (item["rarity"]).title()
        trtDict["attributes"] = trtAttributes

        # Export individual Traits to JSON
        fileName = individualTraitsJSON.replace("{TOKEN_ID}", tokenStr)
        with open(fileName, 'w') as fp:
            json.dump(trtDict, fp, indent=2)

        exportJson.append(trtDict)

    with open(allTraitsJSON, 'w') as fp:
        json.dump(exportJson, fp, indent=2)

    printLevel(f"Exported JSON", 1)
    printLevel(f"-------------------------------------", 1)

count = 0
if genImages:
    printLevel("Exporting Resulting Images...", 1)
    printLevel(f"-----------------------------------", 1)

    for item in all_images:
        currBase = (item['base']['trait']).title()
        printLevel(f"Exporting {currBase} {count + 1}/{len(all_images)}", 0)

        if item['base']['trait'] == "pirate":
            y = 4

        currentAppliedCategories = list(item.keys())
        toRemove = [cat for cat in currentAppliedCategories if cat not in appliedCategories]

        for elem in toRemove:
            if elem in currentAppliedCategories:
                currentAppliedCategories.remove(elem)

        if NO_BACKGROUND:
            currentAppliedCategories.remove("texture")

        for category in currentAppliedCategories[1:]:
            if category == currentAppliedCategories[1]:
                if NO_BACKGROUND:
                    baseLayer = Image.open("./layers/background/background_transparent.png").convert('RGBA')
                else:
                    background = Image.open(item['background']['path']).convert('RGBA')

                    contrastEnhancer = ImageEnhance.Contrast(background)
                    contrastFactor = 0.5
                    contrastBackground = contrastEnhancer.enhance(contrastFactor)

                    pattern = Image.open(item['pattern']['path']).convert('RGBA')
                    finalPattern = ReduceOpacity(pattern, PATTERN_OPACITY)
                    baseLayer = Image.alpha_composite(contrastBackground, finalPattern)
            else:
                if category in item:
                    nextLayer = Image.open(item[category]["path"]).convert('RGBA')
                    baseLayer = Image.alpha_composite(baseLayer, nextLayer)

        file_name = str(item["tokenId"]) + "_" + item['base']['trait'] + ".png"
        outputPath = f"{OUTPUT_PATH}/{file_name}"

        if TWEAK_IMAGE:
            brightnessEnhancer = ImageEnhance.Brightness(baseLayer)
            brightnessFactor = 1.10
            brighterImage = brightnessEnhancer.enhance(brightnessFactor)

            contrastEnhancer = ImageEnhance.Contrast(brighterImage)
            contrastFactor = 0.85
            contrastImage = contrastEnhancer.enhance(contrastFactor)

            saturationEnhancer = ImageEnhance.Color(contrastImage)
            saturationFactor = 1.25
            saturationImage = saturationEnhancer.enhance(saturationFactor)

            if not NO_BACKGROUND:
                noiseOverlay = Image.open('./layers/noise/noise_overlay.png').convert('RGBA')
                finalWithNoise = Image.alpha_composite(saturationImage, noiseOverlay)
                finalWithNoise.save(outputPath)
            else:
                saturationImage.save(outputPath)
        else:
            baseLayer.save(outputPath)

        if ADD_DEBUG:

            img = Image.open(outputPath)
            draw = ImageDraw.Draw(img)

            x = 0
            margin = 22

            for category in currentAppliedCategories:

                if currentAppliedCategories.index(category) == 0:
                    font = ImageFont.truetype(r'./font/VT323-Regular.ttf', 30)
                    draw.text((5, x), f"Base: {item['base']['trait']} [#{count}]", (0, 0, 0), font=font)
                    x += margin + 10
                    font = ImageFont.truetype(r'./font/VT323-Regular.ttf', 25)
                    traitCount = len(item.keys()) - 4
                    draw.text((5, x), f"Trait Count: {traitCount}", (0, 0, 0), font=font)
                    x += margin + 7.5

                    # Rarity Level
                    font = ImageFont.truetype(r'./font/VT323-Regular.ttf', 25)
                    draw.text((5, x), f"Rarity Level: {item['rarity']}", (0, 0, 0), font=font)
                    x += margin + 7.5

                else:
                    if category in item:
                        font = ImageFont.truetype(r'./font/VT323-Regular.ttf', 20)
                        draw.text((5, x), f"- {category.title()}: {item[category]['trait']}", (0, 0, 0), font=font)
                        x += margin

            img.save(outputPath)
        count = count + 1

    printLevel(f"-------------------------------------", 1)
    printLevel(f"Exported {len(all_images)} Images", 1)
    printLevel(f"-------------------------------------", 1)


def atoi(text):
    return int(text) if text.isdigit() else text


def natural_keys(text):
    return [atoi(c) for c in re.split(r'(\d+)', text)]


if genGIFMP4:
    printLevel(f"Generating GIF...", 1)
    fp_in = f"{OUTPUT_PATH}/*.png"
    gifOutputFile = "./output/final.gif"

    if os.path.exists(gifOutputFile):
        os.remove(gifOutputFile)

    images = glob.glob(fp_in)
    images.sort(key=natural_keys)

    img, *imgs = [Image.open(f) for f in images]
    img.save(fp=gifOutputFile, format='GIF', append_images=imgs,
             save_all=True, duration=GIF_SPEED, loop=0)

    printLevel(f"Exported GIF!", 1)
    printLevel(f"-----------------------------------", 1)

    printLevel(f"Generating MP4...", 1)

    mp4OutputFile = "./output/final.mp4"

    if os.path.exists(mp4OutputFile):
        os.remove(mp4OutputFile)

    clip = mp.VideoFileClip(gifOutputFile)
    clip.write_videofile(mp4OutputFile)

    printLevel(f"Exported MP4!", 1)
    printLevel(f"-----------------------------------", 1)

sorted = {}

with contextlib.redirect_stdout(None):
    for key, value in traitCountsDataframes.items():
        print(key, value)
        traitCountsDataframes[key].sort_values(by=['traitCount'], inplace=True)
        traitCountsDataframes[key].reset_index(drop=True, inplace=True)

# Graph Plotting
if genGraphs:

    printLevel("Generating Graphs...", 1)

    a = 0
    b = 0
    colors = ['#1f77b4', '#ff7f0e']
    secColors = ['#9467bd', '#8c564b']
    secondAxis = False

    leng = len(appliedCategories)

    z = 0
    y = 0
    for cnt in range(0, int(leng / 2)):

        fig, axes = plt.subplots(nrows=2, ncols=1, figsize=(16, 10))

        traitCountsDataframes[appliedCategories[z]].plot.bar(x='trait', y='traitCount', legend=False, ax=axes[0],
                                                             color=colors)
        axes[0].title.set_text(appliedCategories[z].title())
        axes[0].set_xlabel(None)
        axes[0].yaxis.set_major_locator(MaxNLocator(integer=True))

        y = z + 1

        traitCountsDataframes[appliedCategories[y]].plot.bar(x='trait', y='traitCount', legend=False, ax=axes[1],
                                                             color=secColors)
        axes[1].title.set_text(appliedCategories[y].title())
        axes[1].set_xlabel(None)
        axes[1].yaxis.set_major_locator(MaxNLocator(integer=True))

        outputName = f'./graphs/{cnt}. {appliedCategories[z].title()}_&_{appliedCategories[y].title()}.png'

        z = z + 2
        y = z + 1

        if os.path.exists(outputName):
            os.remove(outputName)

        plt.tight_layout()
        plt.savefig(outputName)

    printLevel(f"Graphs Generated!", 1)
    printLevel(f"-----------------------------------", 1)
