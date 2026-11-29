# CRASHTEST_AI — Flask edition

## Run locally (Windows)
1. Extract this ZIP.
2. Open the extracted folder in VS Code.
3. Open Terminal and run:

```bash
py -3.11 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

4. Open http://127.0.0.1:5000

## Demo login
- Username: `demo`
- Password: `crashtest`

## User flow
Login → Business idea → Investment → Pricing & demand → Monthly costs → Forecast settings → Review → Generate analysis → Dashboard.

## Notes
- The Monte Carlo engine preserves the assumptions and core calculations from the supplied Streamlit app.
- Dashboard sections: Overview, Business Analysis, Simulation, Risk Analysis, What-if Analysis, Break-even Planner, Reports.
- The demo login is intentionally hard-coded for local demonstration. It is NOT production authentication. Before public deployment, use a strong secret key, hashed passwords, CSRF protection, database-backed users, HTTPS, and server-side storage for large simulation results.
- This model uses illustrative category COGS rates and simplified demand/cost assumptions. It is a decision-support demo, not a guaranteed prediction.
