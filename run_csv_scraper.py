#!/usr/bin/env python3
"""
CSV Culinary Scraper Runner
Usage: python run_csv_scraper.py --city "Malang" --workers 3
"""

import argparse
import csv
from csv_culinary_scraper import CSVCulinaryScraper

def main():
    parser = argparse.ArgumentParser(description='CSV Culinary Outlet Scraper')
    parser.add_argument('--city', required=True, help='City name (e.g., "Malang", "Surabaya")')
    parser.add_argument('--output', help='Output CSV filename')
    parser.add_argument('--workers', type=int, default=2, help='Number of parallel workers (default: 2)')
    parser.add_argument('--subdistricts', nargs='+', help='Custom subdistricts list')
    
    args = parser.parse_args()
    
    print(f"🚀 CSV CULINARY SCRAPER")
    print("=" * 60)
    print(f"Target City: {args.city}")
    print(f"Parallel Workers: {args.workers}")
    print(f"Keywords: ayam, bebek, puyuh, dara, kalkun, unggas")
    print("=" * 60)
    
    # Initialize scraper
    scraper = CSVCulinaryScraper(args.city, max_workers=args.workers)
    
    # Override subdistricts if provided
    if args.subdistricts:
        scraper.subdistricts = args.subdistricts
        print(f"Using custom subdistricts: {args.subdistricts}")
    
    try:
        # Run scraping
        results = scraper.scrape_all_parallel()
        
        # Save to CSV
        output_file = args.output or f"culinary_outlets_{args.city.lower().replace(' ', '_')}.csv"
        scraper.save_to_csv(results, output_file)
        
        # Print summary
        print(f"\n📊 SCRAPING SUMMARY")
        print("=" * 40)
        print(f"Total outlets found: {len(results)}")
        print(f"Output CSV file: {output_file}")
        
        # Show sample data
        if results:
            print(f"\n📋 SAMPLE CSV ROW:")
            sample = results[0]
            for key, value in sample.items():
                print(f"{key}: {value}")
            
            # Show CSV preview
            print(f"\n📄 CSV PREVIEW (first 3 rows):")
            with open(output_file, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for i, row in enumerate(reader):
                    if i < 4:  # Header + 3 rows
                        print(','.join(row[:3]) + '...')  # Show first 3 columns
        
        print(f"\n✅ SUCCESS! Data saved to: {output_file}")
        
    except Exception as e:
        print(f"❌ Error during scraping: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())