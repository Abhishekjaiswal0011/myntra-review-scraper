# Myntra Review Scraper

A Python web app that collects customer reviews from Myntra, stores them in MongoDB Atlas, and shows an analysis of them.

## Features
- Search for a product and choose how many products to scrape
- Collect ratings, prices, comments and review dates
- Save reviews to MongoDB Atlas
- View analysis of saved reviews

## Tech Stack
Python 3.10, Streamlit, Selenium, BeautifulSoup, Pandas, MongoDB Atlas

## Setup
1. Clone this repository and open its folder.
2. Create and activate an environment:
   ```powershell
   py -m pip install uv
   py -m uv venv env --python 3.10 --seed
   .\env\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Set your MongoDB connection string:
   ```powershell
   $env:MONGO_DB_URL = "your_connection_string"
   ```
5. Run the app:
   ```powershell
   streamlit run app.py
   ```

Google Chrome is required.

## Limitations
The scraper may stop working if Myntra changes its website or blocks automated browsers.

## Credits
Based on the PWskills Myntra review scraper project.

## My Changes
- Set up the project with Python 3.10 and MongoDB Atlas
- Added headless Chrome support
- Handled missing price, rating and review datacl