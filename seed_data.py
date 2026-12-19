"""Fill clinic.db with sample (demo) data so every screen and report has something to show.

Run once:   python seed_data.py
The data is made up for demonstration only.
"""
from database import Database
from service import ClinicService

PATIENTS = [
    ("Ahmed Hassan", "Male", 34, "01010000001", "12 El Nasr St, Benha"),
    ("Mona Adel", "Female", 28, "01010000002", "5 Saad Zaghloul St, Benha"),
    ("Youssef Ibrahim", "Male", 45, "01010000003", "30 Fareed Nada St, Benha"),
    ("Sara Mahmoud", "Female", 22, "01010000004", "8 El Gomhoria St, Banha"),
    ("Omar Khaled", "Male", 51, "01010000005", "17 Kafr El Gazar Rd, Benha"),
    ("Nour Samir", "Female", 39, "01010000006", "3 El Shaheed St, Qalyub"),
    ("Hassan Ali", "Male", 60, "01010000007", "21 El Mahatta St, Benha"),
    ("Laila Fathy", "Female", 31, "01010000008", "9 El Salam St, Toukh"),
    ("Mostafa Gamal", "Male", 26, "01010000009", "14 El Horreya St, Benha"),
    ("Heba Nabil", "Female", 47, "01010000010", "2 El Nile St, Shibin El Qanater"),
    ("Karim Saad", "Male", 19, "01010000011", "40 El Sadat St, Benha"),
    ("Dina Ashraf", "Female", 36, "01010000012", "6 El Orouba St, Benha"),
]


def p(i):
    name, gender, age, contact, address = PATIENTS[i]
    return dict(name=name, gender=gender, age=age, contact=contact, address=address)


def main():
    db = Database("clinic.db")
    if db._run("SELECT COUNT(*) FROM patients")[0][0] > 0:
        print("clinic.db already has data - nothing to do.")
        db.close()
        return
    svc = ClinicService(db)

    # X-Rays: (patient index, date, state, price)
    for i, date, state, price in [
        (0, "03-11-2026", "Completed", 150), (1, "05-11-2026", "Completed", 200),
        (2, "09-11-2026", "Completed", 250), (3, "12-11-2026", "Pending", 150),
        (4, "17-11-2026", "Completed", 300), (6, "22-11-2026", "Completed", 250),
        (8, "01-12-2026", "Pending", 150), (9, "04-12-2026", "Completed", 200),
        (0, "10-12-2026", "Completed", 150),
    ]:
        svc.add_xray(state=state, price=price, date=date, **p(i))

    # Appointments: (patient index, date, state)
    for i, date, state in [
        (0, "02-11-2026", "Completed"), (1, "04-11-2026", "Completed"),
        (3, "06-11-2026", "Cancelled"), (5, "10-11-2026", "Completed"),
        (7, "15-11-2026", "Completed"), (10, "18-11-2026", "Completed"),
        (11, "24-11-2026", "Booked"), (2, "28-11-2026", "Completed"),
        (4, "02-12-2026", "Booked"), (6, "07-12-2026", "Booked"),
        (8, "11-12-2026", "Booked"), (9, "14-12-2026", "Booked"),
    ]:
        svc.add_dental(state=state, date=date, **p(i))

    # Implants: (patient index, date, type, price, count, inst1, inst2, total)
    for i, date, itype, price, count, inst1, inst2, total in [
        (4, "05-11-2026", "Titanium", 8000, 2, 8000, 8000, 16000),
        (6, "19-11-2026", "Zirconia", 12000, 1, 6000, 3000, 12000),
        (2, "26-11-2026", "Titanium", 8000, 1, 4000, 0, 8000),
        (9, "08-12-2026", "Mini Implant", 5000, 3, 5000, 5000, 15000),
    ]:
        svc.add_implant(date=date, itype=itype, price=price, count=count,
                        inst1=inst1, inst2=inst2, total=total, **p(i))

    # Fillings: (patient index, date, state, price, inst, total)
    for i, date, state, price, inst, total in [
        (1, "06-11-2026", "Completed", 600, 600, 600), (5, "11-11-2026", "Completed", 800, 400, 800),
        (7, "16-11-2026", "Completed", 500, 500, 500), (10, "20-11-2026", "In Progress", 700, 300, 700),
        (3, "30-11-2026", "Completed", 600, 200, 600), (8, "03-12-2026", "In Progress", 900, 450, 900),
    ]:
        svc.add_press(date=date, state=state, price=price, inst=inst, total=total, **p(i))

    print("Sample data added.")
    db.close()


if __name__ == "__main__":
    main()
