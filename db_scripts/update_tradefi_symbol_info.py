
import pandas as pd
import requests   
import json
import os
import time
import hjson
import datetime as dt

import sys; sys.path.append("../")
from shared_codes.utils.config_utils import connect_postgre

##
with open(os.path.abspath("tt_rest_files/field_convertion.json"), 'r') as json_file:
    field_convertion = json.load(json_file)

with open(os.path.abspath("tt_rest_files/country_exch_mapping.json"), 'r') as json_file:
    country_exch_mapping = json.load(json_file)
    
with open(os.path.abspath("tt_rest_files/tt_mapping.json"), 'r') as json_file:
    tt_mapper = json.load(json_file)
    
def get_countryregion(exch):
    #CATCH IF KEY NOT FOUND
    country     =   country_exch_mapping['exch']['country_name']
    region      =   country_exch_mapping['exch']['region']
    return country,region
    

def fetch(url, headers={}):
    response = requests.get(url, headers=headers)
    output = response.text
    return json.loads(output)

def get_instrumentIds(product_id):
    url = "https://pds-ext-prod-live.trade.tt/api/1/instruments"
    params = {
            "slim": "true",
            "productIds": product_id,
            "includeInactive": "false",
            "count": "1000",
            "request_id": str(int(time.time()))
        }
    
    ##
    response = requests.get(url, params=params)
    data = response.json()
    ids = []
    for inst_info in data['instruments']:
        if dt.datetime.strptime(str(inst_info["e"]), '%Y%m%d') > (dt.datetime.now() + dt.timedelta(days=300)):
            continue
    
        ##
        ids.append((inst_info["i"], inst_info["n"]))
    
    ##
    return ids


##
str_cols = ["product_id", "family_id", "instrument_id", "product_version", "instrument_version"]
def get_data(symbol, product_id):
    df = pd.DataFrame()
    data={}

    """Get Product Related info first"""

    url = f"https://pds-ext-prod-live.trade.tt/api/1/products/{product_id}?"
    # product_info = requests.request("GET", url, headers={}, data={}).text
    try:    
        product_info = fetch(url)
    
    except Exception as e:
        print(f"{e} PRODUCT INFO FETCH FAILED {symbol}- , {product_id}", file=open("tt_rest.txt", "a"))
        return None
    
    status = product_info.get('result', {}).get('status', {}).get('stat')
    if status == 'StatusOk':
        product = product_info.get('product', {})
        # Check for validity
        if product['s'] != symbol:
            # Our symbol and TT symbol didn't match
            print(f"PRODUCT INFO NOT FOUND {symbol}- , {product_id}", file=open("tt_rest.txt", "a"))
            return None
        
        
        for key, value in product.items():
            #Check if key is required
            if key in field_convertion['products'].keys():
                #print(key)
                
                #Check if convertion needed-
                if key in tt_mapper['product_fields_mapping'].keys():
                    #get the mapped value
                    value = tt_mapper[tt_mapper['product_fields_mapping'][key]][str(value)]

                data[field_convertion['products'][key]] = value
            else:
                pass
                #print("NO - ",key)
    
    else:
        raise Exception(f"PRODUCT INFO FETCH FAILED {symbol}- , {product_id}")

    ##
    instrument_ids = get_instrumentIds(product_id)
    for fix_instrument_id, symbol in instrument_ids:
        """Get Instrument info"""
        url = f"https://pds-ext-prod-live.trade.tt/api/1/instruments/{fix_instrument_id}?"
        # instrument_info = requests.request("GET", url, headers={}, data={}).text
        try:    
            instrument_info = fetch(url)
            
        except Exception as e:
            print(f"{e} instrument INFO FETCH FAILED {symbol}- , {fix_instrument_id}", file=open("tt_rest.txt", "a"))
            return None
        
        if instrument_info.get('result', {}).get('status', {}).get('stat') == 'StatusOk':
            instrument = instrument_info.get('instrument', {})
            if instrument['s'] != symbol:
                pass

            for key, value in instrument.items():
                #Check if key is required
                if key in field_convertion['instruments'].keys():
                    #print(key)
                    
                    #Check if convertion needed-
                    try:
                        if key in tt_mapper['inst_fields_mapping'].keys():
                            #get the mapped value
                            value = tt_mapper[tt_mapper['inst_fields_mapping'][key]][str(value)]
                            
                    except:
                        raise Exception(f"ERROR IN MAPPING {key} - {value}")
                        print("error")
                        print(instrument)
                        print(key)
                        #exit()
                        #import ipdb; ipdb.set_trace()

                    data[field_convertion['instruments'][key]] = value
                else:
                    pass
                    #print("NO - ",key)
            
            ##            
            for key in str_cols:
                data[key] = str(data[key])
            
                    
            if "display_factor" not in data.keys():
                data['display_factor'] = "1"
            
            else:
                data['display_factor'] = str(data['display_factor'])
            
            new_data = pd.DataFrame([data])  # The [data] makes it a row in the dataframe
            new_data['base_symbol'] = symbol
            print(new_data)
            
            # Append the new data to df
            df = pd.concat([df,new_data], axis=0)

            #print(df)
        else:
            print("instrument INFO FETCH FAILED {symbol}- , {fix_instrument_id}", file=open("tt_rest.txt", "a"))
            pass

    ##
    return df



###
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--file_path", help="file_path", required=True, type=str)

    ##
    args = parser.parse_args()
    with open(args.file_path, 'r') as json_file:
        data = hjson.load(json_file)
    
    ##
    final_df = pd.DataFrame()
    for symbol, product_id in data['tt_familyId_map'].items():
        symbol_df = get_data(symbol, product_id)
        final_df = pd.concat([final_df, symbol_df], axis=0)

    ##
    insert_query = """
        INSERT INTO symbol_info (
            symbol, lot_size, tick_size, min_order_size, min_qty_inc, underlying, 
            expiry_date, symbol_type, tt_instrument_id
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (symbol, expiry_date) DO UPDATE
        SET tt_instrument_id = EXCLUDED.tt_instrument_id
        """
    
    ##
    conn, cursor = connect_postgre("tsdbadmin")
    for _, row in final_df.iterrows():
        ##
        tick_size = float(row['tick_size'])*float(row['display_factor'])
        lot_size = int((float(row['tick_value'])/float(row['tick_size']))/float(row["display_factor"]))
        expiry_date = dt.datetime.strptime(str(row['maturity_date']), '%Y%m%d')
        data = (row["base_symbol"], lot_size, tick_size, 1, 1, row["symbol"], expiry_date, "futures", row["instrument_id"])

        ##
        cursor.execute(insert_query, data)
        
    ##    
    conn.commit()
    

