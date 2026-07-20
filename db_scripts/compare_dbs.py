import psycopg2
import pandas as pd
import os

import warnings
warnings.filterwarnings("ignore")

# Database connection details
password = os.environ.get('POSTGRES_PASSWORD')

uat_conn_details = {
    'dbname': 'uat_tsdb',
    'user': 'tsdbadmin',
    'password': password,
    'host': '15.235.180.67',
    'port': '6432'
}

prod_conn_details = {
    'dbname': 'tsdb',
    'user': 'tsdbadmin',
    'password': password,
    'host': '45.77.132.196',
    'port': '6432'
}

# Function to establish database connection
def connect_to_db(conn_details):
    conn = psycopg2.connect(
        dbname=conn_details['dbname'],
        user=conn_details['user'],
        password=conn_details['password'],
        host=conn_details['host'],
        port=conn_details['port']
    )
    return conn

# Function to fetch table data
def fetch_table_data(conn, table_name):
    query = f"SELECT * FROM {table_name};"
    return pd.read_sql(query, conn)

# Function to find mismatched rows between two dataframes
def find_mismatched_rows(df1, df2):
    mismatched_rows = pd.concat([df1, df2]).drop_duplicates(keep=False)
    return mismatched_rows

# Function to insert rows into UAT database
def insert_rows_into_db(conn, table_name, rows):
    if rows.empty:
        print(f"No mismatched rows found for table {table_name}.")
        return

    columns = ', '.join(rows.columns)
    values_placeholder = ', '.join(['%s'] * len(rows.columns))

    query = f"INSERT INTO {table_name} ({columns}) VALUES ({values_placeholder})"

    cursor = conn.cursor()
    for _, row in rows.iterrows():
        cursor.execute(query, tuple(row))
    conn.commit()
    cursor.close()



# Main function to compare and update tables
def compare_and_update_tables(table_names):
    uat_conn = connect_to_db(uat_conn_details)
    prod_conn = connect_to_db(prod_conn_details)

    for table in table_names:
        print(f"Comparing table: {table}")

        # Fetch data from both UAT and PROD
        uat_data = fetch_table_data(uat_conn, table)
        prod_data = fetch_table_data(prod_conn, table)

        # Find rows present in PROD but not in UAT
        mismatched_rows = find_mismatched_rows(prod_data, uat_data)

        # Insert missing rows into UAT
        print(mismatched_rows)
        import ipdb; ipdb.set_trace()
        insert_rows_into_db(prod_conn, table, mismatched_rows)

    uat_conn.close()
    prod_conn.close()

# List of tables to compare
tables_to_compare = ['symbol_info']  # Add your table names here

# Run the comparison and update process
compare_and_update_tables(tables_to_compare)
