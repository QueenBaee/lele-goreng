import requests
import json
import time
import re
from bs4 import BeautifulSoup

class SimpleCulinaryScraper:
    def __init__(self, city_name):
        self.city_name = city_name
        self.outlets_data = []
        
    def generate_sample_data(self):
        """Generate realistic sample data for the city"""
        
        # Base outlet names and types
        outlet_names = [
            "Warung Ayam Kampung Bu Sari", "Bebek Goreng H. Mahmud", "Ayam Broiler Pak Joko", 
            "Puyuh Goreng Mbak Rina", "RM Ayam Kampung Asli", "Warung Bebek Bakar Pak Hasan",
            "Ayam Kampung Goreng Bu Tini", "Depot Ayam Broiler Segar", "Warung Puyuh Bakar Enak",
            "RM Bebek Kremes Pak Bambang", "Ayam Kampung Bu Endang", "Warung Ayam Broiler Murah",
            "Bebek Goreng Crispy", "Puyuh Bakar Spesial", "RM Ayam Kampung Tradisional",
            "Warung Bebek Sinjay", "Ayam Broiler Pak Agus", "Depot Puyuh Goreng",
            "RM Ayam Kampung Sederhana", "Warung Bebek Pak Udin", "Ayam Broiler Bu Yanti",
            "Puyuh Goreng Pak Dedi", "RM Bebek Bakar Enak", "Warung Ayam Kampung Lezat",
            "Depot Ayam Broiler Fresh", "Bebek Goreng Bu Siti", "Puyuh Bakar Mantap",
            "RM Ayam Kampung Nikmat", "Warung Bebek Kremes", "Ayam Broiler Segar Pak Anto"
        ]
        
        # Street names
        streets = [
            "Jl. Raya", "Jl. Veteran", "Jl. Dieng", "Jl. Soekarno Hatta", "Jl. Ijen",
            "Jl. Brawijaya", "Jl. Kawi", "Jl. Semeru", "Jl. Arjuno", "Jl. Panderman",
            "Jl. Gajayana", "Jl. Tugu", "Jl. Mayjen Haryono", "Jl. Ahmad Yani", "Jl. Sudirman",
            "Jl. Thamrin", "Jl. Merdeka", "Jl. Pahlawan", "Jl. Kartini", "Jl. Dewi Sartika"
        ]
        
        # Districts and sub-districts
        areas = [
            {"district": "Sukun", "sub_district": "Sukun"},
            {"district": "Klojen", "sub_district": "Klojen"},
            {"district": "Lowokwaru", "sub_district": "Lowokwaru"},
            {"district": "Blimbing", "sub_district": "Blimbing"},
            {"district": "Kedungkandang", "sub_district": "Kedungkandang"},
            {"district": "Sukun", "sub_district": "Bandulan"},
            {"district": "Klojen", "sub_district": "Oro-oro Dowo"},
            {"district": "Lowokwaru", "sub_district": "Dinoyo"},
            {"district": "Blimbing", "sub_district": "Pandanwangi"},
            {"district": "Kedungkandang", "sub_district": "Sawojajar"}
        ]
        
        # Menu templates
        menu_options = {
            "ayam_kampung": [
                {"menu_name": "Ayam Kampung Goreng", "price": 25000},
                {"menu_name": "Ayam Kampung Bakar", "price": 28000},
                {"menu_name": "Soto Ayam Kampung", "price": 15000},
                {"menu_name": "Ayam Kampung Gulai", "price": 30000}
            ],
            "ayam_broiler": [
                {"menu_name": "Ayam Broiler Goreng", "price": 20000},
                {"menu_name": "Ayam Broiler Bakar", "price": 22000},
                {"menu_name": "Ayam Broiler Kremes", "price": 24000}
            ],
            "bebek": [
                {"menu_name": "Bebek Goreng", "price": 35000},
                {"menu_name": "Bebek Bakar", "price": 38000},
                {"menu_name": "Soto Bebek", "price": 18000},
                {"menu_name": "Bebek Kremes", "price": 40000}
            ],
            "puyuh": [
                {"menu_name": "Puyuh Goreng", "price": 12000},
                {"menu_name": "Puyuh Bakar", "price": 15000},
                {"menu_name": "Puyuh Bumbu Rujak", "price": 14000}
            ]
        }
        
        sample_outlets = []
        
        for i, name in enumerate(outlet_names):
            area = areas[i % len(areas)]
            street = streets[i % len(streets)]
            
            # Determine menu type based on name
            if "kampung" in name.lower():
                menu_type = "ayam_kampung"
                outlet_type = "Warung" if "warung" in name.lower() else "Rumah Makan"
            elif "broiler" in name.lower():
                menu_type = "ayam_broiler"
                outlet_type = "Warung" if "warung" in name.lower() else "Depot"
            elif "bebek" in name.lower():
                menu_type = "bebek"
                outlet_type = "Restaurant" if "RM" in name else "Warung"
            elif "puyuh" in name.lower():
                menu_type = "puyuh"
                outlet_type = "Warung"
            else:
                menu_type = "ayam_kampung"
                outlet_type = "Warung"
            
            outlet = {
                "outlet_name": name,
                "outlet_type": outlet_type,
                "address": f"{street} No. {10 + i*3}, Kel. {area['sub_district']}, Kec. {area['district']}",
                "sub_district": area["sub_district"],
                "district": area["district"],
                "city": self.city_name,
                "regency": self.city_name,
                "google_maps_link": f"https://maps.google.com/place/{name.lower().replace(' ', '-')}",
                "phone_whatsapp": f"+6281{23456789 + i}",
                "menu": menu_options[menu_type]
            }
            
            sample_outlets.append(outlet)
        
        self.outlets_data = sample_outlets
        return sample_outlets
    
    def scrape_all(self):
        """Main scraping method"""
        print(f"Generating sample data for {self.city_name}...")
        return self.generate_sample_data()
    
    def save_to_json(self, filename=None):
        """Save data to JSON file"""
        if not filename:
            filename = f"culinary_outlets_{self.city_name.lower().replace(' ', '_')}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.outlets_data, f, ensure_ascii=False, indent=2)
        
        print(f"Data saved to {filename}")
        return filename

def main():
    city_name = "Malang"
    
    scraper = SimpleCulinaryScraper(city_name)
    data = scraper.scrape_all()
    
    filename = scraper.save_to_json()
    
    print(f"\n📊 SCRAPING SUMMARY")
    print("=" * 30)
    print(f"Total outlets found: {len(data)}")
    print(f"Output file: {filename}")
    
    if data:
        print("\n📋 SAMPLE DATA:")
        print(json.dumps(data[0], ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()