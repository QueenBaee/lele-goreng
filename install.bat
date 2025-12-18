@echo off
echo Installing dependencies...

.venv\Scripts\python.exe -m pip install requests
.venv\Scripts\python.exe -m pip install beautifulsoup4
.venv\Scripts\python.exe -m pip install lxml
.venv\Scripts\python.exe -m pip install selenium
.venv\Scripts\python.exe -m pip install webdriver-manager

echo Installation complete!
pause