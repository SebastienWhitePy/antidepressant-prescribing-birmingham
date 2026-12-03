# get_epd_data.py
# Downloads antidepressant prescribing (BNF section 4.3) for NHS Birmingham and Solihull ICB
# from the NHSBSA open data portal, one month at a time, and saves it as one CSV.
# Run it from the Project folder:  python get_epd_data.py

import json
import os
import urllib.parse
import urllib.request

import pandas as pd

API = "https://opendata.nhsbsa.net/api/3/action/datastore_search_sql"

COLUMNS = ["YEAR_MONTH", "PRACTICE_NAME", "PRACTICE_CODE", "POSTCODE",
           "BNF_CHEMICAL_SUBSTANCE_CODE", "BNF_CHEMICAL_SUBSTANCE",
           "BNF_PRESENTATION_CODE", "BNF_PRESENTATION_NAME",
           "QUANTITY", "ITEMS", "TOTAL_QUANTITY", "ADQ_USAGE", "NIC", "ACTUAL_COST"]

MONTHS = ["202509", "202510", "202511", "202512", "202601", "202602",
          "202603", "202604", "202605", "202606", "202607", "202608"]

all_months = []
for month in MONTHS:
    table = "EPD_SNOMED_" + month
    sql = ("SELECT " + ", ".join(COLUMNS) + " FROM `" + table + "` "
           "WHERE ICB_CODE = 'QHL' AND SUBSTR(BNF_PRESENTATION_CODE, 1, 4) = '0403'")

    # the query has to be URL-encoded before it goes on the end of the address
    url = API + "?resource_id=" + table + "&sql=" + urllib.parse.quote(sql)
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read())

    rows = pd.DataFrame(data["result"]["records"])
    print(month, len(rows), "rows")
    all_months.append(rows)

epd = pd.concat(all_months)[COLUMNS]

# the portal gives months as 202509, so change them to "2025-09"
epd["YEAR_MONTH"] = epd["YEAR_MONTH"].astype(str).str[:4] + "-" + epd["YEAR_MONTH"].astype(str).str[4:]

print("Total rows:", len(epd))           # the file in data/ has 244,729
print("Total items:", epd["ITEMS"].sum())  # the file in data/ has 1,845,605

# save to data/ (making the folder if it isn't there yet)
os.makedirs("data", exist_ok=True)
output = "data/epd_bsol_antidepressants_2025-09_to_2026-08.csv"

# if the data file already exists, save a check copy instead so it can't be overwritten
if os.path.exists(output):
    output = "data/epd_bsol_antidepressants_check.csv"

epd.to_csv(output, index=False)
print("Saved to", output)
