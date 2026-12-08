# Problem 1

# import arcpy 
import arcpy

# 'def' defines a function
# 'printFeatureClassNames is the functions name
# workspace is the the input (folder or geodatabase)
# arcpy.env.workspace tells ArcPy whihc folder/geodatabase to look at
# arcpy.ListFeatureClasses() returns a list of feature class names that are in the current workspace
# feature_classes stores the names in a list whiel feature_class is the individual feature class
# for loop is what is looping through workspace
# arcpy.Describe() used on feature_classes where .shapeType property states whether geometry is a point, polyline, or polygon
# print function prints the feature class name pulled from feature class list, and describes what its geometry is

def printFeatureClassNames(workspace): 
    arcpy.env.workspace = workspace
    feature_classes = arcpy.ListFeatureClasses()
    for feature_class_name in feature_classes:
        description = arcpy.Describe(feature_class_name)
        print(f"{feature_class_name} is a {description.shapeType}")

# printFeatureClassNames includes link of where project folders/geodatabases are located so it knows where to pull feature classes from
# r" is used as raw string so Python can handle the windows backslashes
printFeatureClassNames(r"C:/Users/obars/OneDrive/Documents/ArcGIS/Projects/Assignment2/hw2.gdb")

//////


# Problem 2

import arcpy

# inputFc is the name of the feature class/shapefile I want to examine
# workspace is the folder/geodatabase where that dataset is kept
# field.name is the attribute name
# field.type is the data type (ie Integer, Single, Double, String) 

def printNumericalFieldNames(inputFc, workspace):
    arcpy.env.workspace = workspace
    fields = arcpy.ListFields(inputFc)

# 'for' loop used to examine each field individually so I know which ones to keep
# 'field' represent one individual attribute field
# 'fields' is the list with all of the fields
# 'field.name' is a way to access the name of the current field
# field.type used to check whether field is a numerical value (returns only Integer, Single, Double)
# print statement prints the field name from the fields list and the field type (ie integer/single/double, etc)
    
    for field in fields:
        if field.type in ["Integer", "Single", "Double"]:
            print(f"{field.name} is a {field.type}")


# workspace is labeled to call from feature classes folder/geodatabase (ie hw2.gdb)

workspace = r"C:\Users\obars\OneDrive\Documents\ArcGIS\Projects\Assignment2\hw2.gdb"

# print function list the name of feature class and prints the feature classes that are an integer, single, double, from those feature classes
# \n creates a new line helping separate the results
print("\nHospitals:")
printNumericalFieldNames("hospitals", "workspace")

print("\nFacilities:")
printNumericalFieldNames("facilities", "workspace")

print("\nZip Areas:")
printNumericalFieldNames("zip_areas", "workspace")

print("\nBike Routes:")
printNumericalFieldNames("bike_routes", "workspace")

print("\nParks:")
printNumericalFieldNames("parks", "workspace")

print("\nBlock Groups:")
printNumericalFieldNames("block_groups", "workspace")

print("\nMy Table:")
printNumericalFieldNames("mytable", "workspace")



//////


# Problem 3

import arcpy
import os


# input_geodatabase is the existing geodatabase that contains feature classes needed
# shapeType is the geometry type I want to export (ie Polygon, Polyine, Point)
# output_geodatabase is the path where the new geodatabase will be created

def exportFeatureClassesByShapeType(input_geodatabase, shapeType, output_geodatabase):
    arcpy.env.workspace = input_geodatabase
    feature_classes = arcpy.ListFeatureClasses()

    out_folder_path = os.path.dirname(output_geodatabase)
    out_folder_name = os.path.basename(output_geodatabase)

# CreateFileGDB creates the new geodatabase (once)
    arcpy.management.CreateFileGDB(out_folder_path, out_folder_name)

# for feature_class in feature_classes statement checks each feature class in the input geodatabase
    for feature_class in feature_classes:
        description = arcpy.Describe(feature_class)

# description.shapeType == shapeType comapres the geometry type to the type needed
# os.path.join() combines the output geodatabase path with the feature class name to make the destination path
# CopyFeatures copies the features to the geodatabase path that matches
        if description.shapeType == shapeType:
            output_path = os.path.join(output_geodatabase, feature_class)
            arcpy.management.CopyFeatures(feature_class, output_path)

    arcpy.env.workspace = output_geodatabase
    print("Feature classes in", out_folder_name, ":", arcpy.ListFeatureClasses())


