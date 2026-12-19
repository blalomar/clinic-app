import os
import sqlite3
import time


class Database:
    """SQLite data layer.

    Tables: patients (parent) and xrays, dental, implant, press (children).
    Every child table has a FOREIGN KEY patient_id -> patients.patient_id.
    """

    def __init__(self, db_path="clinic.db"):
        self.db_path = db_path
        self._backup_old_schema_if_needed()
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self._create_tables()

    # ------------------------------------------------------------------
    # Setup
    # ------------------------------------------------------------------
    def _backup_old_schema_if_needed(self):
        """If an old (unlinked-tables) clinic.db is found, keep it as a backup."""
        if not os.path.exists(self.db_path):
            return
        con = sqlite3.connect(self.db_path)
        try:
            cols = [c[1] for c in con.execute("PRAGMA table_info(xrays)")]
        finally:
            con.close()
        if cols and "patient_id" not in cols:
            os.replace(self.db_path, f"{self.db_path}.old-{int(time.time())}.bak")

    def _run(self, sql, params=()):
        with self.conn:
            cur = self.conn.execute(sql, params)
            return cur.fetchall()

    def _create_tables(self):
        self._run(
            """
            CREATE TABLE IF NOT EXISTS patients (
                patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name       TEXT NOT NULL,
                gender     TEXT NOT NULL,
                age        INTEGER NOT NULL,
                contact    TEXT NOT NULL UNIQUE,
                address    TEXT NOT NULL
            )
            """
        )
        self._run(
            """
            CREATE TABLE IF NOT EXISTS xrays (
                xid        INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                price      REAL NOT NULL,
                state      TEXT NOT NULL,
                date       TEXT NOT NULL,
                FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE
            )
            """
        )
        self._run(
            """
            CREATE TABLE IF NOT EXISTS dental (
                did        INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                state      TEXT NOT NULL,
                date       TEXT NOT NULL,
                FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE
            )
            """
        )
        self._run(
            """
            CREATE TABLE IF NOT EXISTS implant (
                pid        INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                date       TEXT NOT NULL,
                itype      TEXT NOT NULL,
                price      REAL NOT NULL,
                count      INTEGER NOT NULL,
                inst1      REAL NOT NULL,
                inst2      REAL NOT NULL,
                total      REAL NOT NULL,
                FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE
            )
            """
        )
        self._run(
            """
            CREATE TABLE IF NOT EXISTS press (
                prid       INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                date       TEXT NOT NULL,
                state      TEXT NOT NULL,
                price      REAL NOT NULL,
                inst       REAL NOT NULL,
                total      REAL NOT NULL,
                FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE
            )
            """
        )

    def close(self):
        if self.conn:
            self.conn.close()

    # ------------------------------------------------------------------
    # Patient helpers (the parent table shared by all sections)
    # ------------------------------------------------------------------
    def _save_patient(self, name, gender, age, contact, address):
        """Return the patient_id for this contact number, creating the patient if new."""
        row = self.conn.execute(
            "SELECT patient_id FROM patients WHERE contact=?", (contact,)
        ).fetchone()
        if row:
            self.conn.execute(
                "UPDATE patients SET name=?, gender=?, age=?, address=? WHERE patient_id=?",
                (name, gender, age, address, row[0]),
            )
            return row[0]
        cur = self.conn.execute(
            "INSERT INTO patients (name, gender, age, contact, address) VALUES (?, ?, ?, ?, ?)",
            (name, gender, age, contact, address),
        )
        return cur.lastrowid

    def _patient_of(self, table, pk, record_id):
        row = self.conn.execute(
            f"SELECT patient_id FROM {table} WHERE {pk}=?", (record_id,)
        ).fetchone()
        if not row:
            raise sqlite3.Error("Record not found")
        return row[0]

    def _edit_patient(self, patient_id, name, gender, age, contact, address):
        try:
            self.conn.execute(
                "UPDATE patients SET name=?, gender=?, age=?, contact=?, address=? WHERE patient_id=?",
                (name, gender, age, contact, address, patient_id),
            )
        except sqlite3.IntegrityError:
            raise sqlite3.IntegrityError("This contact number already belongs to another patient")

    def _find(self, select_sql, order_sql, column, text):
        allowed = {"name": "p.name", "contact": "p.contact"}
        col = allowed.get(column)
        if not col:
            return []
        return self._run(f"{select_sql} WHERE {col} LIKE ? {order_sql}", (f"%{text}%",))

    # ------------------------------------------------------------------
    # X-Rays
    # ------------------------------------------------------------------
    _XRAY_SQL = (
        "SELECT x.xid, p.address, p.contact, x.price, x.state, x.date, p.age, p.gender, p.name "
        "FROM xrays x JOIN patients p ON p.patient_id = x.patient_id"
    )

    def add_xray(self, address, contact, price, state, date, age, gender, name):
        with self.conn:
            pid = self._save_patient(name, gender, age, contact, address)
            self.conn.execute(
                "INSERT INTO xrays (patient_id, price, state, date) VALUES (?, ?, ?, ?)",
                (pid, price, state, date),
            )

    def all_xrays(self):
        return self._run(f"{self._XRAY_SQL} ORDER BY x.xid")

    def find_xrays(self, column, text):
        return self._find(self._XRAY_SQL, "ORDER BY x.xid", column, text)

    def update_xray(self, xid, address, contact, price, state, date, age, gender, name):
        with self.conn:
            pid = self._patient_of("xrays", "xid", xid)
            self._edit_patient(pid, name, gender, age, contact, address)
            self.conn.execute(
                "UPDATE xrays SET price=?, state=?, date=? WHERE xid=?",
                (price, state, date, xid),
            )

    def delete_xray(self, xid):
        self._run("DELETE FROM xrays WHERE xid=?", (xid,))

    # ------------------------------------------------------------------
    # Dental appointments
    # ------------------------------------------------------------------
    _DENTAL_SQL = (
        "SELECT d.did, p.address, p.contact, d.state, d.date, p.age, p.gender, p.name "
        "FROM dental d JOIN patients p ON p.patient_id = d.patient_id"
    )

    def add_dental(self, address, contact, state, date, age, gender, name):
        with self.conn:
            pid = self._save_patient(name, gender, age, contact, address)
            self.conn.execute(
                "INSERT INTO dental (patient_id, state, date) VALUES (?, ?, ?)",
                (pid, state, date),
            )

    def all_dental(self):
        return self._run(f"{self._DENTAL_SQL} ORDER BY d.did")

    def find_dental(self, column, text):
        return self._find(self._DENTAL_SQL, "ORDER BY d.did", column, text)

    def update_dental(self, did, address, contact, state, date, age, gender, name):
        with self.conn:
            pid = self._patient_of("dental", "did", did)
            self._edit_patient(pid, name, gender, age, contact, address)
            self.conn.execute(
                "UPDATE dental SET state=?, date=? WHERE did=?", (state, date, did)
            )

    def delete_dental(self, did):
        self._run("DELETE FROM dental WHERE did=?", (did,))

    # ------------------------------------------------------------------
    # Implants
    # ------------------------------------------------------------------
    _IMPLANT_SQL = (
        "SELECT i.pid, p.address, p.contact, i.date, p.age, p.gender, p.name, "
        "i.itype, i.price, i.count, i.inst1, i.inst2, i.total "
        "FROM implant i JOIN patients p ON p.patient_id = i.patient_id"
    )

    def add_implant(self, address, contact, date, age, gender, name, itype, price, count, inst1, inst2, total):
        with self.conn:
            pid = self._save_patient(name, gender, age, contact, address)
            self.conn.execute(
                """
                INSERT INTO implant (patient_id, date, itype, price, count, inst1, inst2, total)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (pid, date, itype, price, count, inst1, inst2, total),
            )

    def all_implants(self):
        return self._run(f"{self._IMPLANT_SQL} ORDER BY i.pid")

    def find_implants(self, column, text):
        return self._find(self._IMPLANT_SQL, "ORDER BY i.pid", column, text)

    def update_implant(self, pid, address, contact, date, age, gender, name, itype, price, count, inst1, inst2, total):
        with self.conn:
            patient_id = self._patient_of("implant", "pid", pid)
            self._edit_patient(patient_id, name, gender, age, contact, address)
            self.conn.execute(
                """
                UPDATE implant
                SET date=?, itype=?, price=?, count=?, inst1=?, inst2=?, total=?
                WHERE pid=?
                """,
                (date, itype, price, count, inst1, inst2, total, pid),
            )

    def delete_implant(self, pid):
        self._run("DELETE FROM implant WHERE pid=?", (pid,))

    # ------------------------------------------------------------------
    # Fillings (table name: press)
    # ------------------------------------------------------------------
    _PRESS_SQL = (
        "SELECT r.prid, p.address, p.contact, r.date, p.age, p.gender, p.name, "
        "r.state, r.price, r.inst, r.total "
        "FROM press r JOIN patients p ON p.patient_id = r.patient_id"
    )

    def add_press(self, address, contact, date, age, gender, name, state, price, inst, total):
        with self.conn:
            pid = self._save_patient(name, gender, age, contact, address)
            self.conn.execute(
                """
                INSERT INTO press (patient_id, date, state, price, inst, total)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (pid, date, state, price, inst, total),
            )

    def all_press(self):
        return self._run(f"{self._PRESS_SQL} ORDER BY r.prid")

    def find_press(self, column, text):
        return self._find(self._PRESS_SQL, "ORDER BY r.prid", column, text)

    def update_press(self, prid, address, contact, date, age, gender, name, state, price, inst, total):
        with self.conn:
            patient_id = self._patient_of("press", "prid", prid)
            self._edit_patient(patient_id, name, gender, age, contact, address)
            self.conn.execute(
                "UPDATE press SET date=?, state=?, price=?, inst=?, total=? WHERE prid=?",
                (date, state, price, inst, total, prid),
            )

    def delete_press(self, prid):
        self._run("DELETE FROM press WHERE prid=?", (prid,))
