"""Configuration - all values are placeholders. Copy .env.example to .env and fill in real values."""
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

CRM_BASE_URL: str = os.getenv("CRM_BASE_URL", "https://example.com/crm")
BILLING_BASE_URL: str = os.getenv("BILLING_BASE_URL", "https://example.com/billing")
TELEGRAM_TOKEN: str = os.getenv("TELEGRAM_TOKEN", "changeme")
TELEGRAM_CHAT_ID: str = os.getenv("TELEGRAM_CHAT_ID", "changeme")
DB_PATH: str = os.getenv("DB_PATH", ":memory:")
FLOW_PATH: str = os.getenv("FLOW_PATH", "flows/lead_assignment.json")
