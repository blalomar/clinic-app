import tkinter as tk
from database import Database
from service import ClinicService
from gui import ClinicApp

def main():
    db = Database("clinic.db")
    service = ClinicService(db)
    root = tk.Tk()
    ClinicApp(root, service)
    try:
        root.mainloop()
    finally:
        db.close()

if __name__ == "__main__":
    main()