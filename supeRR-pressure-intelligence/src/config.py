"""Configuration module for SupeRR Pressure Intelligence."""
from pathlib import Path

# Base Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
WORKING_DATA_DIR = DATA_DIR / "working"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
QUALITY_REPORTS_DIR = DATA_DIR / "quality_reports"

REPORTS_DIR = PROJECT_ROOT / "reports"
DATA_DICT_DIR = REPORTS_DIR / "data_dictionary"
DATA_QUALITY_DIR = REPORTS_DIR / "data_quality"
EXPLORATORY_DIR = REPORTS_DIR / "exploratory_analysis"

DOCS_DIR = PROJECT_ROOT / "docs"
PUBLIC_DATA_DIR = PROJECT_ROOT / "public" / "data"

# Dataset Files
DATASET_FILES = {
    "competitions": RAW_DATA_DIR / "competitions.csv",
    "teams": RAW_DATA_DIR / "teams.csv",
    "matches": RAW_DATA_DIR / "matches.csv",
    "playing_eleven": RAW_DATA_DIR / "playing_eleven.csv",
    "competition_team_player_mapping": RAW_DATA_DIR / "competition_team_player_mapping.csv",
    "ball_by_ball": RAW_DATA_DIR / "ball_by_ball.csv",
    "problem_statement": RAW_DATA_DIR / "Round 1 Problem Statement _ SupeRR Selector Season 2.docx.pdf",
}

# Rajasthan Royals Team Identification (to be validated)
RR_TEAM_NAME_PATTERNS = ["Rajasthan Royals"]

# Cricket Phase Definitions (1-indexed overs: 1 to 20)
# Over IDs in ball_by_ball are typically 1 to 20 (or 0 to 19 - verified during audit)
POWERPLAY_OVERS = (1, 6)
MIDDLE_OVERS = (7, 15)
DEATH_OVERS = (16, 20)

# Random Seed for Reproducibility
RANDOM_SEED = 42
