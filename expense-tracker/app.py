import tkinter as tk
from gui.main_window import MainWindow
from db.repository import init_db
from business.recurring import apply_recurring_rules
from utils.theme import ThemeManager
from utils.app_settings import load_settings




def main():
    # Create database and tables if not exist
    init_db()

    # Apply recurring rules (adds missed transactions)
    apply_recurring_rules()

    root = tk.Tk()
    root.title("Personal Expense Tracker")
    root.geometry("1000x650")

    tm = ThemeManager(root)

    settings = load_settings()
    theme = settings.get("theme", "light")

    if theme == "dark":
        tm.apply_dark()
    elif theme == "blue":
        tm.apply_blue()
    else:
        tm.apply_light()


    app = MainWindow(root)
    app.pack(fill="both", expand=True)

    root.mainloop()


if __name__ == "__main__":
    main()
