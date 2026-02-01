# Copyright (c) 2025 Karthick Ramakrishnan
# This file is part of Google Takeout Automation and is licensed under the MIT License.
# See the LICENSE file in the project root for more information.
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.support.ui import WebDriverWait
import time
import os
import re
import subprocess
import winsound
import selenium
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Path to your WebDriver
WEBDRIVER_PATH = os.getenv("WEBDRIVER_PATH")

# Folder to save downloads
DOWNLOAD_FOLDER = os.getenv("DOWNLOAD_FOLDER")

# Optional starting serial (1-based) to resume downloads
START_NUMBER = int(os.getenv("START_NUMBER", "1"))

if not WEBDRIVER_PATH:
    raise ValueError("WEBDRIVER_PATH is not set. Please configure it in your .env file.")

if not DOWNLOAD_FOLDER:
    raise ValueError("DOWNLOAD_FOLDER is not set. Please configure it in your .env file.")

os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# Browser type
BROWSER_TYPE = os.getenv("BROWSER_TYPE", "edge").lower()

# Configure browser options
if BROWSER_TYPE == "edge":
    options = webdriver.EdgeOptions()
    service = EdgeService(WEBDRIVER_PATH)
elif BROWSER_TYPE == "chrome":
    options = webdriver.ChromeOptions()
    service = ChromeService(WEBDRIVER_PATH)
else:
    raise ValueError("Unsupported browser type. Please use 'edge' or 'chrome'.")

prefs = {"download.default_directory": DOWNLOAD_FOLDER}
options.add_experimental_option("prefs", prefs)
options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
)
options.add_argument("--disable-blink-features=AutomationControlled")

# Set up the Selenium WebDriver
if BROWSER_TYPE == "edge":
    driver = webdriver.Edge(service=service, options=options)
elif BROWSER_TYPE == "chrome":
    driver = webdriver.Chrome(service=service, options=options)

def wait_for_downloads(download_folder):
    while any(filename.endswith('.crdownload') for filename in os.listdir(download_folder)):
        time.sleep(1)

def get_downloaded_serials(download_folder):
    serials = set()
    for filename in os.listdir(download_folder):
        match = re.search(r'takeout-\d{8}T\d{6}Z-(\d{3})\.zip', filename)
        if match:
            serials.add(match.group(1))
    return serials

def wait_for_reauthentication():
    print("Reauthentication required. Complete login in the browser tab; waiting up to 5 minutes...")
    start_time = time.time()
    spoke = False
    while time.time() - start_time < 300:  # 5 minutes
        # Beep every 15 seconds to get attention
        elapsed = time.time() - start_time
        if int(elapsed) % 15 == 0:
            try:
                winsound.Beep(1000, 400)
            except Exception:
                pass
            if not spoke:
                # One-time spoken prompt via PowerShell TTS to avoid spamming
                try:
                    subprocess.run(
                        [
                            "powershell",
                            "-Command",
                            "Add-Type -AssemblyName System.Speech; "
                            "(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('Please reauthenticate Google Takeout.');"
                        ],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=10,
                    )
                except Exception:
                    pass
                spoke = True
        time.sleep(1)
        if "accounts.google.com" not in driver.current_url:
            return True
    return False

def wait_for_stale_element_retry():
    for attempt in range(3):
        print(f"Stale element reference exception caught. Retrying... Attempt {attempt + 1} of 3.")
        time.sleep(60)  # Wait for 1 minute
        if "takeout.google.com/settings/takeout/downloads" in driver.current_url:
            return True
    return False

try:
    # Open the Google Takeout downloads page
    driver.get("https://takeout.google.com/settings/takeout/downloads")
    input("Log in to your Google account, expand the export, and wait until you see the individual download links. Then press Enter to continue...")

    # Keep track of the main downloads tab
    main_window = driver.current_window_handle

    # Get already downloaded serials
    downloaded_serials = get_downloaded_serials(DOWNLOAD_FOLDER)

    # Function to download files
    def download_files():
        while True:
            # Try to wait for download links to appear after the user expands the export
            try:
                WebDriverWait(driver, 10).until(
                    lambda d: len(
                        d.find_elements(
                            By.CSS_SELECTOR,
                            "a[href*='takeout'][href*='download'], a[href*='takeout/download'], a[href*='/download?']"
                        )
                    )
                )
            except Exception:
                print("No download links detected yet. Make sure the export is expanded and links are visible.")

            download_elements = driver.find_elements(
                By.CSS_SELECTOR,
                "a[href*='takeout'][href*='download'], a[href*='takeout/download'], a[href*='/download?']"
            )
            # Copy hrefs up-front to avoid stale references after navigation
            raw_urls = [el.get_attribute("href") for el in download_elements]

            # Filter URLs based on START_NUMBER and already-downloaded serials so we don't spin forever
            download_urls = []
            for url in raw_urls:
                serial_match = re.search(r'i=(\d+)', url)
                serial = str(int(serial_match.group(1)) + 1).zfill(3) if serial_match else None
                if serial:
                    serial_int = int(serial)
                    if serial_int < START_NUMBER:
                        continue
                    if serial in downloaded_serials:
                        continue
                download_urls.append(url)

            print(f"Found {len(download_urls)} files to download.")

            if not download_urls:
                break

            for download_url in download_urls:
                try:
                    # Get the serial from the download URL (if applicable)
                    serial_match = re.search(r'i=(\d+)', download_url)
                    serial = str(int(serial_match.group(1)) + 1).zfill(3) if serial_match else None

                    if serial:
                        serial_int = int(serial)
                        if serial_int < START_NUMBER:
                            print(f"File with serial {serial} below START_NUMBER {START_NUMBER}, skipping...")
                            continue
                        if serial in downloaded_serials:
                            print(f"File with serial {serial} already downloaded locally, skipping...")
                            continue
                    else:
                        print("Warning: could not parse serial from URL; proceeding with download.")

                    print(f"Downloading file: {download_url}")

                    # Open download in a new tab to avoid losing the downloads page
                    driver.execute_script("window.open(arguments[0], '_blank');", download_url)
                    driver.switch_to.window(driver.window_handles[-1])

                    time.sleep(7)  # Allow time for download to begin

                    # Check if reauthentication is required
                    if "accounts.google.com" in driver.current_url:
                        if not wait_for_reauthentication():
                            print("Failed to reauthenticate. Exiting...")
                            return
                        # Give the download a moment to resume after auth
                        time.sleep(5)

                    wait_for_downloads(DOWNLOAD_FOLDER)

                    # Update the downloaded serials set
                    if serial:
                        downloaded_serials.add(serial)

                    # Close download tab and return to main downloads tab
                    driver.close()
                    driver.switch_to.window(main_window)
                    # Small wait to allow page to render before next loop
                    time.sleep(3)

                except selenium.common.exceptions.StaleElementReferenceException:
                    print("Stale element reference exception caught. Refetching links on next loop.")
                    break  # Break to outer loop to refetch links

            # Final check to ensure all downloads are complete
            wait_for_downloads(DOWNLOAD_FOLDER)

    # Download files
    download_files()

    print("Downloads finished. Check your download folder.")

finally:
    driver.quit()
