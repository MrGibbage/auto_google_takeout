# Thanks

This project is a follow on from the work done by @magnumnighthawk.
https://github.com/magnumnighthawk/google_takeout_automation

I had a few changes that I needed for my particular setup, but without a doubt I could not have done this without that project. Thanks!

# Google Takeout Automation

This project automates the process of downloading, extracting, and organizing Google Takeout data using Selenium and Python. It supports multiple browsers (Edge and Chrome) and allows users to configure the process through environment variables.

## Features

- Automates the download of Google Takeout data.
- Extracts the downloaded ZIP files.
- Converts JSON metadata to EXIF data for images.
- Organizes the extracted contents into a specified directory.
- Local-only: runs on your machine, uses your browser session, and does not send data anywhere except to Google’s own pages.

## Prerequisites

- Python 3.x
- WebDriver for your browser (Edge or Chrome)
- [ExifTool](https://exiftool.org/) for metadata conversion

## Installation

1. Clone the repository:
    ```bash
    git clone https://github.com/yourusername/google-takeout-automation.git
    cd google-takeout-automation
    ```

2. Create and activate a virtual environment:
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows use `.venv\Scripts\activate`
    ```

3. Install the required dependencies:
    ```bash
    pip install -r requirements.txt
    ```

5. (Optional) Enable Dependabot or similar tooling to keep Selenium and other deps up to date.

4. Copy the `.env.example` file to `.env` and update the variables as needed:
    ```bash
    cp .env.example .env
    ```

## Configuration

Edit the `.env` file to configure the paths and options for the scripts:

```dotenv
# WebDriver configuration
WEBDRIVER_PATH=path/to/your/webdriver
DOWNLOAD_FOLDER=/path/to/your/download/folder
BROWSER_TYPE=edge  # Change to 'chrome' for using Chrome browser

# Optional: resume downloads starting at a given serial (1-based)
START_NUMBER=1
BROWSER_TYPE=edge  # Change to 'chrome' for using Chrome browser

# Move and extract Takeout configuration
DESTINATION_DIR=/path/to/your/destination/folder
EXTRACTION_DIR is automatically set to DESTINATION_DIR/contents
CLEAN_EXTRACTION=yes  # Clean the extraction staging folder after processing
EXIFTOOL_PATH=       # Optional: set if exiftool is not on PATH
RUN_EXTRACTION=yes
RUN_METADATA_CONVERSION=yes
RUN_ORGANIZATION=yes
```

## Usage

### Download Google Takeout Data

1. Run the `download_takeout_edge.py` script to start the download process:
    ```bash
    python download_takeout_edge.py
    ```

2. Follow the prompts to log in to your Google account and select the Takeout export to download.

- Safety and privacy: the downloader opens a visible browser window; nothing runs headless. It navigates only to `takeout.google.com` and `accounts.google.com`. Credentials stay within the browser; the script does not capture or transmit them.
- Resuming: set `START_NUMBER` in `.env` to skip already-downloaded serials if you need to restart.

### Extract and Organize Takeout Data

1. Run the `move_and_extract_takeout.py` script to extract and organize the downloaded data:
    ```bash
    python move_and_extract_takeout.py
    ```

2. The script will prompt you to run specific stages (extraction, metadata conversion, organization). You can configure these stages in the `.env` file.

- Staging vs final output: archives are extracted to `DESTINATION_DIR/contents` (the staging folder) and then organized into `DESTINATION_DIR`. If `CLEAN_EXTRACTION` is `yes` (default), the staging folder is cleared at the end to save space.
- Metadata conversion: requires `exiftool` on PATH or `EXIFTOOL_PATH` set. If it isn’t found, the script skips metadata conversion and continues.

### Privacy & Safety

- Local execution only: scripts run on your machine. No telemetry, no calls to third-party endpoints.
- Network scope: browser automation only visits `takeout.google.com` and `accounts.google.com` during login and download.
- Credentials: handled entirely by your browser session; the scripts do not read, log, or transmit passwords or tokens.
- Files written: ZIPs from Takeout are saved to `DOWNLOAD_FOLDER`; extracted contents go to `DESTINATION_DIR`/`contents`. No other write targets are used.
- Transparency: code is small and readable; dependencies are listed in `requirements.txt`. Inspect the scripts or search for outbound network calls if you want to verify behavior.
- Updates: keep dependencies current (e.g., via Dependabot) to pick up security fixes for Selenium and friends.

## License

This project is licensed under the MIT License. See the [LICENSE](./LICENSE) file for details.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any improvements or bug fixes.

## Acknowledgements

- [Selenium](https://www.selenium.dev/)
- [ExifTool](https://exiftool.org/)
- [dotenv](https://github.com/theskumar/python-dotenv)