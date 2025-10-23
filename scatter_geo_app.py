import streamlit as st
import plotly.express as px
import pandas as pd
import os
#  center=dict(lat=my_series.state_lat, lon=my_series.state_lon),
#        projection_scale=zoom_adj,

def format_money(x):
    if x >= 1e9:
        return f"${x/1e9:.1f}B"
    elif x >= 1e6:
        return f"${x/1e6:.1f}M"
    elif x >= 1e3:
        return f"${x/1e3:.0f}K"
    else:
        return f"${x:,.0f}"


@st.cache_data
def get_data(csv_file):
    
    df=pd.read_csv(csv_file,   encoding="cp1252", sep=',' ,converters={'Postal Code': lambda x: f"{x:05}"} )

    
    
    df=df.dropna(subset=['Total spend'])
    df["Spend"] = df["Total spend"].apply(format_money)
    return df
url='https://github.com/StevenOshry/events/blob/main/event_df_w_state.csv?raw=true'

  
# Load the dataset
event_df = get_data(url)


event_df['date']=pd.to_datetime(event_df['date'])

st.set_page_config(page_title="Event Map by State", layout="wide")

st.title("📍 Event Spend by State")

# --- Sidebar controls ---
st.sidebar.header("Select a State")
state_list = sorted(event_df["State_Name"].unique())
selected_state = st.sidebar.selectbox("Choose a state:", state_list)

# --- Filter dataframe based on selected state ---
state_df = event_df[event_df["State_Name"] == selected_state]

if state_df.empty:
    st.warning("No data available for this state.")
else:
    # --- Extract center info from the first row ---
    my_series = state_df.iloc[0][['state_lat', 'state_lon', 'State_Name', 'State', 'zoom']]

    # --- Create Plotly scatter_geo chart ---
    fig = px.scatter_geo(
        state_df,
        lat='Latitude',
        lon='Longitude',
        size='Total spend',
        hover_data={'Latitude': False, 'Longitude': False, 'Total spend': False, 'Spend': True},
        
   
         
        hover_name='event',
        scope='usa',
        title=f"Events in {my_series.State_Name}"
    )
    zoom_adj = my_series.zoom * (0.7 if my_series.State in ['AK', 'HI'] else 1.0)
    # --- Update map layout ---
    fig.update_geos(
        projection_type="albers usa",
        center=dict(lat=my_series.state_lat, lon=my_series.state_lon),
        projection_scale=zoom_adj,
      
        showland=True,
        landcolor="lightgray",
        showsubunits=True,
        subunitcolor="black"
    )

    fig.update_layout(
        width=1000,
        height=800,
        margin=dict(l=0, r=0, t=50, b=0),
        title_x=0.5
    )

    # --- Display Plotly figure in Streamlit ---
    st.plotly_chart(fig, use_container_width=True)