from cpcb_scraper import get_pollutants_from_cpcb

try:
    data = get_pollutants_from_cpcb("Hyderabad")
    print("✅ Scraped data:", data)
except Exception as e:
    print("❌ Error:", e)

