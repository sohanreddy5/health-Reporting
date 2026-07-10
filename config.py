import os
from dotenv import load_dotenv

# Load local .env first, overriding any existing environment variables
# (This ensures the user's valid API key is used instead of any system placeholders)
load_dotenv(override=True)

# Project Health Agent Configuration

# API Keys
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

# Model Configuration
DEFAULT_MODEL = "gemini-2.0-flash"

# Date Configuration
REFERENCE_TODAY = "2026-07-02"

# Paths
WORKSPACE_DIR = "/Users/sohanreddy/.gemini/antigravity/scratch/project_health_agent"
OUTPUT_DIR = os.path.join(WORKSPACE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Files
PROJECT_PLAN_B = os.path.join(WORKSPACE_DIR, "Project Plan B.xlsx")
PROJECT_PLAN_S2P = os.path.join(WORKSPACE_DIR, "S2P Project.xlsx")
