# Netflix Content Dashboard

Netflix Content Dashboard is an interactive data visualization web application built with Python, Dash, and Plotly that explores trends, catalog composition, content durations, and global production footprints across the Netflix library (`netflix_titles.csv`).

## Features

- **Interactive Sidebar Filters**: Dynamically filter the entire dashboard by **Release Year**, **Content Type** (`All`, `Movie`, `TV Show`), and **Genre**, powered by client-side `dcc.Store` state caching so all five visualizations update simultaneously without redundant disk reads.
- **Automated Data Cleaning & Feature Engineering**:
  - Parses `date_added` strings (`latin1` encoding) into datetime objects and extracts `year_added` and `release_year`.
  - Separates movie runtimes (`duration_min` in minutes) from series lengths (`duration_seasons` in seasons) using regex extraction, unified into a `duration_value` metric.
  - Normalizes multi-country entries to primary production countries and explodes comma-separated `listed_in` tags for accurate genre aggregation.
- **Five Coordinated Visualizations (Netflix Brand Palette)**:
  - **The Top 10 Genres**: Bar chart ranking the most frequent content categories in the selected slice.
  - **Movies vs TV Shows**: Donut chart illustrating the ratio of films to series.
  - **The Content Added Over Time**: Multi-series line chart tracking annual catalog additions by content type from 2000 to 2025, with graceful empty-state handling.
  - **Content Length Trends**: Interactive scatter plot mapping release years against duration (minutes or seasons) with custom title-and-runtime hover tooltips and dynamic Y-axis labeling.
  - **Content Production by Country**: World choropleth map visualizing geographic content distribution by primary production country.

## Tech Stack

- **Web Framework**: Dash (`dash`, `dcc`, `html`, reactive callbacks)
- **Data Processing**: Pandas (`pandas`)
- **Visualization**: Plotly Express (`plotly.express`)
- **Deployment Ready**: Exposes `server = app.server` for WSGI servers (e.g., Gunicorn on Render, Railway, or Heroku)

## Project Structure

├── app.py                  # Main Dash application, data pipeline, layout, and callbacks
├── netflix_titles.csv      # Netflix catalog dataset (titles, cast, country, release year, duration, genres)
└── requirements.txt        # Python dependencies (dash, pandas, plotly)
Getting Started
Install dependencies

Bash
pip install dash pandas plotly
(Or pip install -r requirements.txt if using a requirements file.)

Verify dataset placement
Ensure netflix_titles.csv is located in the root directory alongside your main script.

Run the development server

Bash
python app.py
Open your browser and navigate to http://127.0.0.1:8050/.


