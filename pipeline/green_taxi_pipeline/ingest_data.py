import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm
import click

@click.command()
@click.option('--pg-user', default='root', help='PostgreSQL user')
@click.option('--pg-pass', default='root', help='PostgreSQL password')
@click.option('--pg-host', default='localhost', help='PostgreSQL host')
@click.option('--pg-port', default=5432, type=int, help='PostgreSQL port')
@click.option('--pg-db', default='ny_taxi', help='PostgreSQL database name')
def run(pg_user, pg_pass, pg_host, pg_port, pg_db):
    year = '2025'
    month = '11'
    green_table = f'green_taxi_{year}_{month}_data'
    zone_table = 'taxi_zone_data'
    green_prefix= f'https://d37ci6vzurychx.cloudfront.net/trip-data/'
    zone_url = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/misc/taxi_zone_lookup.csv'
    engine = create_engine(f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')
    chunksize = 100000
    
    # Read Taxi Zones
    taxi_zones = pd.read_csv(zone_url,dtype={'LocationID':'int32'})
    # Create Taxi Zones Table
    taxi_zones.to_sql(name = zone_table, con=engine, if_exists='replace',index= False)
    print(f'Taxi Zones ingestion completed!!')

    # Read the Green Taxi data in chunks
    green_taxi_trip = pd.read_parquet(green_prefix + f'green_tripdata_{year}-{month}.parquet')

    # Create Green Taxi Table
    green_taxi_trip.to_sql(name = green_table, con = engine, if_exists = 'replace', index = False)
    print(f'Green Tripdata {month}-{year} ingestion completed!!')

if __name__ == '__main__':
    run()