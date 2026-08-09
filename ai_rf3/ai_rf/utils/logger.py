"""
=========================================
RF AI Logger
=========================================
"""

import logging
import os

# Create log directory if it doesn't exist
LOG_DIR = "outputs/logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Log file path
LOG_FILE = os.path.join(LOG_DIR, "rf_ai.log")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

# Create logger instance
logger = logging.getLogger("RF_AI")