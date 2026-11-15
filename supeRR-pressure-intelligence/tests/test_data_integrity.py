"""Automated Pipeline & Data Integrity Tests for SupeRR Pressure Intelligence."""
import sys
import unittest
from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DATASET_FILES
from src.data.loader import get_duckdb_connection, load_raw_tables, get_standardized_ball_by_ball
from src.validation.auditor import DataAuditor
from src.cricket.accounting import CricketAccountingEngine
from src.analytics.rr_audit import RajasthanRoyalsAuditor


class TestSupeRRPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.con = get_duckdb_connection()
        cls.counts = load_raw_tables(cls.con)
        get_standardized_ball_by_ball(cls.con)
        cls.auditor = DataAuditor(cls.con)
        cls.accounting = CricketAccountingEngine(cls.con)
        cls.rr = RajasthanRoyalsAuditor(cls.con)

    def test_raw_files_exist(self):
        """Verify all expected dataset files exist in raw/."""
        for key, path in DATASET_FILES.items():
            self.assertTrue(path.exists(), f"Missing dataset file: {key} at {path}")

    def test_table_row_counts(self):
        """Verify deterministic row counts for all tables."""
        self.assertEqual(self.counts["ball_by_ball"], 200999)
        self.assertEqual(self.counts["matches"], 883)
        self.assertEqual(self.counts["competitions"], 141)
        self.assertEqual(self.counts["teams"], 353)
        self.assertEqual(self.counts["playing_eleven"], 28381)
        self.assertEqual(self.counts["competition_team_player_mapping"], 6413)

    def test_no_duplicate_deliveries(self):
        """Verify zero delivery duplicates across match, innings, over, ball."""
        res = self.auditor.run_10_integrity_checks()
        self.assertEqual(res["check_7_duplicate_deliveries"]["duplicate_over_ball_count"], 0)
        self.assertEqual(res["check_7_duplicate_deliveries"]["duplicate_innings_ball_count"], 0)

    def test_missing_matches_are_abandoned(self):
        """Verify all 16 matches with missing ball_by_ball are officially Abandoned."""
        res = self.auditor.run_10_integrity_checks()
        self.assertEqual(res["check_2_matches_missing_in_bbb"]["count"], 16)
        for rec in res["check_2_matches_missing_in_bbb"]["records"]:
            self.assertIn("Abandoned", rec["result"])

    def test_homonymous_player_distinction(self):
        """Verify Abdul Samad (IND 7446 vs PAK 6922) and Rashid Khan (AFG 4722 vs NEP 20172) are distinct."""
        abdul = self.con.execute("SELECT DISTINCT player_id FROM competition_team_player_mapping WHERE player_name = 'Abdul Samad'").fetchall()
        abdul_ids = sorted([r[0] for r in abdul])
        self.assertEqual(abdul_ids, [6922, 7446])

        rashid = self.con.execute("SELECT DISTINCT player_id FROM competition_team_player_mapping WHERE player_name = 'Rashid Khan'").fetchall()
        rashid_ids = sorted([r[0] for r in rashid])
        self.assertEqual(rashid_ids, [4722, 20172])

    def test_cricket_accounting_formulas(self):
        """Verify legal balls, extras, and runs formulas."""
        # Non-legal extras count
        non_legal_cnt = self.con.execute("""
            SELECT count(*) FROM std_ball_by_ball WHERE is_legal_ball = FALSE
        """).fetchone()[0]
        # Sum of wides (7714) + overstep (576) + other (264) + penalty (1) = 8555
        self.assertEqual(non_legal_cnt, 8555)

        # Legal balls count = 200,999 - 8,555 = 192,444
        legal_cnt = self.con.execute("""
            SELECT count(*) FROM std_ball_by_ball WHERE is_legal_ball = TRUE
        """).fetchone()[0]
        self.assertEqual(legal_cnt, 192444)

    def test_rajasthan_royals_identification(self):
        """Verify RR team ID is 3 and has 77 total matches across 5 seasons."""
        seasons = self.rr.get_season_summary()
        self.assertEqual(len(seasons), 5)
        self.assertEqual(seasons["total_scheduled"].sum(), 77)
        self.assertEqual(seasons["played"].sum(), 76)
        self.assertEqual(seasons["abandoned"].sum(), 1)


if __name__ == "__main__":
    unittest.main()
