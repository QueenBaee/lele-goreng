import requests
import json
import time
import re
import random
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import (
    TimeoutException, StaleElementReferenceException, 
    NoSuchElementException, ElementClickInterceptedException
)
from difflib import SequenceMatcher

class EnhancedCulinaryScraper:
    def __init__(self, city_name):
        self.city_name = city_name
        self.target_keywords = ['ayam kampung', 'ayam broiler', 'bebek', 'puyuh']
        self.outlets_data = []
        self.seen_outlets = set()
        
        # Enhanced Chrome options
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        self.wait = WebDriverWait(self.driver, 15)
    
    def human_delay(self, min_seconds=1, max_seconds=3):
        """Random human-like delay"""
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def safe_click(self, element, max_retries=3):
        """Safe click with scroll into view and retry logic"""
        for attempt in range(max_retries):
            try:
                # Scroll element into view
                self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)
                self.human_delay(0.5, 1)
                
                # Try to click
                element.click()
                return True
                
            except (StaleElementReferenceException, ElementClickInterceptedException) as e:
                if attempt < max_retries - 1:
                    print(f"Click failed (attempt {attempt + 1}), retrying...")
                    self.human_delay(1, 2)
                    continue
                else:
                    print(f"Failed to click after {max_retries} attempts: {e}")
                    return False
            except Exception as e:
                print(f"Unexpected click error: {e}")
                return False
        return False
    
    def infinite_scroll_google_maps(self):
        """Implement infinite scrolling until no new content loads"""
        print("Starting infinite scroll...")
        
        # Multiple robust selectors for places
        place_selectors = [
            'div[data-result-index]',
            'div.Nv2PK',
            'div.qBF1Pd', 
            'div.UaQhfb',
            'a[data-result-index]',
            '[role="article"]',
            '.hfpxzc'
        ]
        
        last_height = 0
        no_change_attempts = 0
        max_no_change = 5
        total_scrolls = 0
        
        while no_change_attempts < max_no_change and total_scrolls < 50:
            # Scroll to bottom
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            
            # Also try scrolling the results panel
            try:
                results_panel = self.driver.find_element(By.CSS_SELECTOR, '[role="main"]')
                self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", results_panel)
            except:
                pass
            
            self.human_delay(2, 4)
            
            # Check for new height
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            
            # Count current places using multiple selectors
            current_places = 0
            for selector in place_selectors:
                try:
                    places = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if places:
                        current_places = max(current_places, len(places))
                        break
                except:
                    continue
            
            print(f"Scroll {total_scrolls + 1}: Found {current_places} places, Height: {new_height}")
            
            if new_height == last_height:
                no_change_attempts += 1
                print(f"No height change (attempt {no_change_attempts}/{max_no_change})")
            else:
                no_change_attempts = 0
                last_height = new_height
            
            total_scrolls += 1
            
            # Check if "End of list" or similar appears
            try:
                end_indicators = [
                    "You've reached the end",
                    "No more results", 
                    "End of list",
                    "Anda telah mencapai akhir"
                ]
                page_text = self.driver.page_source.lower()
                if any(indicator.lower() in page_text for indicator in end_indicators):
                    print("Reached end of results")
                    break
            except:
                pass
        
        print(f"Scrolling completed after {total_scrolls} scrolls")
        return self.get_all_places()
    
    def get_all_places(self):
        """Get all place elements using multiple selectors"""
        place_selectors = [
            'div[data-result-index]',
            'div.Nv2PK',
            'div.qBF1Pd',
            'div.UaQhfb', 
            'a[data-result-index]',
            '[role="article"]',
            '.hfpxzc'
        ]
        
        all_places = []
        for selector in place_selectors:
            try:
                places = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if places:
                    print(f"Found {len(places)} places with selector: {selector}")
                    all_places = places
                    break
            except Exception as e:
                continue
        
        return all_places
    
    def wait_for_place_details(self):
        """Wait for place details panel to load"""
        detail_selectors = [
            'h1[data-attrid="title"]',
            'h1.DUwDvf',
            '[data-section-id="oh"] h1',
            'h1.x3AX1-LfntMc-header-title-title',
            'h1'
        ]
        
        for selector in detail_selectors:
            try:
                element = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                if element and element.text.strip():
                    return True
            except TimeoutException:
                continue
        
        return False
    
    def extract_place_details(self):
        """Enhanced place details extraction with multiple selectors"""
        try:
            # Wait for details to load
            if not self.wait_for_place_details():
                return None
            
            # Extract name with multiple selectors
            name_selectors = [
                'h1[data-attrid="title"]',
                'h1.DUwDvf', 
                '[data-section-id="oh"] h1',
                'h1.x3AX1-LfntMc-header-title-title',
                'h1'
            ]
            
            name = ""
            for selector in name_selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if element and element.text.strip():
                        name = element.text.strip()
                        break
                except:
                    continue
            
            if not name:
                return None
            
            # Extract address with multiple selectors
            address_selectors = [
                '[data-item-id="address"]',
                '[data-section-id="ad"] .rogA2c',
                '.rogA2c .Io6YTe',
                'button[data-item-id="address"]',
                '[aria-label*="Address"]'
            ]
            
            address = ""
            for selector in address_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element and element.text.strip():
                            address = element.text.strip()
                            break
                    if address:
                        break
                except:
                    continue
            
            # Extract phone with multiple selectors
            phone_selectors = [
                '[data-item-id*="phone"]',
                'button[aria-label*="Phone"]',
                '[data-section-id="pn0"] button',
                'button[jsaction*="phone"]'
            ]
            
            phone = ""
            for selector in phone_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        text = element.text.strip()
                        if text and re.search(r'[\d\+\-\(\)\s]{8,}', text):
                            phone = text
                            break
                    if phone:
                        break
                except:
                    continue
            
            # Get current URL for Google Maps link
            maps_link = self.driver.current_url
            
            # Parse address components
            address_parts = self.parse_address(address)
            
            outlet_data = {
                "outlet_name": name,
                "outlet_type": self.determine_outlet_type(name),
                "address": address,
                "sub_district": address_parts.get("sub_district", ""),
                "district": address_parts.get("district", ""),
                "city": self.city_name,
                "regency": address_parts.get("regency", self.city_name),
                "google_maps_link": maps_link,
                "phone_whatsapp": self.standardize_phone(phone),
                "menu": []
            }
            
            return outlet_data
            
        except Exception as e:
            print(f"Error extracting place details: {e}")
            return None
    
    def scrape_google_maps(self):
        """Enhanced Google Maps scraping with infinite scroll"""
        search_queries = [
            f"ayam kampung {self.city_name}",
            f"ayam broiler {self.city_name}", 
            f"bebek {self.city_name}",
            f"puyuh {self.city_name}",
            f"warung ayam {self.city_name}",
            f"rumah makan ayam {self.city_name}",
            f"depot ayam {self.city_name}",
            f"restoran bebek {self.city_name}"
        ]
        
        for query_idx, query in enumerate(search_queries):
            try:
                print(f"\n🔍 Searching: {query} ({query_idx + 1}/{len(search_queries)})")
                
                url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
                self.driver.get(url)
                self.human_delay(3, 5)
                
                # Infinite scroll to load all results
                places = self.infinite_scroll_google_maps()
                
                print(f"Found {len(places)} total places for query: {query}")
                
                # Process each place (NO LIMIT!)
                processed = 0
                for i, place in enumerate(places):
                    try:
                        print(f"Processing place {i + 1}/{len(places)}")
                        
                        # Safe click with retry
                        if self.safe_click(place):
                            self.human_delay(2, 4)
                            
                            outlet_data = self.extract_place_details()
                            if outlet_data and self.is_relevant_outlet(outlet_data):
                                # Check for duplicates
                                outlet_key = f"{outlet_data['outlet_name'].lower()}_{outlet_data['address'][:50].lower()}"
                                if outlet_key not in self.seen_outlets:
                                    self.seen_outlets.add(outlet_key)
                                    self.outlets_data.append(outlet_data)
                                    processed += 1
                                    print(f"✅ Added: {outlet_data['outlet_name']}")
                                else:
                                    print(f"⚠️ Duplicate skipped: {outlet_data['outlet_name']}")
                        
                        # Random delay between clicks
                        self.human_delay(1, 3)
                        
                    except Exception as e:
                        print(f"Error processing place {i + 1}: {e}")
                        continue
                
                print(f"Processed {processed} relevant outlets from query: {query}")
                
            except Exception as e:
                print(f"Error with query '{query}': {e}")
                continue
    
    def is_relevant_outlet(self, outlet_data):
        """Enhanced relevance checking with fuzzy matching"""
        if not outlet_data or not outlet_data.get("outlet_name"):
            return False
        
        name_lower = outlet_data["outlet_name"].lower()
        address_lower = outlet_data.get("address", "").lower()
        
        # Primary keywords (high relevance)
        primary_keywords = ['ayam kampung', 'ayam broiler', 'bebek', 'puyuh']
        
        # Secondary keywords (medium relevance) 
        secondary_keywords = [
            'ayam', 'chicken', 'duck', 'quail', 'unggas', 'poultry',
            'warung', 'rumah makan', 'depot', 'restoran', 'rm'
        ]
        
        # Check primary keywords
        for keyword in primary_keywords:
            if keyword in name_lower or keyword in address_lower:
                return True
        
        # Check secondary keywords (need at least 2)
        secondary_matches = sum(1 for keyword in secondary_keywords 
                              if keyword in name_lower or keyword in address_lower)
        
        if secondary_matches >= 2:
            return True
        
        # Fuzzy matching for variations
        fuzzy_keywords = ['ayam', 'bebek', 'puyuh', 'kampung', 'broiler']
        for keyword in fuzzy_keywords:
            for word in name_lower.split():
                if len(word) > 3 and SequenceMatcher(None, keyword, word).ratio() > 0.8:
                    return True
        
        return False
    
    def standardize_phone(self, phone):
        """Enhanced phone standardization"""
        if not phone:
            return ""
        
        # Clean phone number
        phone = re.sub(r'[^\d+]', '', phone)
        
        # Indonesian phone number patterns
        if phone.startswith('08'):
            phone = '+62' + phone[1:]
        elif phone.startswith('8') and len(phone) >= 10:
            phone = '+62' + phone
        elif phone.startswith('62') and not phone.startswith('+62'):
            phone = '+' + phone
        
        # Validate length
        if len(phone) < 10 or len(phone) > 16:
            return ""
        
        return phone
    
    def parse_address(self, address):
        """Enhanced address parsing"""
        parts = {}
        
        if not address:
            return parts
        
        # Indonesian address patterns
        patterns = {
            'district': [r'Kec\.?\s*([^,]+)', r'Kecamatan\s*([^,]+)'],
            'sub_district': [r'Kel\.?\s*([^,]+)', r'Kelurahan\s*([^,]+)', r'Desa\s*([^,]+)'],
            'regency': [r'Kab\.?\s*([^,]+)', r'Kabupaten\s*([^,]+)', r'Kota\s*([^,]+)']
        }
        
        for key, pattern_list in patterns.items():
            for pattern in pattern_list:
                match = re.search(pattern, address, re.IGNORECASE)
                if match:
                    parts[key] = match.group(1).strip()
                    break
        
        # Default regency to city name if not found
        if not parts.get('regency'):
            parts['regency'] = self.city_name
        
        return parts
    
    def determine_outlet_type(self, name):
        """Enhanced outlet type determination"""
        name_lower = name.lower()
        
        type_patterns = {
            'Warung': ['warung', 'warteg', 'warkop'],
            'Restaurant': ['restaurant', 'restoran', 'resto'],
            'Rumah Makan': ['rumah makan', 'rm ', 'r.m'],
            'Depot': ['depot', 'depo'],
            'Cafe': ['cafe', 'kafe', 'coffee'],
            'Kedai': ['kedai', 'toko']
        }
        
        for outlet_type, patterns in type_patterns.items():
            if any(pattern in name_lower for pattern in patterns):
                return outlet_type
        
        return "Restaurant"  # Default
    
    def add_sample_menu_items(self):
        """Enhanced menu item assignment"""
        menu_templates = {
            'ayam kampung': [
                {"menu_name": "Ayam Kampung Goreng", "price": 25000},
                {"menu_name": "Ayam Kampung Bakar", "price": 28000},
                {"menu_name": "Soto Ayam Kampung", "price": 15000},
                {"menu_name": "Ayam Kampung Gulai", "price": 30000}
            ],
            'ayam broiler': [
                {"menu_name": "Ayam Broiler Goreng", "price": 20000},
                {"menu_name": "Ayam Broiler Bakar", "price": 22000},
                {"menu_name": "Ayam Broiler Kremes", "price": 24000}
            ],
            'bebek': [
                {"menu_name": "Bebek Goreng", "price": 35000},
                {"menu_name": "Bebek Bakar", "price": 38000},
                {"menu_name": "Soto Bebek", "price": 18000},
                {"menu_name": "Bebek Kremes", "price": 40000}
            ],
            'puyuh': [
                {"menu_name": "Puyuh Goreng", "price": 12000},
                {"menu_name": "Puyuh Bakar", "price": 15000},
                {"menu_name": "Puyuh Bumbu Rujak", "price": 14000}
            ]
        }
        
        for outlet in self.outlets_data:
            if outlet["menu"]:  # Skip if already has menu
                continue
                
            name_lower = outlet["outlet_name"].lower()
            
            # Assign menu based on name
            for keyword, menu_items in menu_templates.items():
                if keyword in name_lower:
                    outlet["menu"] = menu_items.copy()
                    break
            
            # Default menu if no match
            if not outlet["menu"]:
                outlet["menu"] = menu_templates['ayam broiler'].copy()
    
    def enhanced_remove_duplicates(self):
        """Enhanced duplicate removal with fuzzy matching"""
        unique_outlets = []
        seen_names = []
        
        for outlet in self.outlets_data:
            name = outlet["outlet_name"].lower().strip()
            address = outlet["address"].lower().strip()[:50]
            
            is_duplicate = False
            
            # Check against existing names
            for seen_name in seen_names:
                # Exact match
                if name == seen_name:
                    is_duplicate = True
                    break
                
                # Fuzzy match (85% similarity)
                if SequenceMatcher(None, name, seen_name).ratio() > 0.85:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                seen_names.append(name)
                unique_outlets.append(outlet)
        
        removed_count = len(self.outlets_data) - len(unique_outlets)
        print(f"Removed {removed_count} duplicates")
        
        self.outlets_data = unique_outlets
    
    def scrape_all(self):
        """Main enhanced scraping method"""
        print(f"🚀 Starting enhanced scraping for {self.city_name}...")
        
        try:
            # Scrape Google Maps with infinite scroll
            print("📍 Scraping Google Maps...")
            self.scrape_google_maps()
            
            # Add menu items
            print("🍽️ Adding menu items...")
            self.add_sample_menu_items()
            
            # Enhanced duplicate removal
            print("🔄 Removing duplicates...")
            self.enhanced_remove_duplicates()
            
            print(f"✅ Scraping completed! Found {len(self.outlets_data)} unique outlets.")
            
        except Exception as e:
            print(f"❌ Error during scraping: {e}")
        
        finally:
            # Always close browser
            try:
                self.driver.quit()
            except:
                pass
        
        return self.outlets_data
    
    def save_to_json(self, filename=None):
        """Save with validation"""
        if not filename:
            filename = f"enhanced_culinary_outlets_{self.city_name.lower().replace(' ', '_')}.json"
        
        # Validate data
        valid_outlets = []
        for outlet in self.outlets_data:
            if outlet.get("outlet_name") and outlet.get("address"):
                valid_outlets.append(outlet)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(valid_outlets, f, ensure_ascii=False, indent=2)
        
        print(f"💾 Data saved to {filename} ({len(valid_outlets)} outlets)")
        return filename

def main():
    city_name = "Malang"
    
    scraper = EnhancedCulinaryScraper(city_name)
    data = scraper.scrape_all()
    
    filename = scraper.save_to_json()
    
    print(f"\n📊 FINAL SUMMARY")
    print("=" * 40)
    print(f"City: {city_name}")
    print(f"Total outlets: {len(data)}")
    print(f"Output file: {filename}")
    
    if data:
        print(f"\n📋 SAMPLE OUTPUT:")
        print(json.dumps(data[0], ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()