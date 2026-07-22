
import hjson
import psycopg2
import psycopg2.extras as extras
import random
import yaml

from db_utils import print_red, print_green
from common_tables import CLIENT_ID_TABLE

import sys; sys.path.append("../")
from shared_codes.utils.config_utils import get_db_params

"""
Loads EXEC_PARAMS.MAGHA_SOM from client_state/exec_params.yaml into the
`execution_params` table (client_id 1), after validating every order_name against
dump_files/magha_som_execution_params.hjson — pairs_init_exec_1 order_names against
["mleg"], sa_init_exec_1 (directional_momentum singles) against ["sleg"]. The
trading client resolves algo params by exact order_name -> key match, so the files
must stay in lockstep.

MAGHA scheme: SUFFIX-LESS order names — one id per PAIR (ids 1-19) plus one id per
BARE ASSET (ids 20-30) — see the MAGHA_SOM section comments in exec_params.yaml.
Rows must melt to exactly {order_name, order_type}: the magha engine splats them
into init_execution_vaisakha_som_params(trading_model, order_name, order_type).

RUN DIR: crypto-infra/db_scripts
python client_state/magha_som_db_state.py
"""

MAGHA_CLIENT_ID = 1

## Load + validate the YAML section
with open("client_state/exec_params.yaml", "r") as f:
    all_params = yaml.safe_load(f)
    all_params = all_params["EXEC_PARAMS"]["MAGHA_SOM"]

with open("../dump_files/magha_som_execution_params.hjson", "r") as f:
    execution_params_hjson = hjson.load(f)

for key, item in all_params.items():
    assert key == item["id"], f"YAML mapping key {key} != id {item['id']}"
    assert item["client_id"] == MAGHA_CLIENT_ID, f"id {key}: client_id is not {MAGHA_CLIENT_ID}"
    assert set(item.keys()) == {"client_id", "id", "order_name", "order_type"}, \
        f"id {key}: rows must melt to exactly {{order_name, order_type}} — got {sorted(item.keys())}"
    if item["order_type"] == "pairs_init_exec_1":
        assert item["order_name"] in execution_params_hjson["mleg"], \
            f"Order name {item['order_name']} not found in mleg execution params"
    elif item["order_type"] == "sa_init_exec_1":
        assert item["order_name"] in execution_params_hjson["sleg"], \
            f"Order name {item['order_name']} not found in sleg execution params"
    else:
        raise ValueError(f"id {key}: unknown order_type {item['order_type']}")

##
db_params = get_db_params()
conn = psycopg2.connect(user=db_params.user, password=db_params.password, host=db_params.host,
                        port=db_params.port, database=db_params.database)
cursor = conn.cursor(cursor_factory=extras.RealDictCursor)

## CLIENTS TABLE CHECK
cursor.execute("SELECT * FROM clients;")
fetched_clients = {d['client_id']: dict(d) for d in cursor.fetchall()}
for row in fetched_clients.values():
    ## empty JSONB {} and NULL are the same declaration in common_tables.py
    if not row.get('additionalinfo'):
        row['additionalinfo'] = None

expected_client = CLIENT_ID_TABLE[MAGHA_CLIENT_ID]
if MAGHA_CLIENT_ID not in fetched_clients:
    print_red(f"-- {expected_client}")
    raise Exception(f"Client with client_id {MAGHA_CLIENT_ID} is missing")

if expected_client != fetched_clients[MAGHA_CLIENT_ID]:
    print_red(f"-- {expected_client}")
    print_green(f"++ {fetched_clients[MAGHA_CLIENT_ID]}")
    raise Exception(f"Client with client_id {MAGHA_CLIENT_ID} does not match the expected data")

## DIFF vs current DB rows
cursor.execute(f"SELECT * FROM execution_params WHERE client_id = {MAGHA_CLIENT_ID};")
db_rows = {}
for row in cursor.fetchall():
    db_rows.setdefault(row["id"], {})[row["parameter_name"]] = row["parameter_value"]

expected_rows = {}
for _, data in all_params.items():
    expected_rows[data["id"]] = {k: str(v) for k, v in data.items() if k not in ["client_id", "id"]}

for id_ in sorted(set(db_rows) | set(expected_rows)):
    if db_rows.get(id_) != expected_rows.get(id_):
        print_red(f"-- {id_}: {db_rows.get(id_)}")
        print_green(f"++ {id_}: {expected_rows.get(id_)}")

## CONFIRM + LOAD
random_number = random.randint(1000, 9999)
inp_ = input(f"Replacing ALL client_id={MAGHA_CLIENT_ID} rows in execution_params with the "
             f"{len(all_params)} YAML entries above. Enter {random_number} to continue: ")
if inp_ != str(random_number):
    print("Exiting...")
    sys.exit(0)

## Scoped delete — NOT a global TRUNCATE (other clients' rows must survive)
cursor.execute(f"DELETE FROM execution_params WHERE client_id = {MAGHA_CLIENT_ID};")

for _, data in all_params.items():
    for key, value in data.items():
        if key in ["client_id", "id"]:
            continue
        cursor.execute(
            "INSERT INTO execution_params (client_id, id, parameter_name, parameter_value) VALUES (%s, %s, %s, %s)",
            (data["client_id"], data["id"], key, value))

conn.commit()
print_green(f"Loaded {len(all_params)} MAGHA_SOM execution param entries (client_id {MAGHA_CLIENT_ID})")

cursor.close()
conn.close()
