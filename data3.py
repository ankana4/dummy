

url="https://cms.revize.com/revize/apps/polkcounty/searchingbuildingpermit.php?permit_number=&rowsperpage=all"


import pandas as pd



# Read the data directly into a DataFrame
df = pd.read_csv(url)
print("HIIIIIIIIIIIIIIII")
# Display the first few rows of the DataFrame
print(df.head())
