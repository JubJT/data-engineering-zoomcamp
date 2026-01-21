#!/usr/bin/env python
# coding: utf-8

# Imports
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm

def run():
    # Parameters
    year = '2021'
    month = '01'
    pg_user = 'root'
    pg_pass = 'root'
    pg_host = 'localhost'
    pg_port = '5432'
    pg_db = 'ny_taxi'
    target_name = 'yellow_taxi_data'

    engine = create_engine(f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')

    chunksize = 100000
    prefix = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/'

    dtype = {
        "VendorID": "Int64",
        "passenger_count": "Int64",
        "trip_distance": "float64",
        "RatecodeID": "Int64",
        "store_and_fwd_flag": "string",
        "PULocationID": "Int64",
        "DOLocationID": "Int64",
        "payment_type": "Int64",
        "fare_amount": "float64",
        "extra": "float64",
        "mta_tax": "float64",
        "tip_amount": "float64",
        "tolls_amount": "float64",
        "improvement_surcharge": "float64",
        "total_amount": "float64",
        "congestion_surcharge": "float64"
    }

    parse_dates = [
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime"
    ]

    # Read the data in chunks
    df_iter = pd.read_csv(
        prefix + f'yellow_tripdata_{year}-{month}.csv.gz',
        dtype=dtype,
        parse_dates=parse_dates,
        iterator= True,
        chunksize= chunksize
    )

    # Flag to indicate if that the table does not exist
    first = True
    for df_chunk in tqdm(df_iter):
        if first:
            # Will run if the table is not exists, it will create a new one with headers and schema
            df_chunk.head(n=0).to_sql(name=target_name, con=engine, if_exists='replace')
            first = False
            print('Table created!')
        
        # Will run if the table exist and will append a chuck of the data to the existing table 
        df_chunk.to_sql(name=target_name, con=engine, if_exists='append')
        print(f'Inserted: {len(df_chunk)}')

if __name__ == '__main__':
    run()