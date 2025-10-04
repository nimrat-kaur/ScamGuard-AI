"""
ScamGuard Configuration
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).parent
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DEFAULT_DATASET = PROJECT_ROOT / "scam_detection_dataset.csv"