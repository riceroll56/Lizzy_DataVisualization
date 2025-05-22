import requests
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.widgets import Slider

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
             'Month': item['periodName'], 
             'CPI': float(item['value'])
            }
            for item in series_data if 'M13' not in item['period']
        ]
        all_records.extend(chunk_records)
    
    df = pd.DataFrame(all_records)
    df['Date'] = pd.to_datetime(df['Month'] + ' ' + df['Year'].astype(str), format='%B %Y')
    df.sort_values('Date', inplace=True)
    return df

def normalize_cpi(df):
    df = df.copy()
    df['CPI_normalized'] = df['CPI'] / df['CPI'].iloc[0] * 100
    return df

eggs_df = normalize_cpi(fetch_cpi_data("CUSR0000SEFH"))
beef_df = normalize_cpi(fetch_cpi_data("CUSR0000SEFC"))
dairy_df = normalize_cpi(fetch_cpi_data("CUSR0000SEFJ"))
snacks_df = normalize_cpi(fetch_cpi_data("CUSR0000SEFT03"))
fruits_df = normalize_cpi(fetch_cpi_data("CUSR0000SAF113"))
bread_df = normalize_cpi(fetch_cpi_data("CUSR0000SEFB"))

all_data = [
    ('Eggs', eggs_df, 'red'),
    ('Beef and Veal', beef_df, 'orange'),
    ('Dairy', dairy_df, 'yellow'),
    ('Snacks', snacks_df, 'green'),
    ('Fruits and Vegetables', fruits_df, 'blue'),
    ('Bread', bread_df, 'purple')
]

# plot

fig, ax = plt.subplots(figsize=(11, 6))
plt.subplots_adjust(bottom=0.25)

def plot_year(year):
    ax.clear()
    for label, df, color in all_data:
        df_filtered = df[df['Date'].dt.year == year]
        ax.plot(
            df_filtered['Date'], 
            df_filtered['CPI_normalized'], 
            marker='o',
            label=label, 
            color=color
        )
    ax.set_title(f'Normalized Grocery CPI - {year}', fontsize=16)
    ax.set_xlabel('Date (Month-Year)')
    ax.set_ylabel('CPI (Base Year is 2000 Starting from 100)')
    ax.set_xlim(pd.to_datetime(f'{year}-01-01'), pd.to_datetime(f'{year}-12-31'))
    ax.set_ylim(100, 400)
    ax.tick_params(axis='both', labelsize=10)
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.legend()
    fig.canvas.draw_idle()

plot_year(2000)

ax_slider = plt.axes([0.15, 0.05, 0.7, 0.03], facecolor='lightgrey')
slider = Slider(ax_slider, "2000", 2000, 2025, valinit=2000, valstep=1)

def update(val):
    plot_year(int(slider.val))

slider.on_changed(update)

plt.show()