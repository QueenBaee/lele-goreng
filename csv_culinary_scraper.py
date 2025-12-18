import requests
import csv
import time
import re
import random
import logging
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
from difflib import SequenceMatcher
from concurrent.futures import ThreadPoolExecutor
import threading

class CSVCulinaryScraper:
    def __init__(self, city_name, max_workers=3):
        self.city_name = city_name
        self.keywords = ["ayam", "bebek", "puyuh", "dara", "kalkun", "unggas"]
        self.outlets_data = []
        self.seen_outlets = set()
        self.lock = threading.Lock()
        self.max_workers = max_workers
        
        # Setup logging
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
        # Menu defaults
        self.menu_defaults = {
            "ayam": ["Ayam Goreng:20000", "Ayam Bakar:22000"],
            "bebek": ["Bebek Goreng:35000", "Bebek Bakar:38000"],
            "puyuh": ["Puyuh Goreng:12000"],
            "dara": ["Dara Bakar:25000"],
            "kalkun": ["Kalkun Panggang:40000"],
            "unggas": ["Unggas Goreng:22000"]
        }
        
        # Indonesian subdistricts (sample for Malang)
        self.subdistricts = [
            "Sukun", "Klojen", "Lowokwaru", "Blimbing", "Kedungkandang",
            "Dinoyo", "Mojolangu", "Tlogomas", "Bunulrejo", "Pandanwangi"
        ]
    
    def create_driver(self):
        """Create Chrome driver instance"""
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        return driver
    
    def generate_search_queries(self):
        """Generate search queries combining keywords with city and subdistricts"""
        queries = []
        for keyword in self.keywords:
            # City-level queries
            queries.append(f"{keyword} {self.city_name}")
            
            # Subdistrict-level queries
            for subdistrict in self.subdistricts:
                queries.append(f"{keyword} {self.city_name} {subdistrict}")
        
        return queries
    
    def human_delay(self, min_sec=1, max_sec=3):
        """Random human-like delay"""
        time.sleep(random.uniform(min_sec, max_sec))
    
    def standardize_phone(self, phone):
        """Standardize Indonesian phone numbers"""
        if not phone:
            return ""
        
        # Clean phone number
        phone = re.sub(r'[^\d+]', '', phone)
        
        # Indonesian phone patterns
        if phone.startswith('08'):
            phone = '+62' + phone[1:]
        elif phone.startswith('8') and len(phone) >= 10:
            phone = '+62' + phone
        elif phone.startswith('62') and not phone.startswith('+62'):
            phone = '+' + phone
        
        # Validate length (10-16 digits)
        if len(phone) < 10 or len(phone) > 16:
            return ""
        
        return phone
    
    def parse_address(self, address):
        """Parse Indonesian address components"""
        parts = {"sub_district": "", "district": "", "regency": ""}
        
        if not address:
            return parts
        
        # District patterns
        district_patterns = [r'Kec\.?\s*([^,]+)', r'Kecamatan\s*([^,]+)']
        for pattern in district_patterns:
            match = re.search(pattern, address, re.IGNORECASE)
            if match:
                parts["district"] = match.group(1).strip()
                break
        
        # Sub-district patterns
        sub_patterns = [r'Kel\.?\s*([^,]+)', r'Kelurahan\s*([^,]+)', r'Desa\s*([^,]+)']
        for pattern in sub_patterns:
            match = re.search(pattern, address, re.IGNORECASE)
            if match:
                parts["sub_district"] = match.group(1).strip()
                break
        
        # Regency patterns
        regency_patterns = [r'Kab\.?\s*([^,]+)', r'Kabupaten\s*([^,]+)', r'Kota\s*([^,]+)']
        for pattern in regency_patterns:
            match = re.search(pattern, address, re.IGNORECASE)
            if match:
                parts["regency"] = match.group(1).strip()
                break
        
        # Default regency to city name
        if not parts["regency"]:
            parts["regency"] = self.city_name
        
        return parts
    
    def determine_outlet_type(self, name):
        """Determine outlet type from name"""
        name_lower = name.lower()
        
        type_mapping = {
            'Warung': ['warung', 'warteg'],
            'Restaurant': ['restaurant', 'restoran', 'resto'],
            'Rumah Makan': ['rumah makan', 'rm '],
            'Depot': ['depot', 'depo'],
            'Cafe': ['cafe', 'kafe'],
            'Kedai': ['kedai', 'toko']
        }
        
        for outlet_type, keywords in type_mapping.items():
            if any(keyword in name_lower for keyword in keywords):
                return outlet_type
        
        return "Restaurant"
    
    def assign_default_menu(self, outlet_name):
        """Assign default menu based on outlet name"""
        name_lower = outlet_name.lower()
        
        for keyword, menu_items in self.menu_defaults.items():
            if keyword in name_lower:
                return ";".join(menu_items)
        
        # Default to ayam menu
        return ";".join(self.menu_defaults["ayam"])
    
    def is_relevant_outlet(self, outlet_data):
        """Check if outlet is relevant to poultry keywords"""
        if not outlet_data or not outlet_data.get("outlet_name"):
            return False
        
        name_lower = outlet_data["outlet_name"].lower()
        address_lower = outlet_data.get("address", "").lower()
        
        # Check for keywords
        all_keywords = self.keywords + ['chicken', 'duck', 'quail', 'poultry', 'unggas']
        
        for keyword in all_keywords:
            if keyword in name_lower or keyword in address_lower:
                return True
        
        return False
    
    def infinite_scroll_google_maps(self, driver):
        """Infinite scroll until all results loaded"""
        self.logger.info("Starting infinite scroll...")
        
        selectors = [
            'div[data-result-index]',
            'div.Nv2PK',
            'div.qBF1Pd',
            'a[data-result-index]',
            '[role="article"]'
        ]
        
        last_count = 0
        no_change_attempts = 0
        max_attempts = 5
        
        while no_change_attempts < max_attempts:
            # Scroll window and results panel
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            
            try:
                results_panel = driver.find_element(By.CSS_SELECTOR, '[role="main"]')
                driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", results_panel)
            except:
                pass
            
            self.human_delay(2, 4)
            
            # Count current places
            current_count = 0
            for selector in selectors:
                try:
                    places = driver.find_elements(By.CSS_SELECTOR, selector)
                    current_count = max(current_count, len(places))
                except:
                    continue
            
            if current_count == last_count:
                no_change_attempts += 1
            else:
                no_change_attempts = 0
                last_count = current_count
            
            self.logger.info(f"Found {current_count} places, no change attempts: {no_change_attempts}")
        
        return self.get_all_places(driver)
    
    def get_all_places(self, driver):
        """Get all place elements"""
        selectors = [
            'div[data-result-index]',
            'div.Nv2PK', 
            'div.qBF1Pd',
            'a[data-result-index]'
        ]
        
        for selector in selectors:
            try:
                places = driver.find_elements(By.CSS_SELECTOR, selector)
                if places:
                    self.logger.info(f"Found {len(places)} places with selector: {selector}")
                    return places
            except:
                continue
        
        return []
    
    def extract_place_details(self, driver):
        """Extract place details from Google Maps"""
        try:
            # Wait for details
            wait = WebDriverWait(driver, 10)
            
            # Extract name
            name_selectors = ['h1[data-attrid="title"]', 'h1.DUwDvf', 'h1']
            name = ""
            for selector in name_selectors:
                try:
                    element = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                    if element.text.strip():
                        name = element.text.strip()
                        break
                except:
                    continue
            
            if not name:
                return None
            
            # Extract address
            address = ""
            address_selectors = ['[data-item-id="address"]', '.rogA2c']
            for selector in address_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for elem in elements:
                        if elem.text.strip():
                            address = elem.text.strip()
                            break
                    if address:
                        break
                except:
                    continue
            
            # Extract phone
            phone = ""
            phone_selectors = ['[data-item-id*="phone"]', 'button[aria-label*="Phone"]']
            for selector in phone_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for elem in elements:
                        text = elem.text.strip()
                        if re.search(r'[\d\+\-\(\)\s]{8,}', text):
                            phone = text
                            break
                    if phone:
                        break
                except:
                    continue
            
            # Parse address
            address_parts = self.parse_address(address)
            
            return {
                "outlet_name": name,
                "outlet_type": self.determine_outlet_type(name),
                "address": address,
                "sub_district": address_parts["sub_district"],
                "district": address_parts["district"],
                "city": self.city_name,
                "regency": address_parts["regency"],
                "google_maps_link": driver.current_url,
                "phone_whatsapp": self.standardize_phone(phone),
                "menu": self.assign_default_menu(name)
            }
            
        except Exception as e:
            self.logger.error(f"Error extracting details: {e}")
            return None
    
    def scrape_google_maps_query(self, query):
        """Scrape single Google Maps query"""
        driver = self.create_driver()
        results = []
        
        try:
            self.logger.info(f"Scraping query: {query}")
            
            url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
            driver.get(url)
            self.human_delay(3, 5)
            
            # Infinite scroll
            places = self.infinite_scroll_google_maps(driver)
            self.logger.info(f"Found {len(places)} places for query: {query}")
            
            # Process each place
            for i, place in enumerate(places):
                try:
                    # Scroll into view and click
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", place)
                    self.human_delay(0.5, 1)
                    place.click()
                    self.human_delay(2, 3)
                    
                    outlet_data = self.extract_place_details(driver)
                    if outlet_data and self.is_relevant_outlet(outlet_data):
                        # Check for duplicates
                        outlet_key = f"{outlet_data['outlet_name'].lower()}_{outlet_data['address'][:50].lower()}"
                        
                        with self.lock:
                            if outlet_key not in self.seen_outlets:
                                self.seen_outlets.add(outlet_key)
                                results.append(outlet_data)
                                self.logger.info(f"Added: {outlet_data['outlet_name']}")
                    
                    self.human_delay(1, 2)
                    
                except Exception as e:
                    self.logger.error(f"Error processing place {i}: {e}")
                    continue
            
        except Exception as e:
            self.logger.error(f"Error with query {query}: {e}")
        
        finally:
            driver.quit()
        
        return results
    
    def scrape_carikuliner(self):
        """Scrape CariKuliner Indonesia"""
        results = []
        
        try:
            for keyword in self.keywords:
                url = f"https://carikulinerindonesia.com/search?q={keyword}+{self.city_name}"
                
                response = requests.get(url, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract restaurant data (placeholder - adjust selectors based on actual site)
                restaurants = soup.find_all('div', class_='restaurant-card')
                
                for restaurant in restaurants:
                    try:
                        name_elem = restaurant.find('h3') or restaurant.find('h2')
                        address_elem = restaurant.find('p', class_='address')
                        
                        if name_elem:
                            name = name_elem.text.strip()
                            address = address_elem.text.strip() if address_elem else ""
                            
                            if self.is_relevant_outlet({"outlet_name": name}):
                                address_parts = self.parse_address(address)
                                
                                outlet_data = {
                                    "outlet_name": name,
                                    "outlet_type": self.determine_outlet_type(name),
                                    "address": address,
                                    "sub_district": address_parts["sub_district"],
                                    "district": address_parts["district"],
                                    "city": self.city_name,
                                    "regency": address_parts["regency"],
                                    "google_maps_link": "",
                                    "phone_whatsapp": "",
                                    "menu": self.assign_default_menu(name)
                                }
                                
                                results.append(outlet_data)
                    
                    except Exception as e:
                        continue
                
                self.human_delay(1, 2)
        
        except Exception as e:
            self.logger.error(f"Error scraping CariKuliner: {e}")
        
        return results
    
    def deduplicate_results(self, results):
        """Remove duplicates using fuzzy matching"""
        unique_results = []
        seen_names = []
        
        for result in results:
            name = result["outlet_name"].lower().strip()
            is_duplicate = False
            
            for seen_name in seen_names:
                if SequenceMatcher(None, name, seen_name).ratio() > 0.85:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                seen_names.append(name)
                unique_results.append(result)
        
        removed = len(results) - len(unique_results)
        self.logger.info(f"Removed {removed} duplicates")
        
        return unique_results
    
    def scrape_all_parallel(self):
        """Main scraping method with parallel processing"""
        self.logger.info(f"Starting scraping for {self.city_name}")
        
        # Generate queries
        queries = self.generate_search_queries()
        self.logger.info(f"Generated {len(queries)} search queries")
        
        all_results = []
        
        # Scrape Google Maps in parallel
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = [executor.submit(self.scrape_google_maps_query, query) for query in queries]
            
            for future in futures:
                try:
                    results = future.result(timeout=300)  # 5 minute timeout
                    all_results.extend(results)
                except Exception as e:
                    self.logger.error(f"Query failed: {e}")
        
        # Scrape CariKuliner
        cari_results = self.scrape_carikuliner()
        all_results.extend(cari_results)
        
        # Deduplicate
        unique_results = self.deduplicate_results(all_results)
        
        self.logger.info(f"Scraping completed: {len(unique_results)} unique outlets")
        return unique_results
    
    def save_to_csv(self, results, filename=None):
        """Save results to CSV"""
        if not filename:
            filename = f"culinary_outlets_{self.city_name.lower().replace(' ', '_')}.csv"
        
        fieldnames = [
            'outlet_name', 'outlet_type', 'address', 'sub_district', 
            'district', 'city', 'regency', 'google_maps_link', 
            'phone_whatsapp', 'menu'
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for result in results:
                writer.writerow(result)
        
        self.logger.info(f"Saved {len(results)} outlets to {filename}")
        return filename

def main():
    """Example usage"""
    city = "Malang"
    
    scraper = CSVCulinaryScraper(city, max_workers=2)
    results = scraper.scrape_all_parallel()
    
    filename = scraper.save_to_csv(results)
    
    print(f"\n🎉 SCRAPING COMPLETED!")
    print(f"City: {city}")
    print(f"Total outlets: {len(results)}")
    print(f"CSV file: {filename}")
    
    # Show sample
    if results:
        print(f"\nSample result:")
        sample = results[0]
        for key, value in sample.items():
            print(f"{key}: {value}")

if __name__ == "__main__":
    main()