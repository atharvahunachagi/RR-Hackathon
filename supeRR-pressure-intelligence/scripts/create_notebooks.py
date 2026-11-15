"""Generate Jupyter Notebooks for SupeRR Pressure Intelligence."""
import sys
from pathlib import Path
import nbformat as nbf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"


def create_01_data_audit_notebook():
    nb = nbf.v4.new_notebook()
    cells = []

    # Markdown Title
    cells.append(nbf.v4.new_markdown_cell("""# SupeRR Pressure Intelligence — 01: Data Discovery & Audit
**Rajasthan Royals SupeRR Selector Season 2 Hackathon | Phase 1**

This notebook performs a complete statistical and structural data audit across all supplied datasets:
1. Complete Dataset Inventory & Magic Byte Inspection
2. Schema & Data Type Verification
3. Missing Value & Null Percentage Auditing (including literal `'None'` string handling)
4. Duplicate Record Analysis (Match-level, Squad-level, Delivery-level)
5. 10 Core Relational Integrity Validations
6. Identity Collision Disambiguation (e.g. Abdul Samad, Rashid Khan)"""))

    # Imports & Setup
    cells.append(nbf.v4.new_code_cell("""import sys
from pathlib import Path
import duckdb
import pandas as pd
import numpy as np

# Set project root
PROJECT_ROOT = Path.cwd().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.loader import get_duckdb_connection, load_raw_tables, get_standardized_ball_by_ball
from src.validation.auditor import DataAuditor

con = get_duckdb_connection()
counts = load_raw_tables(con)
get_standardized_ball_by_ball(con)
auditor = DataAuditor(con)

print("DuckDB initialized with all datasets loaded:")
for tbl, cnt in counts.items():
    print(f"  {tbl:32s}: {cnt:10,d} rows")"""))

    # Inventory Table
    cells.append(nbf.v4.new_markdown_cell("## 1. Complete Dataset Inventory"))
    cells.append(nbf.v4.new_code_cell("""inv_df = auditor.audit_dataset_inventory()
inv_df"""))

    # Null Analysis
    cells.append(nbf.v4.new_markdown_cell("## 2. Table-by-Table Missing Values & Data Types"))
    cells.append(nbf.v4.new_code_cell("""for tbl in ['competitions', 'teams', 'matches', 'playing_eleven', 'competition_team_player_mapping', 'ball_by_ball']:
    print(f"=== Quality Audit: {tbl} ===")
    df = auditor.audit_table_nulls_and_types(tbl)
    display(df)"""))

    # 10 Integrity Checks
    cells.append(nbf.v4.new_markdown_cell("## 3. Automated Execution of 10 Core Integrity Checks"))
    cells.append(nbf.v4.new_code_cell("""checks = auditor.run_10_integrity_checks()
for check_name, details in checks.items():
    print(f"\\n--- {check_name} ---")
    if isinstance(details, dict):
        for k, v in details.items():
            if k != 'records':
                print(f"  {k}: {v}")
    else:
        print(f"  {details}")"""))

    # Disambiguation
    cells.append(nbf.v4.new_markdown_cell("""## 4. Disambiguation of Homonymous Player Identities
Validating distinct human beings who share the same name (e.g., Abdul Samad IND vs PAK; Rashid Khan AFG vs NEP)."""))
    cells.append(nbf.v4.new_code_cell("""con.execute('''
    SELECT 
        m.player_name,
        m.player_id,
        list(DISTINCT m.team_name) as teams,
        list(DISTINCT c.match_format) as formats,
        count(DISTINCT m.comp_id) as comp_count
    FROM competition_team_player_mapping m
    JOIN competitions c ON m.comp_id = c.comp_id
    WHERE m.player_name IN ('Abdul Samad', 'Rashid Khan', 'Basil Hameed', 'Haider Ali')
    GROUP BY m.player_name, m.player_id
    ORDER BY m.player_name, m.player_id
''').df()"""))

    nb.cells = cells
    with open(NOTEBOOKS_DIR / "01_data_audit.ipynb", "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print("Created 01_data_audit.ipynb")


def create_02_exploratory_analysis_notebook():
    nb = nbf.v4.new_notebook()
    cells = []

    # Markdown Title
    cells.append(nbf.v4.new_markdown_cell("""# SupeRR Pressure Intelligence — 02: Exploratory Cricket Analytics
**Rajasthan Royals SupeRR Selector Season 2 Hackathon | Phase 1**

This notebook executes cricket-specific delivery accounting, innings score reconciliation, and baseline exploratory performance analysis across:
1. Delivery Accounting: Wides, No-balls, Byes, Leg-byes, Legal Deliveries
2. Innings Reconstruction & Match Scorecard Reconciliation
3. Batting Baselines: Runs, Balls Faced, Strike Rate, Batting Average, Boundary %, Dot Ball %
4. Bowling Baselines: Overs, Runs Conceded, Wickets, Economy, Strike Rate, Dot %
5. Innings Phase Baselines: Powerplay (1-6), Middle (7-15), Death (16-20)
6. Match Context: Targets, 1st Innings vs Chasing (2nd Innings), Knockout vs League Fixtures"""))

    # Imports
    cells.append(nbf.v4.new_code_cell("""import sys
from pathlib import Path
import duckdb
import pandas as pd
import numpy as np

PROJECT_ROOT = Path.cwd().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.loader import get_duckdb_connection, load_raw_tables, get_standardized_ball_by_ball
from src.cricket.accounting import CricketAccountingEngine
from src.cricket.metrics import CricketMetricsEngine
from src.analytics.exploratory import ExploratoryAnalyticsEngine

con = get_duckdb_connection()
load_raw_tables(con)
get_standardized_ball_by_ball(con)

accounting = CricketAccountingEngine(con)
metrics = CricketMetricsEngine(con)
exploratory = ExploratoryAnalyticsEngine(con)"""))

    # Accounting Verification
    cells.append(nbf.v4.new_markdown_cell("## 1. Innings Reconstruction & Match Result Reconciliation"))
    cells.append(nbf.v4.new_code_cell("""val_df = accounting.validate_innings_against_matches()
print(f"Total completed matches validated: {len(val_df):,}")
val_df[['match_id', 'home_team', 'away_team', 'inn1_runs', 'inn2_runs', 'result']].head(10)"""))

    # Batting Top Performers
    cells.append(nbf.v4.new_markdown_cell("## 2. Batting Exploratory Baseline (Min. 150 Balls Faced)"))
    cells.append(nbf.v4.new_code_cell("""bat_df = metrics.calculate_batting_metrics(min_balls=150)
bat_df.head(15)"""))

    # Bowling Top Performers
    cells.append(nbf.v4.new_markdown_cell("## 3. Bowling Exploratory Baseline (Min. 150 Legal Deliveries)"))
    cells.append(nbf.v4.new_code_cell("""bowl_df = metrics.calculate_bowling_metrics(min_balls=150)
bowl_df.head(15)"""))

    # Phase Breakdown
    cells.append(nbf.v4.new_markdown_cell("## 4. Performance by Innings Phase (Powerplay, Middle, Death)"))
    cells.append(nbf.v4.new_code_cell("""phases = metrics.calculate_phase_split_metrics()
print("=== BATTING PHASE SPLITS ===")
display(phases['batting_phase'])
print("\\n=== BOWLING PHASE SPLITS ===")
display(phases['bowling_phase'])"""))

    # Chasing vs First Innings
    cells.append(nbf.v4.new_markdown_cell("## 5. Setting Target (1st Innings) vs Chasing (2nd Innings)"))
    cells.append(nbf.v4.new_code_cell("""chase_df = exploratory.get_batting_chasing_vs_first_inn(min_balls=150)
chase_df.head(15)"""))

    # Dynamic Context Sample
    cells.append(nbf.v4.new_markdown_cell("## 6. Dynamic Delivery Context (Balls Remaining, Runs Needed, RRR)"))
    cells.append(nbf.v4.new_code_cell("""sample_chase = exploratory.get_dynamic_context_delivery_sample(match_id=13512)
sample_chase.tail(15)"""))

    nb.cells = cells
    with open(NOTEBOOKS_DIR / "02_exploratory_analysis.ipynb", "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print("Created 02_exploratory_analysis.ipynb")


def create_03_rr_analysis_notebook():
    nb = nbf.v4.new_notebook()
    cells = []

    # Markdown Title
    cells.append(nbf.v4.new_markdown_cell("""# SupeRR Pressure Intelligence — 03: Rajasthan Royals Franchise Audit
**Rajasthan Royals SupeRR Selector Season 2 Hackathon | Phase 1**

This notebook performs a dedicated audit and exploratory profile of Rajasthan Royals (Team ID: 3) across 2022–2026:
1. Team Identification Validation
2. Season-by-Season Match Logs, Win/Loss Records, Win Percentages
3. Player Appearances, Captaincy, Wicketkeeping, Impact Substitutions
4. Lineup Positioning & Average Batting Order
5. RR Batting Performance by Phase (Powerplay, Middle, Death)
6. RR Bowling Performance by Phase (Economy, Strike Rate, Boundary Concession)"""))

    # Imports
    cells.append(nbf.v4.new_code_cell("""import sys
from pathlib import Path
import duckdb
import pandas as pd

PROJECT_ROOT = Path.cwd().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.loader import get_duckdb_connection, load_raw_tables, get_standardized_ball_by_ball
from src.analytics.rr_audit import RajasthanRoyalsAuditor

con = get_duckdb_connection()
load_raw_tables(con)
get_standardized_ball_by_ball(con)
rr_auditor = RajasthanRoyalsAuditor(con)"""))

    # Season Record
    cells.append(nbf.v4.new_markdown_cell("## 1. Rajasthan Royals Season Record (2022–2026)"))
    cells.append(nbf.v4.new_code_cell("""rr_seasons = rr_auditor.get_season_summary()
rr_seasons"""))

    # Player Roster
    cells.append(nbf.v4.new_markdown_cell("## 2. RR Player Appearances & Lineup Roles"))
    cells.append(nbf.v4.new_code_cell("""rr_roster = rr_auditor.get_player_roster_and_appearances()
print(f"Total unique players appearing in RR playing XIs: {len(rr_roster)}")
rr_roster.head(20)"""))

    # Phase Batting
    cells.append(nbf.v4.new_markdown_cell("## 3. RR Batting Performance Across Innings Phases"))
    cells.append(nbf.v4.new_code_cell("""rr_bat = rr_auditor.get_phase_batting()
rr_bat"""))

    # Phase Bowling
    cells.append(nbf.v4.new_markdown_cell("## 4. RR Bowling Performance Across Innings Phases"))
    cells.append(nbf.v4.new_code_cell("""rr_bowl = rr_auditor.get_phase_bowling()
rr_bowl"""))

    nb.cells = cells
    with open(NOTEBOOKS_DIR / "03_rr_analysis.ipynb", "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print("Created 03_rr_analysis.ipynb")


if __name__ == "__main__":
    create_01_data_audit_notebook()
    create_02_exploratory_analysis_notebook()
    create_03_rr_analysis_notebook()
