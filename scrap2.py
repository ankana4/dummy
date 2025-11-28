# from selenium import webdriver
# from selenium.webdriver.chrome.service import Service
# from webdriver_manager.chrome import ChromeDriverManager
# from selenium.webdriver.chrome.options import Options
# from bs4 import BeautifulSoup
# import csv
# import time

# def scrape_building_permits():

#     chrome_options = Options()
#     chrome_options.add_argument("--start-maximized")

#     driver = None

#     try:
#         service = Service(ChromeDriverManager().install())
#         driver = webdriver.Chrome(service=service, options=chrome_options)

#         # Correct working URL (NO iframe blocking)
#         driver.get("https://www.polknc.gov/building_permit_search")
#         time.sleep(3)

#         input("Perform your search in the browser, then press Enter here...")

#         # Extract page HTML
#         html = driver.page_source
#         soup = BeautifulSoup(html, "html.parser")

#         # Find result table
#         table = soup.find("table")
#         if not table:
#             print("No table found. Make sure results are visible.")
#             return

#         rows = table.find_all("tr")
#         if len(rows) <= 1:
#             print("Table is empty.")
#             return

#         # Extract data
#         data = []
#         for row in rows:
#             cells = [c.get_text(strip=True) for c in row.find_all(["td", "th"])]
#             if any(cells):
#                 data.append(cells)

#         headers = data[0]
#         records = data[1:]

#         # Save CSV
#         with open("building_permits.csv", "w", newline="", encoding="utf-8") as f:
#             writer = csv.writer(f)
#             writer.writerow(headers)
#             writer.writerows(records)

#         print(f"Saved {len(records)} records to building_permits.csv")

#     finally:
#         if driver:
#             driver.quit()


# if __name__ == "__main__":
#     scrape_building_permits()


from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import csv
import time

def scrape_permits_playwright():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        print("Opening permit search page...")
        page.goto("https://polknc.gov/building_permit_search")

        print("\n----------------------------------------")
        print(" MANUAL STEP REQUIRED")
        print("----------------------------------------")
        print("1. Wait for the form to load")
        print("2. Enter search filters or leave blank")
        print("3. Click SEARCH")
        print("4. Wait for the results table to appear")
        input("\nWhen the results are VISIBLE, press Enter here...")

        # Wait a bit to ensure JS finished rendering
        time.sleep(2)

        print("Extracting HTML...")
        html = page.content()
        soup = BeautifulSoup(html, "html.parser")

        # Find the results table
        table = soup.find("table")
        if not table:
            print("ERROR: No table found. The site may require scrolling.")
            browser.close()
            return

        rows = table.find_all("tr")
        if len(rows) <= 1:
            print("ERROR: Table found but contains no data.")
            browser.close()
            return

        # Extract rows
        data = []
        for row in rows:
            cols = row.find_all(["td", "th"])
            data.append([c.get_text(strip=True) for c in cols])

        # First row = header
        header = data[0]
        body = data[1:]

        print(f"Found {len(body)} records.")

        # Save CSV
        with open("permits.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(body)

        print("\nData saved to permits.csv")
        browser.close()

if __name__ == "__main__":
    scrape_permits_playwright()
