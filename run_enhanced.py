#!/usr/bin/env python3
import argparse
import json
from enhanced_scraper import EnhancedCulinaryScraper

def main():
    parser = argparse.ArgumentParser(description='Enhanced culinary outlet scraper')
    parser.add_argument('--city', required=True, help='City name (e.g., "Malang", "Surabaya")')
    parser.add_argument('--output', help='Output JSON filename')
    
    args = parser.parse_args()
    
    print(f"🚀 ENHANCED CULINARY SCRAPER")
    print("=" * 50)
    print(f"Target City: {args.city}")
    print("Features: Infinite scroll, robust selectors, retry logic")
    print("=" * 50)
    
    scraper = EnhancedCulinaryScraper(args.city)
    
    try:
        data = scraper.scrape_all()
        
        output_file = args.output or f"enhanced_culinary_outlets_{args.city.lower().replace(' ', '_')}.json"
        scraper.save_to_json(output_file)
        
        print(f"\n🎉 SUCCESS!")
        print(f"📊 Total outlets found: {len(data)}")
        print(f"📁 Saved to: {output_file}")
        
        if data:
            print(f"\n📋 FIRST RESULT:")
            print(json.dumps(data[0], ensure_ascii=False, indent=2))
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())