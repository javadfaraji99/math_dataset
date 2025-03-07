import json

# Function to read JSON file
def read_json_file(file_path):
    with open(file_path, 'r') as file:
        return json.load(file)

# Function to find elements with level 5 and type Geometry
def find_geometry_level_5(json_data):
    results = []
    for item in json_data:
        if item.get("level") == "Level 5" and item.get("type") == "Geometry":
            results.append(item)
    return len(results)

# File path to your JSON file
file_path = 'math_dataset_train.json'

# Read JSON data from file
json_data = read_json_file(file_path)

# Find and print elements with level 5 and type Geometry
geometry_level_5 = find_geometry_level_5(json_data)
print(json.dumps(geometry_level_5, indent=4))
