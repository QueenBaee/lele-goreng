@echo off
echo Installing CSV scraper dependencies...
.venv\Scripts\python.exe -m pip install requests beautifulsoup4 selenium webdriver-manager lxml

echo.
echo Running CSV scraper for Malang...
.venv\Scripts\python.exe run_csv_scraper.py --city "Malang" --workers 2

pause