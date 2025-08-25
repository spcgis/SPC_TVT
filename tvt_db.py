# This script merges various economic and transportation datasets into a single DataFrame.

import pandas as pd

# File paths
file_paths = {
    'tvt_data': r"replace with local path that we saved merged_tvt_data.csv",
    'gdp': r"replace with local path that we saved Gross Domestic Product\gdp_current_bil.csv",
    'lfs': r"replace with local path that we saved lfs_participation_1948_2025.csv",
    'cpiu': r"replace with local path that we saved cpiu_1913_2025.csv",
    'unemp': r"replace with local path that we saved unemployment_rate.csv",
}

# Helper for GDP date parsing
def parse_gdp_date(s):
    dt = pd.to_datetime(s, format='%b %y', errors='coerce')
    if pd.notnull(dt) and dt.year > pd.Timestamp.now().year:
        dt = dt.replace(year=dt.year - 100)
    return dt

# Load DataFrames
dfs = {}

# TVT national data
df_tvt = pd.read_csv(file_paths['tvt_data'], parse_dates=['Date'])
df_tvt = df_tvt.drop(columns=['Month', 'Year'], errors='ignore')
dfs['tvt_data'] = df_tvt

# GDP
df_gdp = pd.read_csv(file_paths['gdp'])
df_gdp['Date'] = df_gdp['Date'].apply(parse_gdp_date)
df_gdp = df_gdp.drop(columns=['Quarter'], errors='ignore')
dfs['gdp'] = df_gdp

# Labor force participation
df_lfs = pd.read_csv(file_paths['lfs'], parse_dates=['Date'], dayfirst=False)
df_lfs = df_lfs.drop(columns=['Month', 'Year'], errors='ignore')
dfs['lfs'] = df_lfs

# CPI-U
df_cpiu = pd.read_csv(file_paths['cpiu'], parse_dates=['Date'], dayfirst=False)
df_cpiu = df_cpiu.drop(columns=['Month', 'Year'], errors='ignore')
dfs['cpiu'] = df_cpiu

# Unemployment rate
df_unemp = pd.read_csv(file_paths['unemp'], parse_dates=['Date'], dayfirst=False)
df_unemp = df_unemp.drop(columns=['Month', 'Year'], errors='ignore')
dfs['unemp'] = df_unemp

# Perform full outer merge
merged = None
for name, df in dfs.items():
    if merged is None:
        merged = df
    else:
        # Determine merge keys
        keys = ['Date']
        # If both have 'State', merge on State too
        if 'State' in merged.columns and 'State' in df.columns:
            keys.append('State')
        merged = merged.merge(df, on=keys, how='outer')

# Derive Month and Year from Date
merged['Month'] = merged['Date'].dt.strftime('%b')
merged['Year'] = merged['Date'].dt.year

# Reorder columns: Date, Month, Year, then others
cols = ['Date', 'Month', 'Year'] + [c for c in merged.columns if c not in ['Date', 'Month', 'Year']]
merged = merged[cols]

# Sort by Date
merged.sort_values(['Date'], inplace=True)

# Save to CSV
output_path = r"replace with local path that we want to save as merged_db_national.csv"
merged.to_csv(output_path, index=False)

# Preview
merged.head(10)
