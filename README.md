# URL Shortener with Click Analytics

A lightweight full-stack URL shortener built with **Python (Flask)** and **SQLite** that generates short links, prevents duplicate entries, tracks click counts, and uses database indexing for fast lookups.

## Features
- Shortens long URLs into unique 6-character codes.
- Prevents duplicate entries (returns existing short code for the same URL).
- Tracks real-time click analytics in SQLite (`urls.db`).
- Indexed `short_code` column (`idx_short_code`) for faster redirects.

## Tech Stack
- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript

## How to Run Locally
1. Clone this repository:
   ```bash
   git clone [https://github.com/YOUR_USERNAME/url-shortener-flask.git](https://github.com/YOUR_USERNAME/url-shortener-flask.git)