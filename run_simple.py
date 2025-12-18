#!/usr/bin/env python3
import argparse
import json
from simple_scraper import SimpleCulinaryScraper

def main():
    parser = argparse.ArgumentParser(description='Generate culinary outlets sample data')
    parser.add_argument('--city', required=True, help='City name (e.g., "Malang", "Surabaya")')
    parser.add_argument('--output', help='Output JSON filename')
    
    args = parser.parse_args()
    
    print(f"🍽️  Generating sample data for {args.city}")
    print("=" * 50)
    
    scraper = SimpleCulinaryScraper(args.city)
    
    try:
        data = scraper.scrape_all()
        
        output_file = args.output or f"culinary_outlets_{args.city.lower().replace(' ', '_')}.json"
        scraper.save_to_json(output_file)
        
        print("\n📊 SCRAPING SUMMARY")
        print("=" * 30)
        print(f"Total outlets found: {len(data)}")
        print(f"Output file: {output_file}")
        
        if data:
            print("\n📋 SAMPLE DATA:")
            print(json.dumps(data[0], ensure_ascii=False, indent=2))
            
        print(f"\n✅ Data generation completed!")
        print(f"📁 Data saved to: {output_file}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())