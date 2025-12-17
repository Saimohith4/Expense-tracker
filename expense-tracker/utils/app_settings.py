import json
from pathlib import Path


SETTINGS_FILE = Path("app_settings.json")

DEFAULT_SETTINGS = {
    "theme": "light",
    "currency": "INR",
}



def load_settings() -> dict:
    if SETTINGS_FILE.exists():
        try:
            return json.loads(SETTINGS_FILE.read_text())
        except Exception:
            return {}
    return {}



def save_settings(data: dict) -> None:
    SETTINGS_FILE.write_text(json.dumps(data, indent=2))
    
#    {
 ##

