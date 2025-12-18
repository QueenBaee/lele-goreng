#!/usr/bin/env python3
"""
Culinary Outlet Scraper Runner
Usage: python run_scraper.py --city "Malang"
"""

import argparse
import json
from culinary_scraper import CulinaryScraper

def main():
    parser = argparse.ArgumentParser(description='Scrape culinary outlets data')
    parser.add_argument('--city', required=True, help='City name to scrape (e.g., "Malang", "Surabaya")')
    parser.add_argument('--output', help='Output JSON filename')
    
    args = parser.parse_args()
    
    print(f"🍽️  Starting culinary outlet scraping for {args.city}")
    print("=" * 50)
    
    # Initialize scraper
    scraper = CulinaryScraper(args.city)
    
    try:
        # Run scraping
        data = scraper.scrape_all()
        
        # Save results
        output_file = args.output or f"culinary_outlets_{args.city.lower().replace(' ', '_')}.json"
        scraper.save_to_json(output_file)
        
        # Print summary
        print("\n📊 SCRAPING SUMMARY")
        print("=" * 30)
        print(f"Total outlets found: {len(data)}")
        print(f"Output file: {output_file}")
        
        # Show sample data
        if data:
            print("\n📋 SAMPLE DATA:")
            print(json.dumps(data[0], ensure_ascii=False, indent=2))
            
        print(f"\n✅ Scraping completed successfully!")
        print(f"📁 Data saved to: {output_file}")
        
    except Exception as e:
        print(f"❌ Error during scraping: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())