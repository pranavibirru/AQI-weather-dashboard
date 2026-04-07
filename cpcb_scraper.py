import undetected_chromedriver as uc

from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time

def get_pollutants_from_cpcb(city="Hyderabad"):
    
    options = uc.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = uc.Chrome(options=options)


    

    try:
        url = "https://app.cpcbccr.com/ccr/#/caaqm-dashboard-all/caaqm-landing"
        driver.get(url)

        # Wait for rows to appear
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.TAG_NAME, "tr"))
        )

        # Let JavaScript fully render rows
        time.sleep(7)

        # Save the page source for inspection
        with open("cpcb_snapshot.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)

        soup = BeautifulSoup(driver.page_source, "html.parser")
        pollutant_data = {}

        # Save the page source for inspection FIRST
        # Save the page source for inspection FIRST
        with open("cpcb_snapshot.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)

        table = soup.find("table")
        if not table:
            raise Exception("Could not locate the CPCB data table.")

        rows = table.find_all("tr")
        for row in rows:
            cols = row.find_all("td")
            if not cols or len(cols) < 3:
                continue

            station = cols[0].get_text(strip=True)
            pm25 = cols[1].get_text(strip=True)
            pm10 = cols[2].get_text(strip=True)

            if city.lower() in station.lower():
                pollutant_data["station"] = station
                pollutant_data["pm25"] = pm25
                pollutant_data["pm10"] = pm10
                break

        if not pollutant_data:
            raise Exception(f"No station found for city: {city}")

        return pollutant_data

    finally:
        driver.quit()