# call for Problem 2

# input_gdb is where we call from to access the stored feature classses in the original hw2.gdb

input_gdb = r"C:\Users\obars\OneDrive\Documents\ArcGIS\Projects\Assignment2\hw2.gdb"

# exportFeatureClassesByShapeType, we call from the original input_gdb, label the new geodatabase (ie Point, Polyline, Polygon)
# then we create a new geodatabase that only contains those feature classes that match in geometry type
exportFeatureClassesByShapeType(input_gdb, "Point", r"C:\Users\obars\OneDrive\Documents\ArcGIS\Projects\Assignment2\Point.gdb"),

exportFeatureClassesByShapeType(input_gdb, "Polyline", r"C:\Users\obars\OneDrive\Documents\ArcGIS\Projects\Assignment2\Polyline.gdb")

exportFeatureClassesByShapeType(input_gdb, "Polygon", r"C:\Users\obars\OneDrive\Documents\ArcGIS\Projects\Assignment2\Polygon.gdb")


//////

import arcpy
import os

gdb = r"C:\Users\obars\OneDrive\Documents\ArcGIS\Projects\Assignment2\hw2.gdb"

inputFc = os.path.join(gdb, "block_groups")
inputTable = os.path.join(gdb, "mytable")
workspace = gdb

idFieldInputFc = "FIPS"
idFieldTable = "FIPS"







# Problem 4

import arcpy
import os

def exportAttributeJoin(inputFc, idFieldInputFc, inputTable, idFieldTable, workspace):

    # Create a temporary feature layer
    layerName = "new_join_layer"
    arcpy.management.MakeFeatureLayer(inputFc, layerName)

    # Join the table to the feature class
    arcpy.management.AddJoin(layerName, idFieldInputFc, inputTable, idFieldTable, "KEEP_ALL")

    # Export the joined features
    outputFc = os.path.join(workspace, "joined_output")
    arcpy.management.CopyFeatures(layerName, outputFc)

    # Collect IDs from the join table
    tableIDs = set()

    cursor = arcpy.da.SearchCursor(inputTable, [idFieldTable])

    try:
        for row in cursor:
            if row[0] is not None:
                tableIDs.add(row[0])

    except Exception as e:
        print("Error with reading attribute table:", e)

    finally:
        del cursor

    # Count matched and unmatched input features
    totalRecords = 0
    matchedRecords = 0

    cursor = arcpy.da.SearchCursor(inputFc, [idFieldInputFc])

    try:
        for row in cursor:
            totalRecords += 1

            if row[0] is not None and row[0] in tableIDs:
                matchedRecords += 1

    except Exception as e:
        print("Error reading feature class:", e)

    finally:
        del cursor

    unmatchedRecords = totalRecords - matchedRecords

    # Print the results
    print("Total input records:", totalRecords)
    print("Matched:", matchedRecords)
    print("Unmatched:", unmatchedRecords)
    print("Output feature class:", outputFc)

    # Delete the temporary layer
    arcpy.management.Delete(layerName)

# call for problem 4

gdb = r"C:\Users\obars\OneDrive\Documents\ArcGIS\Projects\Assignment2\hw2.gdb"

# defines inputFc and inputTable and what attribute features I want to join
# gdb declares what workspace I want it saved in
inputFc = os.path.join(gdb, "block_groups")
inputTable = os.path.join(gdb, "mytable")
workspace = gdb

idFieldInputFc = "FIPS"
idFieldTable = "FIPS"


# exportAttributeJoin lists the results of our join, how many mmatched/unmatched records there are and lists to output feature class with its path

exportAttributeJoin(
    inputFc,
    idFieldInputFc,
    inputTable,
    idFieldTable,
    workspace
)

# The other feature classes did not have valid attribute names that I could join (ie FIPS joined with FIPS), so I just joined mytable and Block_groups even though they are the same. Is there a way to join tother feature classes like Parks joined with Hospitals even if there is not a valid attribute name to join them with??

//////

# Delete the temporary layer
arcpy.management.Delete("joined_output")
