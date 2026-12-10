# Assignmnet 2 - Revised
# GEOG:3050
# Owen Barstad
# Hawk ID: obarstad


import arcpy
import os

arcpy.env.overwriteOutput = True

workspace = r"S:\2026_Fall\SEES-3050\STUDENT\obarstad\Assignment2\Assignment2\hw2.gdb"


# Problem 1


# Print the names and geometry types of all feature classes.
# workspace is the folder or geodatabase containing the feature classes.

def printFeatureClassNames(workspace):

    if not workspace or not arcpy.Exists(workspace):
        raise ValueError("Workspace does not exist.")

    try:
        arcpy.env.workspace = workspace
        featureClasses = arcpy.ListFeatureClasses()

        if not featureClasses:
            print("No feature classes found.")
            return

        for featureClass in featureClasses:
            description = arcpy.Describe(featureClass)
            print(featureClass, "is a", description.shapeType)

    except arcpy.ExecuteError:
        print(arcpy.GetMessages(2))
        raise

    except Exception as error:
        print("Error:", error)
        raise


# Call Problem 1
printFeatureClassNames(workspace)


# Problem 2


# Print the names and types of all numeric fields in a feature class.
# inputFc is the feature class to examine.
# workspace is the geodatabase containing the feature class.

def printNumericalFieldNames(inputFc, workspace):

    if not workspace or not arcpy.Exists(workspace):
        raise ValueError("Workspace does not exist.")

    if not inputFc:
        raise ValueError("Input feature class is required.")

    try:
        arcpy.env.workspace = workspace

        inputPath = inputFc

        if not os.path.isabs(inputFc):
            inputPath = os.path.join(workspace, inputFc)

        if not arcpy.Exists(inputPath):
            raise ValueError("Input feature class does not exist.")

        fields = arcpy.ListFields(inputPath)

        numericalTypes = [
            "SmallInteger",
            "Integer",
            "BigInteger",
            "Single",
            "Double"
        ]

        for field in fields:
            if field.type in numericalTypes:
                print(field.name, "is a", field.type)

    except arcpy.ExecuteError:
        print(arcpy.GetMessages(2))
        raise

    except Exception as error:
        print("Error:", error)
        raise


# Calls Problem 2
printNumericalFieldNames("hospitals", workspace)
printNumericalFieldNames("facilities", workspace)
printNumericalFieldNames("zip_areas", workspace)
printNumericalFieldNames("bike_routes", workspace)
printNumericalFieldNames("parks", workspace)
printNumericalFieldNames("block_groups", workspace)
printNumericalFieldNames("mytable", workspace)


# Problem 3


# Export feature classes into separate geodatabases based on geometry type.
# input_geodatabase is the original geodatabase.
# shapeType is the geometry type to export.
# output_geodatabase is the destination geodatabase.

def exportFeatureClassesByShapeType(input_geodatabase, shapeType, output_geodatabase):

    if not input_geodatabase or not arcpy.Exists(input_geodatabase):
        raise ValueError("Input geodatabase does not exist.")

    if shapeType not in ["Point", "Polyline", "Polygon"]:
        raise ValueError("Invalid geometry type.")

    try:
        arcpy.env.workspace = input_geodatabase
        featureClasses = arcpy.ListFeatureClasses()

        if not featureClasses:
            raise ValueError("No feature classes found.")

        outputFolder = os.path.dirname(output_geodatabase)
        outputName = os.path.basename(output_geodatabase)

        if not os.path.exists(outputFolder):
            raise ValueError("Output folder does not exist.")

        if not arcpy.Exists(output_geodatabase):
            arcpy.management.CreateFileGDB(outputFolder, outputName)

        for featureClass in featureClasses:

            inputPath = os.path.join(input_geodatabase, featureClass)
            description = arcpy.Describe(inputPath)

            if description.shapeType.lower() == shapeType.lower():

                outputPath = os.path.join(output_geodatabase, featureClass)

                arcpy.management.CopyFeatures(inputPath, outputPath)

        arcpy.env.workspace = output_geodatabase
        print("Feature classes in", outputName, ":", arcpy.ListFeatureClasses())

    except arcpy.ExecuteError:
        print(arcpy.GetMessages(2))
        raise

    except Exception as error:
        print("Error:", error)
        raise




