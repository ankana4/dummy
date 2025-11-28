from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import csv
import time

def scrape_building_permits():
    """
    Scrapes building permit data using Selenium to handle dynamic content
    """
    

    chrome_options = Options()
    # chrome_options.add_argument('--headless')  
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    driver = None
    
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        print("Loading page...")

        driver.get('https://www.polknc.gov/building_permit_search')
        

        wait = WebDriverWait(driver, 15)
        iframe = wait.until(EC.presence_of_element_located((By.TAG_NAME, 'iframe')))
        
        print("Switching to iframe...")

        driver.switch_to.frame(iframe)
        

        time.sleep(3)

        try:
            table = wait.until(EC.presence_of_element_located((By.TAG_NAME, 'table')))
            print("Table found!")
        except TimeoutException:
            print("No table found. Checking page structure...")
            print("Page source preview:")
            print(driver.page_source[:1000])
            return
        

        rows = table.find_elements(By.TAG_NAME, 'tr')
        
        if not rows:
            print("No rows found in table")
            return
        

        columns = ['Permit No', 'Inspection Type', 'Inspection Date', 'Pass', 'Property Owner Name', 'Physical Address']
        
 
        data = []
        for i, row in enumerate(rows):
            cells = row.find_elements(By.TAG_NAME, 'td')
            if not cells:  
                cells = row.find_elements(By.TAG_NAME, 'th')
            
            if cells:
                row_data = [cell.text.strip() for cell in cells]
                if any(row_data):  
                    data.append(row_data)
                    if i < 5: 
                        print(f"Row {i}: {row_data}")
        
        if not data:
            print("No data extracted from table")
            return
        
       
        start_index = 0
        if data and any(keyword in str(data[0]).lower() for keyword in ['permit', 'inspection', 'date', 'owner']):
            start_index = 1
            print(f"Header row detected: {data[0]}")
        
       
        output_file = 'building_permits.csv'
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(columns)
            
           
            for row in data[start_index:]:
                
                if len(row) < len(columns):
                    row.extend([''] * (len(columns) - len(row)))
                elif len(row) > len(columns):
                    row = row[:len(columns)]
                writer.writerow(row)
        
        record_count = len(data) - start_index
        print(f"\nSuccess! Scraped {record_count} records.")
        print(f"Data exported to {output_file}")
        
    except Exception as e:
        print(f"An error occurred: {e}")
        if driver:
            print("\nPage source for debugging:")
            print(driver.page_source[:1000])
    
    finally:
        if driver:
            driver.quit()
            print("Browser closed.")

if __name__ == "__main__":
    print("Building Permit Scraper")
    print("=" * 50)
    print("Note: Make sure Chrome and ChromeDriver are installed")
    print("=" * 50)
    scrape_building_permits()