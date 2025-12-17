DOCUMENTATION:
# Personal Expense Tracker (Tkinter + SQLite)

The **Personal Expense Tracker** is a desktop-based application developed using **Python, Tkinter, and SQLite** to help users record, manage, and analyze their personal income and expenses in an organized manner.  
The application works completely offline and provides features such as transaction tracking, categorization, budgeting, reporting, and data import/export.



## Project Title
**Personal Expense Tracker System**



## About the Project

This project allows users to maintain a detailed record of their financial activities.  
Users can add income and expense transactions, categorize them, set monthly budgets, apply filters for analysis, and generate reports.  
The system ensures persistent data storage using a local SQLite database and provides options to import, export, backup, and restore data.

---

## Uses of the Project

- Track daily income and expenses  
- Monitor spending across categories  
- Manage monthly budgets  
- Analyze financial data using filters and reports  
- Safely store and export financial records  



## Technology Stack

- **Programming Language:** Python  
- **GUI Framework:** Tkinter (with ttk widgets)  
- **Database:** SQLite  
- **Data Handling:** CSV, JSON, Excel (.xlsx)  
- **Reports:** PDF export  
- **Architecture:** Modular structure (GUI, Database, Business Logic, Utilities)



## Core Features

- Add, edit, and delete income and expense transactions  
- Category management for income and expenses  
- Monthly budgets per category  
- Advanced filters (date range, type, category, search)  
- Recurring transactions support  
- Dashboard with income, expense, and net balance summary  
- Import transactions from CSV and Excel files  
- Export data to CSV, JSON, and PDF reports  
- SQLite database backup and restore  
- Theme switching and currency selection with persistent settings  



## Quick Start

```bash
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux / macOS:
source venv/bin/activate

pip install -r requirements.txt
python app.py
