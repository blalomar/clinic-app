# Dental Clinic Management System

Desktop application (Python + Tkinter + SQLite) for managing a dental clinic's patients, X-rays,
appointments, implants and fillings, with reports.

## Run
```
pip install -r requirements.txt
python seed_data.py      # optional: fills clinic.db with demo data (only if it is empty)
python main.py
```

## Files
| File | Purpose |
|------|---------|
| main.py | Starts the application |
| gui.py | Main menu and the X-Ray, Appointments, Implants and Fillings windows |
| reports.py | Report queries and the Reports window |
| service.py | Business logic: validation rules, search, CSV export |
| models.py | Record classes and input validation |
| database.py | SQLite schema (patients + 4 linked tables) and queries |
| seed_data.py | Demo data loader |

## Database
`patients` is the parent table. `xrays`, `dental`, `implant` and `press` each have a
`patient_id` foreign key that references `patients(patient_id)` (one patient, many records).
