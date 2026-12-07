# NBA Player Performance Analytics — Frontend

A simple Streamlit dashboard for exploring historical NBA player statistics.

## Features

- Season overview
- Player leaderboard
- Player comparison
- Career trends
- Invalid input and connection error handling

## Backend

The frontend sends CSV files and analysis parameters to the FastAPI backend through `POST /predict`.

All statistical calculations are performed by the backend. The frontend only displays the returned results.

Backend repository:
https://github.com/Yusung215/3R-package

Backend Docker image:
`yusung215/package_3r:0.2.0`

## Input Data

Upload a CSV file containing the following required columns:

- `player_name`
- `team_abbreviation`
- `season`
- `age`
- `gp`
- `pts`
- `reb`
- `ast`
- `ts_pct`

Each row represents a player-season record. The true shooting percentage is represented as a decimal ratio.

## Local Installation

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Start the backend before running the frontend.

## Run Streamlit

```bash
export BACKEND_URL=http://127.0.0.1:8000
streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Open http://127.0.0.1:8501 in your browser.

## Docker Build

```bash
docker build -t nba-frontend:dev .
```

For the complete containerized system, use Docker Compose in the backend repository.

## Configuration

The backend address is configured through the `BACKEND_URL` environment variable.

## Limitations

- Analysis is limited to the records in the uploaded dataset.
- Player names may be ambiguous because the dataset does not provide unique player IDs.
- Leaderboard filters are configurable and do not represent official NBA qualification rules.
- Season averages are unweighted averages across player records.