# Indonesian Culinary Outlet Scraper

A comprehensive web scraping solution to collect structured data about culinary outlets in Indonesian cities that serve specific menu items (Ayam Kampung, Ayam Broiler, Bebek, Puyuh).

## Features

- **Multi-source scraping**: Google Maps, CariKuliner Indonesia
- **Structured data output**: JSON format ready for database import
- **Duplicate removal**: Automatic deduplication based on name and address
- **Address parsing**: Extracts sub-district, district, and regency information
- **Phone standardization**: Converts phone numbers to standard Indonesian format
- **Menu item matching**: Focuses on target menu categories

## Installation

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Setup Chrome WebDriver:**
```bash
python setup_chrome.py
```

## Usage

### Basic Usage
```bash
python run_scraper.py --city "Malang"
```

### Custom Output File
```bash
python run_scraper.py --city "Surabaya" --output "surabaya_outlets.json"
```

### Programmatic Usage
```python
from culinary_scraper import CulinaryScraper

# Initialize scraper
scraper = CulinaryScraper("Malang")

# Run scraping
data = scraper.scrape_all()

# Save to JSON
scraper.save_to_json("malang_outlets.json")
```

## Output Format

The scraper generates JSON data with the following structure:

```json
[
  {
    "outlet_name": "Warung Ayam Kampung Bu Sari",
    "outlet_type": "Warung",
    "address": "Jl. Veteran No. 123, Kel. Penanggungan, Kec. Klojen",
    "sub_district": "Penanggungan",
    "district": "Klojen",
    "city": "Malang",
    "regency": "Malang",
    "google_maps_link": "https://maps.google.com/...",
    "phone_whatsapp": "+62812345678",
    "menu": [
      {
        "menu_name": "Ayam Kampung Goreng",
        "price": 25000
      },
      {
        "menu_name": "Ayam Kampung Bakar",
        "price": 28000
      }
    ]
  }
]
```

## Target Menu Categories

- **Ayam Kampung** (Free-range Chicken)
- **Ayam Broiler** (Broiler Chicken)  
- **Bebek** (Duck)
- **Puyuh** (Quail)

## Data Sources

1. **Google Maps**: Primary source for outlet locations and basic information
2. **CariKuliner Indonesia**: Additional outlet discovery and menu information
3. **GoFood/GrabFood**: (Requires API access - placeholder implementation)

## Configuration

### Supported Cities
The scraper works with any Indonesian city name. Examples:
- Malang
- Surabaya
- Jakarta
- Bandung
- Yogyakarta

### Customization
Edit `culinary_scraper.py` to modify:
- Target keywords
- Menu item templates
- Address parsing logic
- Phone number formatting

## Troubleshooting

### Chrome WebDriver Issues
```bash
# Reinstall webdriver-manager
pip install --upgrade selenium webdriver-manager

# Run setup again
python setup_chrome.py
```

### Rate Limiting
The scraper includes delays to avoid rate limiting. If you encounter issues:
- Increase sleep times in the scraper
- Use VPN or proxy rotation
- Reduce the number of search queries

### Memory Issues
For large cities, consider:
- Running scraper in batches
- Limiting results per query
- Using headless Chrome mode

## Legal Considerations

- Respect robots.txt files
- Follow website terms of service
- Implement appropriate delays between requests
- Consider using official APIs when available

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with different cities
5. Submit a pull request

## License

This project is for educational and research purposes. Please ensure compliance with website terms of service and local regulations when scraping data.