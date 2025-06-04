import requests
import pandas as pd

API_KEY = "18c0560f326a4c58a51010439feb41fb"
headers = {'Content-type': 'application/json'}
year_chunks = [("2000", "2019"), ("2020", "2025")]

def fetch_cpi_data(series_id):
    all_records = []
    for start, end in year_chunks:
        data = {
            "seriesid": [series_id],
            "startyear": start,
            "endyear": end,
            "registrationkey": API_KEY
        }
        response = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', json=data, headers=headers)
        json_data = response.json()
        
        series_data = json_data['Results']['series'][0]['data']
        chunk_records = [
            {'Year': int(item['year']), 
             'CPI': float(item['value'])
            }
            for item in series_data if 'M13' not in item['period']
        ]
        all_records.extend(chunk_records)
    
    df = pd.DataFrame(all_records)
    return df

def get_yearly_avg_cpi(df):
    return df.groupby('Year', as_index=False)['CPI'].mean()

def normalize_yearly_cpi(df):
    df = df.copy()
    df['CPI_normalized'] = df['CPI'] / df['CPI'].iloc[0] * 100
    return df

categories = {
    'Eggs': "CUSR0000SEFH",
    'Beef and Veal': "CUSR0000SEFC",
    'Dairy': "CUSR0000SEFJ",
    'Snacks': "CUSR0000SEFT03",
    'Fruits and Vegetables': "CUSR0000SAF113",
    'Bread': "CUSR0000SEFB"
}

all_yearly_data = []

for name, series_id in categories.items():
    raw_df = fetch_cpi_data(series_id)
    yearly_df = get_yearly_avg_cpi(raw_df)
    normalized_df = normalize_yearly_cpi(yearly_df)
    normalized_df['Category'] = name
    all_yearly_data.append(normalized_df)

combined_df = pd.concat(all_yearly_data)
combined_df.to_csv("cpi_yearly_data_by_category.csv", index=False)
print("Yearly CPI data saved to cpi_yearly_data_by_category.csv")
