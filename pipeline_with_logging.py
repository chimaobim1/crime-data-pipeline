"""
PROJECT 2 - AUTOMATED DATA PIPELINE (WITH LOGGING & ERROR HANDLING)

What this script does:
1. Extract data from API
2. Transform and clean data
3. Load into MySQL
4. Log every step (success/failure)

This is closer to real-world data engineering practice
"""

# -------------------------------
# IMPORT LIBRARIES
# -------------------------------

import requests  # for API calls
import pandas as pd  # for data processing
import mysql.connector  # for database connection
import logging  # for tracking pipeline activity


# -------------------------------
# SET UP LOGGING
# -------------------------------

"""
Logging helps us track:
- when pipeline starts
- if something fails
- what step succeeded

Logs are saved in a file
"""

logging.basicConfig(
    filename='pipeline.log',   # file where logs are stored
    level=logging.INFO,        # level of detail (INFO = normal tracking)
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logging.info("Pipeline started")


# -------------------------------
# STEP 1: EXTRACT DATA
# -------------------------------

try:
    url = "https://data.police.uk/api/crimes-street/all-crime?lat=54.9069&lng=-1.3838&date=2024-01"

    response = requests.get(url)

    # If API fails, this will raise an error
    response.raise_for_status()

    data = response.json()

    df = pd.DataFrame(data)

    logging.info(f"Data extracted successfully. Rows: {len(df)}")

except Exception as e:
    logging.error(f"Error during data extraction: {e}")
    raise  # stop pipeline if extraction fails


# -------------------------------
# STEP 2: TRANSFORM DATA
# -------------------------------

try:
    df = df[['category', 'location', 'month', 'outcome_status']]

    # Extract latitude
    df['latitude'] = df['location'].apply(
        lambda x: x.get('latitude') if isinstance(x, dict) else None
    )

    # Extract longitude
    df['longitude'] = df['location'].apply(
        lambda x: x.get('longitude') if isinstance(x, dict) else None
    )

    # Extract outcome
    df['outcome'] = df['outcome_status'].apply(
        lambda x: x.get('category') if isinstance(x, dict) else None
    )

    # Drop original nested columns
    df = df.drop(columns=['location', 'outcome_status'])

    logging.info("Data transformation successful")

except Exception as e:
    logging.error(f"Error during transformation: {e}")
    raise


# -------------------------------
# STEP 3: CLEAN DATA
# -------------------------------

try:
    # Replace NaN with None (important for MySQL)
    df = df.astype(object).where(pd.notnull(df), None)

    logging.info("Data cleaning successful")

except Exception as e:
    logging.error(f"Error during cleaning: {e}")
    raise


# -------------------------------
# STEP 4: LOAD INTO MYSQL
# -------------------------------

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="chizaRam1@",
        database="crime_db"
    )

    cursor = conn.cursor()

    logging.info("Database connection successful")

except Exception as e:
    logging.error(f"Database connection failed: {e}")
    raise


# -------------------------------
# STEP 5: CREATE TABLE
# -------------------------------

try:
    create_table_query = """
    CREATE TABLE IF NOT EXISTS crimes (
        id INT AUTO_INCREMENT PRIMARY KEY,
        category VARCHAR(255),
        month VARCHAR(20),
        latitude VARCHAR(50),
        longitude VARCHAR(50),
        outcome VARCHAR(255)
    )
    """

    cursor.execute(create_table_query)

    logging.info("Table checked/created successfully")

except Exception as e:
    logging.error(f"Error creating table: {e}")
    raise


# -------------------------------
# STEP 6: INSERT DATA
# -------------------------------

try:
    insert_query = """
    INSERT INTO crimes (category, month, latitude, longitude, outcome)
    VALUES (%s, %s, %s, %s, %s)
    """

    for index, row in df.iterrows():

    # Force every value to be safe for MySQL
     values = (
        None if pd.isna(row['category']) else str(row['category']),
        None if pd.isna(row['month']) else str(row['month']),
        None if pd.isna(row['latitude']) else str(row['latitude']),
        None if pd.isna(row['longitude']) else str(row['longitude']),
        None if pd.isna(row['outcome']) else str(row['outcome'])
    )

    cursor.execute(insert_query, values)

    conn.commit()

    logging.info("Data loaded successfully into database")

except Exception as e:
    logging.error(f"Error inserting data: {e}")
    raise


# -------------------------------
# STEP 7: CLOSE CONNECTION
# -------------------------------

cursor.close()
conn.close()

logging.info("Pipeline finished successfully")
print("Pipeline executed successfully!")