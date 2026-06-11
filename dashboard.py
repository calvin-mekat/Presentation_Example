import sys
import threading
import webbrowser
from datetime import date
from pathlib import Path

import pandas as pd
from flask import Flask, render_template

# ---------------------------------------------------------------------------
# Data Loading
# ---------------------------------------------------------------------------

EXCEL_PATH = Path(__file__).parent / 'team-data.xlsx'

if not EXCEL_PATH.exists():
    print(f"ERROR: Data file not found: {EXCEL_PATH}")
    print("Please ensure 'team-data.xlsx' is in the project root directory.")
    sys.exit(1)

try:
    df = pd.read_excel(EXCEL_PATH, engine='openpyxl')
except Exception as e:
    print(f"ERROR: Failed to read '{EXCEL_PATH}': {e}")
    sys.exit(1)

# ---------------------------------------------------------------------------
# Data Transformations
# ---------------------------------------------------------------------------


def calculate_tenure(hire_date):
    """Calculate tenure in years from hire date. Clamp future dates to 0."""
    if hire_date is None or pd.isna(hire_date):
        return 0.0
    if hasattr(hire_date, 'date'):
        hire = hire_date.date()
    else:
        hire = hire_date
    delta = date.today() - hire
    return max(0.0, round(delta.days / 365.25, 1))


def tenure_bucket(years):
    """Assign tenure to a display bucket."""
    if years < 1:
        return '<1 year'
    elif years < 2:
        return '1-2 years'
    elif years < 4:
        return '2-4 years'
    else:
        return '4+ years'


def parse_skills(skills_str):
    """Split comma-separated skills, strip whitespace, handle empty/null."""
    if not skills_str or (isinstance(skills_str, float) and pd.isna(skills_str)):
        return []
    return [s.strip() for s in str(skills_str).split(',') if s.strip()]


def salary_to_band(value):
    """Map numeric salary (K) to categorical band. Never expose boundaries to frontend."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return 'Unknown'
    if value <= 86:
        return 'Band 1'
    elif value <= 96:
        return 'Band 2'
    elif value <= 106:
        return 'Band 3'
    elif value <= 116:
        return 'Band 4'
    else:
        return 'Band 5'


# Apply transformations
df['name'] = df['First Name'] + ' ' + df['Last Name']
df['tenure_years'] = df['Hire Date'].apply(calculate_tenure)
df['tenure_bucket'] = df['tenure_years'].apply(tenure_bucket)
df['skills_list'] = df['Skills'].apply(parse_skills)
df['salary_band'] = df['Salary Band (K)'].apply(salary_to_band)

# ---------------------------------------------------------------------------
# Frontend Data Serialization
# ---------------------------------------------------------------------------


def prepare_frontend_data(dataframe):
    """Serialize dashboard-safe fields for JS embedding.

    Excludes: Employee ID, Email, Performance Rating, raw Salary Band (K),
    Satisfaction Score, Notes, Current Project(s).
    """
    safe_fields = [
        'name', 'Department', 'Role', 'Location', 'Country',
        'tenure_years', 'tenure_bucket', 'Status', 'skills_list',
        'salary_band', 'Reports To'
    ]
    return dataframe[safe_fields].rename(columns={
        'Department': 'department',
        'Role': 'role',
        'Location': 'location',
        'Country': 'country',
        'Status': 'status',
        'Reports To': 'reports_to'
    }).to_dict(orient='records')


# ---------------------------------------------------------------------------
# Flask Application
# ---------------------------------------------------------------------------

app = Flask(__name__)


@app.route('/')
def index():
    team_data = prepare_frontend_data(df)
    departments = sorted(df['Department'].dropna().unique().tolist())
    locations = sorted(df['Location'].dropna().unique().tolist())
    return render_template(
        'dashboard.html',
        team_data=team_data,
        departments=departments,
        locations=locations,
    )


if __name__ == '__main__':
    threading.Timer(1.25, webbrowser.open, args=['http://127.0.0.1:5000']).start()
    app.run(port=5000, debug=False)
