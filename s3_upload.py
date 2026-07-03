
import boto3
import hjson
import pickle
import os
import argparse
import gdown
import pandas as pd
import tempfile
import subprocess
import sys

from utils import get_current_branch, get_sha256sum
from check_utils import checks_phalguna_mangal_config, checks_magha_som_config, checks_magha_som_execution_params, checks_global_settings, checks_som_config, shm_tradefi_symbols_indx, checks_tradefi_symbols_info
from check_utils import checks_vaisakha_som_config, checks_vaisakha_som_execution_params, checks_chaitra_som_config, checks_chaitra_som_execution_params, check_binance_data_config, check_kaiko_data_config, check_coin_api_config


def download_file_from_s3(s3_client, bucket_name, object_key, local_path):
    """Download a file from S3 to local path"""
    try:
        s3_client.download_file(bucket_name, object_key, local_path)
        return True
    except Exception as e:
        print(f"Error downloading {object_key}: {e}")
        return False


def show_file_diff(local_file_path, s3_file_path, filename):
    """Show git diff between local file and S3 file"""
    try:
        # Use git diff to show the differences
        result = subprocess.run([
            'git', 'diff', '--no-index', '--color=always', 
            s3_file_path, local_file_path
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"\n✅ No differences found for {filename}")
        elif result.returncode == 1:
            print(f"\n📊 Differences found for {filename}:")
            print("=" * 60)
            print(result.stdout)
            print("=" * 60)
        else:
            print(f"\n❌ Error running git diff for {filename}: {result.stderr}")
            
    except Exception as e:
        print(f"Error showing diff for {filename}: {e}")


def get_s3_object_name(filename, branch):
    """Get the S3 object name based on filename and branch"""
    if branch == 'main':
        return f"{filename.split('.')[0]}.main.{filename.split('.')[1]}"
    elif branch == 'dev':
        return f"{filename.split('.')[0]}.dev.{filename.split('.')[1]}"
    elif branch == 'uat':
        return f"{filename.split('.')[0]}.uat.{filename.split('.')[1]}"
    else:
        raise ValueError(f"Unknown branch: {branch}")


parser = argparse.ArgumentParser()
parser.add_argument("--force_dump", type=int, default=0, choices=[0, 1], help="Force dump the files, even if the checksum is same")
parser.add_argument("--confirm_uploads", type=int, help="Take permission from the user", required=True, choices=[0, 1])
parser.add_argument("--show_diff", type=int, help="Show the difference between the old and new files", required=True, choices=[0, 1])

args = parser.parse_args()

## python s3_upload.py --force_dump 0 --confirm_uploads 1 --show_diff 1

# Create an S3 client
session = boto3.Session(
    aws_access_key_id=os.environ['AWS_ACCESS'],
    aws_secret_access_key=os.environ['AWS_SECRET'],
)

# s3 = boto3.client('s3', access_key_id=os.environ['AWS_ACCESS'], secret_access_key=os.environ['AWS_SECRET'])
s3 = session.client('s3')

# Specify the file to upload
BUCKET_NAME = 'suman-crypto-files'
CURR_BRANCH = get_current_branch()
FILE_DIR = 'dump_files/'

PKL_FILE_NAME = f'sha256sum_{str(CURR_BRANCH)}.pkl'

if os.path.exists(PKL_FILE_NAME):
    with open(PKL_FILE_NAME, "rb") as f:
        sha256sum_dict = pickle.load(f)

else:
    sha256sum_dict = {}

##
# "phalguna_mangal_config.hjson", "vaisakha_som_config.hjson", "chaitra_som_execution_params.hjson", "cr_symbol_mapping.hjson", "kaiko.hjson", "vaisakha_som_execution_params.hjson",
ALL_FILENAME_LS = ["binance.hjson", "global_settings.hjson", "tradefi_symbol_info.hjson", "magha_som_config.hjson", "cr_coin_info.json", "global_variables.hjson", 
                "shm_tradefi_symbols_indx.csv", "coin_api.hjson", "magha_som_execution_params.hjson"]

GDRIVE_FILE_IDs = [("1zRRG2dbRRbUNPQvJOUL_cil53ZaMcTZ6eOlLOgmZ09w", "rollover_info.csv")]


# Use this when dumping a new file
sha256sum_dict["magha_som_execution_params.hjson"] = 1

# Track files that were compared for diff
diff_checked_files = []

for filename in ALL_FILENAME_LS:
    checksum = get_sha256sum(os.path.join(FILE_DIR, filename))
    
    if filename not in sha256sum_dict:
        raise ValueError(f"File {filename} not found in the sha256sum_dict")
    
    checksum_old = sha256sum_dict[filename]

    if (checksum == checksum_old) and (not args.force_dump): 
        continue

    # Get S3 object name
    obj_name = get_s3_object_name(filename, CURR_BRANCH)
    filepath = os.path.join(FILE_DIR, filename)
    
    # Show diff if requested
    if args.show_diff:
        with tempfile.NamedTemporaryFile(mode='w+', suffix=f'_s3_{filename}', delete=False) as temp_file:
            temp_path = temp_file.name
            
        if download_file_from_s3(s3, BUCKET_NAME, obj_name, temp_path):
            show_file_diff(filepath, temp_path, filename)
            diff_checked_files.append(filename)
            os.unlink(temp_path)  # Clean up temp file
        else:
            print(f"⚠️  Could not download {obj_name} from S3 for comparison")
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    if filename == 'magha_som_config.hjson':
        checks_magha_som_config(filepath, CURR_BRANCH)
        sha256sum_dict[filename] = checksum

    elif filename == "phalguna_mangal_config.hjson":
        checks_phalguna_mangal_config(filepath, CURR_BRANCH)
        sha256sum_dict[filename] = checksum

    elif filename == "global_settings.hjson":
        checks_global_settings(filepath, CURR_BRANCH)
        sha256sum_dict[filename] = checksum

    elif filename == "som_config.hjson":
        checks_som_config(filepath, CURR_BRANCH)
        sha256sum_dict[filename] = checksum
    
    # elif filename == "mangal_config.hjson":
    #     # add checks here
    #     sha256sum_dict[filename] = checksum
    #     checks_mangal_config(filepath, CURR_BRANCH)

    elif filename == "shm_tradefi_symbols_indx.csv":
        sha256sum_dict[filename] = checksum
        shm_tradefi_symbols_indx(filepath, CURR_BRANCH)
    
    elif filename == "tradefi_symbol_info.hjson":
        sha256sum_dict[filename] = checksum
        checks_tradefi_symbols_info(filepath)

    elif filename == "vaisakha_som_config.hjson":
        checks_vaisakha_som_config(filepath, CURR_BRANCH)
        sha256sum_dict[filename] = checksum
    
    elif filename == "magha_som_execution_params.hjson":
        checks_magha_som_execution_params(filepath, CURR_BRANCH)
        sha256sum_dict[filename] = checksum
    
    elif filename == "vaisakha_som_execution_params.hjson":
        checks_vaisakha_som_execution_params(filepath, CURR_BRANCH)
        sha256sum_dict[filename] = checksum
    
    elif filename == "chaitra_som_config.hjson":
        checks_chaitra_som_config(filepath, CURR_BRANCH)
        sha256sum_dict[filename] = checksum
    
    elif filename == "chaitra_som_execution_params.hjson":
        checks_chaitra_som_execution_params(filepath, CURR_BRANCH)
        sha256sum_dict[filename] = checksum
    
    elif filename == "binance.hjson":
        check_binance_data_config(filepath)
        sha256sum_dict[filename] = checksum
    
    elif filename == "kaiko.hjson":
        check_kaiko_data_config(filepath)
        sha256sum_dict[filename] = checksum
    
    elif filename == "coin_api.hjson":
        check_coin_api_config(filepath)
        sha256sum_dict[filename] = checksum

    elif filename in ["phalguna_mangal_exec_tradefi_config.json", "global_variables.hjson", "monitoring_config.hjson", \
                      "phalguna_mangal_data_tradefi_config.json", "phalguna_pairs_mangal_exec_tradefi_config.json"]:
        sha256sum_dict[filename] = checksum

    else:
        raise ValueError(f"Unknown file: {filename}")

    if args.confirm_uploads:
        inp_ = input(f"Uploading {filename} to {BUCKET_NAME}/{obj_name}. Continue? (y/n): ")
        if inp_ != "y":
            continue

    print(f"Uploading {filename} to {BUCKET_NAME}/{obj_name}")
    s3.upload_file(filepath, BUCKET_NAME, obj_name)

    with open(PKL_FILE_NAME, "wb") as f:
        pickle.dump(sha256sum_dict, f)


## DUMPING GDRIVE FILES
DIR = '/tmp/'
for id_, name in GDRIVE_FILE_IDs:
    filepath = os.path.join(DIR, name)
    
    ## delte the file if it exists
    if os.path.exists(filepath):
        os.remove(filepath)

    ##
    csv_url = (
        "https://docs.google.com/spreadsheets/d/"
        f"{id_}"
        "/export?format=csv"  # must be publicly viewable
    )
    gdown.download(csv_url, filepath, quiet=False)

    checksum = get_sha256sum(filepath)
    checksum_old = sha256sum_dict.get(name, None)
    df_tmp = pd.read_csv(filepath)
    df_tmp["LAST_TRADE"] = pd.to_datetime(df_tmp["LAST_TRADE"], format="%m/%d/%y")
    df_tmp.to_csv(filepath, index=False)
    if (checksum == checksum_old) and (not args.force_dump): 
        continue

    # Show diff if requested for Google Drive files
    if args.show_diff:
        with tempfile.NamedTemporaryFile(mode='w+', suffix=f'_s3_{name}', delete=False) as temp_file:
            temp_path = temp_file.name
            
        if download_file_from_s3(s3, BUCKET_NAME, name, temp_path):
            show_file_diff(filepath, temp_path, name)
            os.unlink(temp_path)  # Clean up temp file
        else:
            print(f"⚠️  Could not download {name} from S3 for comparison")
            if os.path.exists(temp_path):
                os.unlink(temp_path)

    print(f"Uploading {name} to {BUCKET_NAME}/{name}")
    s3.upload_file(filepath, BUCKET_NAME, name)

    with open(PKL_FILE_NAME, "wb") as f:
        sha256sum_dict[name] = checksum
        pickle.dump(sha256sum_dict, f)



