import glob as glob
from bs4 import BeautifulSoup
import pandas as pd
import requests
import re
import time
import seaborn as sns
from datetime import datetime
import matplotlib as plt
from bs4 import BeautifulSoup
import asyncio
from playwright.async_api import async_playwright, Playwright
import time

link = 'https://noahkahan.com/pages/tour.html'

request = requests.get(link)

async def get_info(url):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(link)
        page_html = await page.locator("body").inner_html()
        concert_soup = BeautifulSoup(page_html, 'html.parser')
        venue = await page.locator('div.seated-event-date-cell').all_inner_texts()
        dates = await page.locator('div.seated-event-venue-cell').all_inner_texts()
        guest_singer = await page.locator('div.seated-event-details-cell').all_inner_texts()
        location = await page.locator('div.seated-event-venue-location').all_inner_texts()
        await p.stop()
        await page.close()
        await browser.close()
        return venue, dates, guest_singer

concert_dates = asyncio.run(get_info(link))
concert_list = pd.DataFrame()
dates = [concert_dates[0][i] for i in range(len(concert_dates[0]))]
locations = [concert_dates[1][i] for i in range(len(concert_dates[0]))]
guest_singer = [concert_dates[2][i] if "with" in concert_dates[2][i] else "Festival lineup" for i in range(len(concert_dates[0]))]

locations = [locations[i].replace("\n", ", ") for i in range(len(locations))]


concert_list['Dates'] = dates
concert_list['Locations'] = locations
concert_list['Co-Headliner'] = guest_singer
concert_list['Co-Headliner'] = [guest_singer[i].split('with ')[1] if "Festival" not in concert_list['Locations'][i] else "Festival Lineup" for i in range(len(concert_list['Co-Headliner']))]

#geocoding using concert venue
lat=[]
long=[]

for i in range(len(concert_list)):
    addy = concert_list['Locations'][i].replace(', ', ' ')
    link = f"https://api.geoapify.com/v1/geocode/search?text={addy}&format=json&apiKey=49bb8f3cd39c46108ab895910b16219b"
    request = requests.get(link)
    addy_json = request.json()
    results = addy_json.get('results', {})
    if len(results) == 0:
        lat.append(20.987404)
        long.append(-86.840263)
    elif 'BC' in concert_list['Locations'][i]:
        lat.append(results[3]['lat'])
        long.append(results[3]['lon'])
    else:
        lat.append(results[0]['lat'])
        long.append(results[0]['lon'])
    print(i)

concert_list['Latitude'] = lat
concert_list['Longitude'] = long

#finding closest hotel nearby
link2 = f"https://api.geoapify.com/v2/places?categories=accommodation.hotel&filter=circle:{long},{lat},2500&bias=proximity:{long},{lat}&limit=20&apiKey=49bb8f3cd39c46108ab895910b16219b"
request2 = requests.get(link2)
nearby_spots = request2.json()

local_spots = nearby_spots.get('features', {})

hotel_address_line1 = []
hotel_address_line2 = []

#opening up columns for visibility
pd.set_option('display.max_columns', None)

for i in range(len(concert_list['Locations'])):
    lat_i = concert_list['Latitude'][i]
    long_i = concert_list['Longitude'][i]
    link2 = f"https://api.geoapify.com/v2/places?categories=accommodation.hotel&filter=circle:{long_i},{lat_i},2500&bias=proximity:{long_i},{lat_i}&limit=20&apiKey=49bb8f3cd39c46108ab895910b16219b"
    request2 = requests.get(link2)
    hotel_json = request2.json()
    hotel1 = hotel_json.get('features', {})[0]
    hotel_address_line1.append(hotel1.get('properties', {})['address_line1'])
    hotel_address_line2.append(hotel1.get('properties', {})['address_line2'])
    print(i)


concert_list['Nearby Hotel'] = hotel_address_line1
#splitting hotel address to separate hotel name from address
concert_list['Hotel Address'] = [hotel_address_line2[x].split(', ', 1)[0] for x in range(len(hotel_address_line2))]

#finding bars nearby
bar_address_line1 = []
bar_address_line2 = []

for i in range(len(concert_list['Locations'])):
    lat_i = concert_list['Latitude'][i]
    long_i = concert_list['Longitude'][i]
    link2 = f"https://api.geoapify.com/v2/places?categories=catering.bar&filter=circle:{long_i},{lat_i},5000&bias=proximity:{long_i},{lat_i}&limit=20&apiKey=49bb8f3cd39c46108ab895910b16219b"
    request2 = requests.get(link2)
    bar_json = request2.json()
    if len(bar_json.get('features', [])) == 0:
        if "Bonnaroo " in concert_list['Locations'][i]:
            bar_address_line1.append("No bars located within 50000m")
            bar_address_line2.append("No bars located within 50000m")
        elif 'Out' in concert_list['Locations'][i]:
            lat_i = 20.978467600000002
            long_i = -86.83384783853575
            link2 = f"https://api.geoapify.com/v2/places?categories=catering.bar&filter=circle:{long_i},{lat_i},5000&bias=proximity:{long_i},{lat_i}&limit=20&apiKey=49bb8f3cd39c46108ab895910b16219b"
            request2 = requests.get(link2)
            bar_json = request2.json()
            bar1 = bar_json.get('features', {})[0]
            bar_address_line1.append(bar1.get('properties', {})['address_line1'])
            bar_address_line2.append(bar1.get('properties', {})['address_line2'])
    else:
        bar1 = bar_json.get('features', {})[0]
        bar_address_line1.append(bar1.get('properties', {})['address_line1'])
        bar_address_line2.append(bar1.get('properties', {})['address_line2'])
    print(i)

concert_list['Nearby Bar'] = bar_address_line1
concert_list['Bar Address'] = [bar_address_line2[x].split(', ', 1)[0] if "No " not in bar_address_line1 else bar_address_line1 for x in range(len(bar_address_line2))]

concert_list.to_csv('C:/Users/lehb1/Downloads/noah_kahan_tour_data.csv')