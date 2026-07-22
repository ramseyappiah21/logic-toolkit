"""GUI pages package."""

from .cnf_page import CNFPage
from .dashboard import DashboardPage
from .equivalence_page import EquivalencePage
from .misc_pages import AboutPage, HelpPage, HistoryPage, SettingsPage
from .predicate_page import PredicatePage
from .proof_page import ProofPage
from .resolution_page import ResolutionPage
from .sat_page import SATPage
from .truth_table_page import TruthTablePage

__all__ = [
    "AboutPage",
    "CNFPage",
    "DashboardPage",
    "EquivalencePage",
    "HelpPage",
    "HistoryPage",
    "PredicatePage",
    "ProofPage",
    "ResolutionPage",
    "SATPage",
    "SettingsPage",
    "TruthTablePage",
]
