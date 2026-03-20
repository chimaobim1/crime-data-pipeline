# STAGE 1 — EXTRACT 
# In the terminal run this .... pip install requests pandas
import mysql.connector
import pandas as pd
import requests    # This loads a tool that alows Python to - send HTTP request, and communicate to the API

url = "https://data.police.uk/api/crimes-street/all-crime?lat=54.9069&lng=-1.3838&date=2024-01"  # the location where the data is located 

response = requests.get(url)   # Sending a request to the server “Give me this data”
data = response.json()    #Converts raw response into Python objects
print(type(data)) #List Containing many dictionaries
print(len(data)) #Shows number of records

print(data[0]) # “Give me the first item in the list


# STAGE 2 — TRANSFORM (JSON → TABLE)
# write this as your first code by puttting it at the top to cont stage 2 ( import pandas as pd)

df = pd.DataFrame(data)  # Take this messy list of dictionaries and turn it into a table
print(df.head())    #Shows first 5 rows
print(df.columns)
print(df['category'].value_counts()) #Looks at “category” column Counts how many times each crime appears

"""What we ve Done in Stage 2
✅ Converted raw API → structured table
✅ Inspected columns
✅ Performed basic analysis"""

#STAGE 3 — TRANSFORM PROPERLY (CLEAN + STRUCTURE)

"""Goal
Right now your data has problems:
Nested fields (location) ❌
Unnecessary columns ❌
Messy structure ❌"""

df = df[['category', 'location_type', 'month', 'location', 'outcome_status']] # Select Only Useful Columns df[...] means “Keep only these columns”

#Inspect the Problem Column
print(df['location'].iloc[0]) # df['location'] = Select column, .iloc[0] = Get first row

df['latitude'] = df['location'].apply(lambda x: x['latitude'] if x else None)  # df['location'] Get the column .apply(...)Run a function on EACH row lambda x: ...x = one row’s value x['latitude'] Get latitude from dictionary if x else None If empty → don’t crash
df['longitude'] = df['location'].apply(lambda x: x['longitude'] if x else None) # Same as above a new column has been created 
df = df.drop(columns=['location'])
"""drop() = remove column
columns=['location'] = specify which"""

df['outcome'] = df['outcome_status'].apply(lambda x: x.get('category') if isinstance(x, dict) else None)

df = df.drop(columns=['outcome_status'])

print(df.head())

"""WHAT YOU JUST DID (IMPORTANT)
You performed:
✅ Data Transformation
Selected columns
Extracted nested fields
Cleaned structure"""

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="chizaRam1@",
    database="crime_db"
)

cursor = connection.cursor()
create_table_query = """
CREATE TABLE IF NOT EXISTS crimes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category VARCHAR(100),
    location_type VARCHAR(100),
    month VARCHAR(20),
    latitude FLOAT,
    longitude FLOAT,
    outcome VARCHAR(255)
)
"""

cursor.execute(create_table_query)

insert_query = """
INSERT INTO crimes (category, location_type, month, latitude, longitude, outcome)
VALUES (%s, %s, %s, %s, %s, %s)
"""
df = df.replace({pd.NA: None, float('nan'): None})

import numpy as np

df = df.replace({np.nan: None})
import numpy as np

df = df.replace({np.nan: None})

for index, row in df.iterrows():
    cleaned_values = (
        None if pd.isna(row['category']) else row['category'],
        None if pd.isna(row['location_type']) else row['location_type'],
        None if pd.isna(row['month']) else row['month'],
        None if pd.isna(row['latitude']) else row['latitude'],
        None if pd.isna(row['longitude']) else row['longitude'],
        None if pd.isna(row['outcome']) else row['outcome']
    )

    cursor.execute(insert_query, cleaned_values)

connection.commit()
cursor.close()
connection.close()