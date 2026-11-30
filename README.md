# AEGIS 2.0 – Web-based System Monitoring Prototype

AEGIS 2.0 is a local web dashboard. Python and psutil collect readings from the computer running the app. Flask provides the local web server and API. HTML, CSS and JavaScript render the dashboard, Chart.js draws the resource graph, and SQLite stores readings and alerts.

## Requirements
- Windows 10/11
- Python 3.10 or newer
- Internet connection on first run (to install Python packages and load Chart.js/fonts from their CDNs)

## Run on Windows
1. Extract the ZIP file into a folder such as `D:\AEGIS_2_0`.
2. Double-click `start_aegis.bat`.
3. Wait for Flask to start. The terminal should show a local address.
4. Open your browser and visit **http://127.0.0.1:5000**.
5. Keep the terminal window open while using the dashboard. Close it to stop AEGIS.

The first launch creates a `venv` folder and installs the dependencies. It also creates `aegis.db` automatically.

## Features
- Live CPU, RAM and system-drive disk usage.
- Recent network send/receive rates in KB/s.
- Cumulative network data totals in MB since device startup.
- Recent resource utilization chart.
- Configurable CPU/RAM/disk warning thresholds.
- SQLite storage for monitoring readings and alert events.
- Responsive dark dashboard layout.

## Important technical notes
- This prototype monitors the **local computer running the Python server**. It is not yet a remote/cloud-server monitoring platform.
- It detects threshold crossings and displays warnings. It does not automatically fix problems or guarantee prevention of crashes.
- Network rates are calculated from the change in cumulative network byte counters between readings. Totals are cumulative since the device started.
- Chart.js and web fonts are loaded from online CDNs, so those visual assets require internet access. The core Flask server runs locally.
- The Flask server binds to `127.0.0.1` only and is intended for local demonstration, not public internet deployment.
- The app is a student prototype, not a production monitoring/security product.

## Project structure
```text
AEGIS_2_0/
├── app.py
├── monitor.py
├── database.py
├── requirements.txt
├── start_aegis.bat
├── aegis.db             # created automatically on first run
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── app.js
```

## Troubleshooting
- If `py` is not recognized, install Python from python.org and enable the option to add Python to PATH.
- If port 5000 is already in use, close the other app using it or change `port=5000` in `app.py` and open the matching local address.
- If the chart is blank, check your internet connection because Chart.js is loaded from a CDN.
- If Windows asks whether Python may access the network, allow it for private networks if you want to use the local dashboard.
