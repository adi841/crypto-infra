import pandas as pd
import requests   
import json
import os
import asyncio
import aiohttp
from tenacity import retry, wait_random, stop_after_attempt
import time

TT_SEC_ID = []
if os.path.exists(os.path.expanduser("~/tt_sec_rest_info.csv")):
    inp = input("File already exists. Press 1 to continue, 0 to exit: \t")
    if int(inp) == 0:
        exit()
        
    df_old = pd.read_csv("~/tt_sec_rest_info.csv")
    TT_SEC_ID = df_old['instrument_id'].tolist()
    

tt_instruments = pd.read_csv("~/fix_tt_symbols.csv")
print("FETCH DATA FROM TT API", file=open("tt_rest.txt", "w"))

with open(os.path.abspath("rest_codes/field_convertion.json"), 'r') as json_file:
    field_convertion = json.load(json_file)

with open(os.path.abspath("rest_codes/country_exch_mapping.json"), 'r') as json_file:
    country_exch_mapping = json.load(json_file)
    
with open(os.path.abspath("rest_codes/tt_mapping.json"), 'r') as json_file:
    tt_mapper = json.load(json_file)
    
def get_countryregion(exch):
    #CATCH IF KEY NOT FOUND
    country     =   country_exch_mapping['exch']['country_name']
    region      =   country_exch_mapping['exch']['region']
    return country,region
    


@retry(wait=wait_random(min=15, max=30), stop=stop_after_attempt(5))
async def fetch(url, headers={}):
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as response:
            output = await response.text()
            return json.loads(output)

##
str_cols = ["product_id", "family_id", "instrument_id", "product_version", "instrument_version"]

async def get_data(instrument):
    print(instrument)
    
    df = pd.DataFrame()
    
    data={}
    
    fix_symbol          =   instrument['symbol'] 
    fix_product_id      =   instrument['tt_product_id'] 
    fix_instrument_id   =   instrument['tt_unique_id'] 

    if fix_instrument_id in TT_SEC_ID:
        print(f"Already fetched {fix_symbol}- , {fix_instrument_id}", file=open("tt_rest.txt", "a"))
        return None
    
    """Get Product Related info first"""

    url = f"https://pds-ext-prod-live.trade.tt/api/1/products/{fix_product_id}?"

    # product_info = requests.request("GET", url, headers={}, data={}).text
    try:    
        product_info = await fetch(url)
    
    except Exception as e:
        print(f"{e} PRODUCT INFO FETCH FAILED {fix_symbol}- , {fix_product_id}", file=open("tt_rest.txt", "a"))
        return None
    
    status = product_info.get('result', {}).get('status', {}).get('stat')
    if status == 'StatusOk':
        product = product_info.get('product', {})
        # Check for validity
        if product['s'] != fix_symbol:
            # Our symbol and TT symbol didn't match
            print(f"PRODUCT INFO NOT FOUND {fix_symbol}- , {fix_product_id}", file=open("tt_rest.txt", "a"))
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
        print("PRODUCT INFO FETCH FAILEDNOT FOUND {fix_symbol}- , {fix_product_id}", file=open("tt_rest.txt", "a"))

        #return NOT OK for this product
    

    """Get Instrument info"""

    url = f"https://pds-ext-prod-live.trade.tt/api/1/instruments/{fix_instrument_id}?"

    # instrument_info = requests.request("GET", url, headers={}, data={}).text
    try:    
        instrument_info = await fetch(url)
        
    except Exception as e:
        print(f"{e} instrument INFO FETCH FAILED {fix_symbol}- , {fix_instrument_id}", file=open("tt_rest.txt", "a"))
        return None
    
    if instrument_info.get('result', {}).get('status', {}).get('stat') == 'StatusOk':
    
        instrument = instrument_info.get('instrument', {})
        if instrument['s'] != fix_symbol:
            pass
            # OUR SYMBOL AND TT SYMBOL DIDN'T MATCH
            # import ipdb; ipdb.set_trace()
            # print(f"instrument INFO NOT FOUND {fix_symbol}- , {fix_instrument_id}", file=open("tt_rest.txt", "a"))
            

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
        print(data)

        # Append the new data to df
        df = pd.concat([df,new_data], axis=0)

        #print(df)
    else:
        print("instrument INFO FETCH FAILED {fix_symbol}- , {fix_instrument_id}", file=open("tt_rest.txt", "a"))
        pass

    
    return df



def chunker(seq, size):
    """Split the sequence into chunks of the given size."""
    return (seq[pos:pos + size] for pos in range(0, len(seq), size))


async def fetch_chunk(chunk):
    tasks = []
    for _, instrument in chunk.iterrows():
        tasks.append(get_data(instrument))
    return await asyncio.gather(*tasks)

def chunker(seq, size):
    """Split the sequence into chunks of the given size."""
    return (seq[pos:pos + size] for pos in range(0, len(seq), size))

async def main():
    
    st_ = time.time()
    
    df_all = pd.DataFrame()
    for chunk in chunker(tt_instruments, 100):
        chunk_results = await fetch_chunk(chunk)
        df_temp = pd.concat(chunk_results, axis=0)
        df_all = pd.concat([df_all, df_temp], axis=0)
        print(f"ALL DF SHAPE:", df_all.shape)
        
        print("Time taken:", time.time()-st_)
        st_ = time.time()
        

    ##
    df_all.to_csv("~/tt_sec_rest_info.csv", index=False)


if __name__ == "__main__":
    asyncio.run(main())
    
    # df.to_csv('tt_sec_info.csv', index=False)