# Calls Problem 3
outputFolder = os.path.dirname(workspace)

exportFeatureClassesByShapeType(
    workspace,
    "Point",
    os.path.join(outputFolder, "Point.gdb")
)

exportFeatureClassesByShapeType(
    workspace,
    "Polyline",
    os.path.join(outputFolder, "Polyline.gdb")
)

exportFeatureClassesByShapeType(
    workspace,
    "Polygon",
    os.path.join(outputFolder, "Polygon.gdb")
)




# Problem 4


# Join a table to a feature class and export the joined feature class.
# inputFc is the feature class being joined.
# idFieldInputFc is the matching field in the feature class.
# inputTable is the table being joined.
# idFieldTable is the matching field in the table.
# workspace is the output geodatabase.

def exportAttributeJoin(inputFc, idFieldInputFc, inputTable, idFieldTable, workspace):

    if not workspace or not arcpy.Exists(workspace):
        raise ValueError("Workspace does not exist.")

    if not inputFc or not inputTable:
        raise ValueError("Both input datasets are required.")

    layerName = "new_join_layer"

    try:
        arcpy.env.workspace = workspace

        if not arcpy.Exists(inputFc):
            raise ValueError("Input feature class does not exist.")

        if not arcpy.Exists(inputTable):
            raise ValueError("Input table does not exist.")

        featureFields = {
            field.name.lower()
            for field in arcpy.ListFields(inputFc)
        }

        tableFields = {
            field.name.lower()
            for field in arcpy.ListFields(inputTable)
        }

        if idFieldInputFc.lower() not in featureFields:
            raise ValueError("Join field does not exist in feature class.")

        if idFieldTable.lower() not in tableFields:
            raise ValueError("Join field does not exist in table.")

        outputFc = os.path.join(workspace, "joined_output")

        if arcpy.Exists(layerName):
            arcpy.management.Delete(layerName)

        # Create a temporary feature layer.
        arcpy.management.MakeFeatureLayer(inputFc, layerName)

        # Join the table to the feature layer.
        arcpy.management.AddJoin(
            layerName,
            idFieldInputFc,
            inputTable,
            idFieldTable,
            "KEEP_ALL"
        )

        # Export the joined feature layer.
        arcpy.management.CopyFeatures(layerName, outputFc)

        # Collect IDs from the input table.
        tableIDs = set()

        with arcpy.da.SearchCursor(inputTable, [idFieldTable]) as cursor:
            for row in cursor:
                if row[0] is not None:
                    tableIDs.add(row[0])

        # Count matched and unmatched records.
        totalRecords = 0
        matchedRecords = 0

        with arcpy.da.SearchCursor(inputFc, [idFieldInputFc]) as cursor:
            for row in cursor:
                totalRecords += 1

                if row[0] is not None and row[0] in tableIDs:
                    matchedRecords += 1

        unmatchedRecords = totalRecords - matchedRecords

        print("Total records:", totalRecords)
        print("Matched records:", matchedRecords)
        print("Unmatched records:", unmatchedRecords)
        print("Output created:", outputFc)

        return outputFc

    except arcpy.ExecuteError:
        print(arcpy.GetMessages(2))
        raise

    except Exception as error:
        print("Error:", error)
        raise

    finally:
        if arcpy.Exists(layerName):
            arcpy.management.Delete(layerName)




# Call Problem 4
inputFc = os.path.join(workspace, "block_groups")
inputTable = os.path.join(workspace, "mytable")

exportAttributeJoin(
    inputFc,
    "FIPS",
    inputTable,
    "FIPS",
    workspace
)



# 