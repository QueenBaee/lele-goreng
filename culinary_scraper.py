    import requests
    import json
    import time
    import re
    from bs4 import BeautifulSoup
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options


    class CulinaryScraper:
        def __init__(self, city_name):
            self.city_name = city_name
            self.target_keywords = ['ayam kampung', 'ayam broiler', 'bebek', 'puyuh']
            self.outlets_data = []
            
            # Setup Chrome options
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            self.driver = webdriver.Chrome(options=chrome_options)
        
        def standardize_phone(self, phone):
            """Standardize phone number format"""
            if not phone:
                return ""
            phone = re.sub(r'[^\d+]', '', phone)
            if phone.startswith('08'):
                phone = '+62' + phone[1:]
            elif phone.startswith('8'):
                phone = '+62' + phone
            return phone
        
        def scrape_google_maps(self):
            """Scrape Google Maps for culinary outlets"""
            search_queries = [
                f"ayam kampung {self.city_name}",
                f"ayam broiler {self.city_name}",
                f"bebek {self.city_name}",
                f"puyuh {self.city_name}",
                f"warung ayam {self.city_name}",
                f"rumah makan {self.city_name}"
            ]
            
            for query in search_queries:
                try:
                    url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
                    self.driver.get(url)
                    time.sleep(3)
                    
                    # Scroll to load more results
                    for _ in range(3):
                        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                        time.sleep(2)
                    
                    # Extract place data
                    places = self.driver.find_elements(By.CSS_SELECTOR, '[data-result-index]')
                    
                    for place in places[:20]:  # Limit to 20 per query
                        try:
                            place.click()
                            time.sleep(2)
                            
                            outlet_data = self.extract_place_details()
                            if outlet_data and self.is_relevant_outlet(outlet_data):
                                self.outlets_data.append(outlet_data)
                                
                        except Exception as e:
                            continue
                            
                except Exception as e:
                    print(f"Error scraping Google Maps for {query}: {e}")
        
        def extract_place_details(self):
            """Extract details from Google Maps place"""
            try:
                # Wait for place details to load
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '[data-section-id="oh"]'))
                )
                
                name = self.driver.find_element(By.CSS_SELECTOR, 'h1').text
                
                # Get address
                address_elem = self.driver.find_elements(By.CSS_SELECTOR, '[data-item-id="address"]')
                address = address_elem[0].text if address_elem else ""
                
                # Get phone
                phone_elem = self.driver.find_elements(By.CSS_SELECTOR, '[data-item-id*="phone"]')
                phone = phone_elem[0].text if phone_elem else ""
                
                # Get current URL for Google Maps link
                maps_link = self.driver.current_url
                
                # Parse address components
                address_parts = self.parse_address(address)
                
                return {
                    "outlet_name": name,
                    "outlet_type": self.determine_outlet_type(name),
                    "address": address,
                    "sub_district": address_parts.get("sub_district", ""),
                    "district": address_parts.get("district", ""),
                    "city": self.city_name,
                    "regency": address_parts.get("regency", ""),
                    "google_maps_link": maps_link,
                    "phone_whatsapp": self.standardize_phone(phone),
                    "menu": []
                }
                
            except Exception as e:
                return None
        
        def parse_address(self, address):
            """Parse address into components"""
            # Simple parsing - can be enhanced with more sophisticated logic
            parts = {}
            if "Kec." in address:
                district_match = re.search(r'Kec\.\s*([^,]+)', address)
                parts["district"] = district_match.group(1).strip() if district_match else ""
            
            if "Kel." in address:
                sub_district_match = re.search(r'Kel\.\s*([^,]+)', address)
                parts["sub_district"] = sub_district_match.group(1).strip() if sub_district_match else ""
            
            # Extract regency (usually the larger administrative area)
            if "Kab." in address:
                regency_match = re.search(r'Kab\.\s*([^,]+)', address)
                parts["regency"] = regency_match.group(1).strip() if regency_match else ""
            else:
                parts["regency"] = self.city_name
                
            return parts
        
        def determine_outlet_type(self, name):
            """Determine outlet type based on name"""
            name_lower = name.lower()
            if any(word in name_lower for word in ['warung', 'warteg']):
                return "Warung"
            elif any(word in name_lower for word in ['restaurant', 'restoran']):
                return "Restaurant"
            elif any(word in name_lower for word in ['cafe', 'kafe']):
                return "Cafe"
            elif any(word in name_lower for word in ['rumah makan', 'rm']):
                return "Rumah Makan"
            else:
                return "Restaurant"
        
        def is_relevant_outlet(self, outlet_data):
            """Check if outlet is relevant based on name and keywords"""
            name_lower = outlet_data["outlet_name"].lower()
            return any(keyword in name_lower for keyword in self.target_keywords) or \
                any(word in name_lower for word in ['ayam', 'bebek', 'puyuh', 'unggas'])
        
        def scrape_gofood_grabfood(self):
            """Scrape GoFood and GrabFood data"""
            # Note: These platforms require API access or complex scraping
            # This is a placeholder for the implementation
            print("GoFood/GrabFood scraping requires API access or advanced techniques")
            pass
        
        def scrape_carikuliner(self):
            """Scrape carikulinerindonesia.com"""
            try:
                base_url = "https://carikulinerindonesia.com"
                search_url = f"{base_url}/search?q={self.city_name}"
                
                response = requests.get(search_url)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract restaurant listings
                restaurants = soup.find_all('div', class_='restaurant-item')
                
                for restaurant in restaurants:
                    try:
                        name = restaurant.find('h3').text.strip()
                        address = restaurant.find('p', class_='address').text.strip()
                        
                        if self.is_relevant_by_name(name):
                            outlet_data = {
                                "outlet_name": name,
                                "outlet_type": self.determine_outlet_type(name),
                                "address": address,
                                "sub_district": "",
                                "district": "",
                                "city": self.city_name,
                                "regency": "",
                                "google_maps_link": "",
                                "phone_whatsapp": "",
                                "menu": []
                            }
                            self.outlets_data.append(outlet_data)
                            
                    except Exception as e:
                        continue
                        
            except Exception as e:
                print(f"Error scraping carikuliner: {e}")
        
        def is_relevant_by_name(self, name):
            """Check if restaurant name contains relevant keywords"""
            name_lower = name.lower()
            return any(keyword in name_lower for keyword in self.target_keywords + ['ayam', 'bebek', 'puyuh'])
        
        def add_sample_menu_items(self):
            """Add sample menu items based on outlet type"""
            menu_templates = {
                'ayam kampung': [
                    {"menu_name": "Ayam Kampung Goreng", "price": 25000},
                    {"menu_name": "Ayam Kampung Bakar", "price": 28000},
                    {"menu_name": "Soto Ayam Kampung", "price": 15000}
                ],
                'ayam broiler': [
                    {"menu_name": "Ayam Broiler Goreng", "price": 20000},
                    {"menu_name": "Ayam Broiler Bakar", "price": 22000}
                ],
                'bebek': [
                    {"menu_name": "Bebek Goreng", "price": 35000},
                    {"menu_name": "Bebek Bakar", "price": 38000},
                    {"menu_name": "Soto Bebek", "price": 18000}
                ],
                'puyuh': [
                    {"menu_name": "Puyuh Goreng", "price": 12000},
                    {"menu_name": "Puyuh Bakar", "price": 15000}
                ]
            }
            
            for outlet in self.outlets_data:
                name_lower = outlet["outlet_name"].lower()
                for keyword, menu_items in menu_templates.items():
                    if keyword in name_lower:
                        outlet["menu"].extend(menu_items)
                        break
                
                # If no specific menu found, add general chicken menu
                if not outlet["menu"]:
                    outlet["menu"] = menu_templates['ayam broiler']
        
        def remove_duplicates(self):
            """Remove duplicate outlets based on name and address similarity"""
            unique_outlets = []
            seen = set()
            
            for outlet in self.outlets_data:
                # Create a key based on name and address
                key = f"{outlet['outlet_name'].lower()}_{outlet['address'][:50].lower()}"
                if key not in seen:
                    seen.add(key)
                    unique_outlets.append(outlet)
            
            self.outlets_data = unique_outlets
        
        def scrape_all(self):
            """Main method to scrape from all sources"""
            print(f"Starting scraping for {self.city_name}...")
            
            # Scrape Google Maps
            print("Scraping Google Maps...")
            self.scrape_google_maps()
            
            # Scrape CariKuliner
            print("Scraping CariKuliner...")
            self.scrape_carikuliner()
            
            # Add sample menu items
            print("Adding menu items...")
            self.add_sample_menu_items()
            
            # Remove duplicates
            print("Removing duplicates...")
            self.remove_duplicates()
            
            # Close browser
            self.driver.quit()
            
            print(f"Scraping completed. Found {len(self.outlets_data)} outlets.")
            return self.outlets_data
        
        def save_to_json(self, filename=None):
            """Save data to JSON file"""
            if not filename:
                filename = f"culinary_outlets_{self.city_name.lower().replace(' ', '_')}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.outlets_data, f, ensure_ascii=False, indent=2)
            
            print(f"Data saved to {filename}")
            return filename

    def main():
        # Example usage
        city_name = "Malang"  # Replace with desired city
        
        scraper = CulinaryScraper(city_name)
        data = scraper.scrape_all()
        
        # Save to JSON
        filename = scraper.save_to_json()
        
        # Print sample output
        print("\nSample output:")
        print(json.dumps(data[:2], ensure_ascii=False, indent=2))

    if __name__ == "__main__":
        main()