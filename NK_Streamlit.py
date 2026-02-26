import streamlit as st
import pandas as pd
import pydeck as pdk
from geopy.geocoders import Nominatim

st.set_page_config(page_title="Noah Kahan Tour Planner", layout="wide")
st.markdown("""
    <style>
        /* 1. Backgrounds */
        [data-testid="stAppViewContainer"] {
            background-color: #dcd3be;
        }
        [data-testid="stSidebar"] {
            background-color: #000000;
        }
        [data-testid="stHeader"] {
            background-color: rgba(0,0,0,0);
        }

        /* 2. Main Page Text Color & Font */
        [data-testid="stAppViewContainer"] {
            color: #000000;
            font-family: ui-sans-serif, system-ui, sans-serif;
        }

        /* 3. Title Specific Font */
        [data-testid="stAppViewContainer"] h1 {
            font-family: 'headline-gothic-atf', 'Impact', sans-serif;
            color: #000000;
            text-transform: uppercase;
        }

        /* 4. Sidebar Text & Menu Color (White) */
        [data-testid="stSidebar"] [data-testid="stWidgetLabel"], 
        [data-testid="stSidebar"] p, 
        [data-testid="stSidebar"] h1, 
        [data-testid="stSidebar"] h2, 
        [data-testid="stSidebar"] h3 {
            color: #FFFFFF !important;
        }

        /* 5. Dropdown Menu Text */
        div[data-baseweb="select"] * {
            color: #FFFFFF !important;
        }
        ul[role="listbox"] li {
            color: #000000 !important;
        }

        /* 6. EXPANDER FIX: Taupe Background, White Titles, Black Content */
        [data-testid="stExpander"], 
        .streamlit-expanderHeader, 
        .streamlit-expanderContent,
        [data-testid="stExpanderDetails"] {
            background-color: #dcd3be !important;
            border: 1px solid #000000 !important;
        }

        /* Specifically make "Recommended Hotel" and "Nearby Bar" text WHITE */
        [data-testid="stExpander"] summary p {
            color: #FFFFFF !important;
            font-weight: bold;
        }

        /* Make the expander arrow WHITE to match the text */
        [data-testid="stExpander"] svg {
            fill: #FFFFFF !important;
        }

        /* Ensure the text INSIDE the expander (the address/info) stays BLACK */
        [data-testid="stExpanderDetails"] {
            color: #000000 !important;
        }

        /* 7. Fix for "Open Venue in Google Maps" Button */
        div.stLinkButton a {
            background-color: #dcd3be !important;
            color: #000000 !important;
            border: 1px solid #000000 !important;
        }
    </style>
    """, unsafe_allow_html=True)

@st.cache_data
def load_data():
    return pd.read_csv('C:/Users/lehb1/Downloads/noah_kahan_tour_data.csv') 

df = load_data()


st.sidebar.title("Tour Navigator")
st.sidebar.markdown("Select a show to see nearby accommodations and spots.")

location_choice = st.sidebar.selectbox("Select Location", df['Locations'].unique())
date_options = df[df['Locations'] == location_choice]['Dates'].tolist()
date_choice = st.sidebar.selectbox("Select Date", date_options)

event = df[(df['Locations'] == location_choice) & (df['Dates'] == date_choice)].iloc[0]

st.title(f"Noah Kahan @ {event['Locations']}")
st.caption(f"Tour Date: {event['Dates']} | Special Guest: {event['Co-Headliner']}")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Venue & Hangouts")
    
    with st.expander("Recommended Hotel", expanded=True):
        st.write(f"**{event['Nearby Hotel']}**")
        st.write(f"_{event['Hotel Address']}_")
        
    with st.expander("Nearby Bar", expanded=True):
        st.write(f"**{event['Nearby Bar']}**")
        st.write(f"_{event['Bar Address']}_")

    maps_url = f"https://www.google.com/maps/search/?api=1&query={event['Locations'].replace(', ', ' ').replace(' ', '+')}"
    st.link_button("Open Venue in Google Maps", maps_url)

with col2:
    st.subheader("Points of Interest")

    # 1. Prepare individual data points for the map
    venue_data = pd.DataFrame([{
        "lat": event['Latitude'], 
        "lon": event['Longitude'], 
        "name": f"Venue: {event['Locations']}"
    }])

    # Assuming you have 'Hotel Latitude' / 'Hotel Longitude' in your CSV
    # If not, the map will only show the Venue for now.
    hotel_data = pd.DataFrame([{
        "lat": event.get('Hotel Latitude', event['Latitude'] + 0.002), # Mock offset if missing
        "lon": event.get('Hotel Longitude', event['Longitude'] + 0.002), 
        "name": f"Hotel: {event['Nearby Hotel']}"
    }])

    bar_data = pd.DataFrame([{
        "lat": event.get('Bar Latitude', event['Latitude'] - 0.002), # Mock offset if missing
        "lon": event.get('Bar Longitude', event['Longitude'] - 0.002), 
        "name": f"Bar: {event['Nearby Bar']}"
    }])

    # 2. Define the Layers
    layers = [
        # Venue: Bright Red
        pdk.Layer(
            "ScatterplotLayer", data=venue_data, get_position="[lon, lat]",
            get_color="[235, 87, 87, 200]", get_radius=150, pickable=True
        ),
        # Hotel: Ocean Blue
        pdk.Layer(
            "ScatterplotLayer", data=hotel_data, get_position="[lon, lat]",
            get_color="[45, 156, 219, 200]", get_radius=150, pickable=True
        ),
        # Bar: Amber/Gold
        pdk.Layer(
            "ScatterplotLayer", data=bar_data, get_position="[lon, lat]",
            get_color="[242, 153, 74, 200]", get_radius=150, pickable=True
        )
    ]

    # 3. Render the Deck
    view_state = pdk.ViewState(
        latitude=event['Latitude'], longitude=event['Longitude'],
        zoom=14, pitch=45
    )

    st.pydeck_chart(pdk.Deck(
        map_style='road',
        initial_view_state=view_state,
        layers=layers,
        tooltip={"text": "{name}"}
    ))

st.divider()
st.markdown("""
    <div style="background-color: #dcd3be; border: 1px solid #000000; border-radius: 4px; padding: 15px; margin-top: 20px;">
        <p style="color: #000000; font-family: ui-sans-serif, system-ui, sans-serif; font-size: 0.85rem; line-height: 1.5; margin: 0;">
            <strong>Disclaimer:</strong> This tool is provided for informational purposes only. 
            I encourage all users to conduct their own independent research to ensure that the 
            suggested hotels and bars meet their specific safety, budget, and accessibility requirements. 
            The creator of this application assumes no liability for bookings, individual experiences, 
            or incidents occurring at the recommended venues.
        </p>
    </div>
    <br>
    <p style="text-align: center; color: #000000; font-family: ui-sans-serif, sans-serif; font-size: 0.8rem; opacity: 0.7;">
        Automated Tour Guide | The Great Divide Tour 2026
    </p>
""", unsafe_allow_html=True)
st.markdown("Automated Tour Guide | *The Great Divide Tour 2026*")