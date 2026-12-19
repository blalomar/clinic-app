import csv
import sqlite3
from models import (
    ValidationError,
    XrayRecord,
    DentalRecord,
    ImplantRecord,
    PressRecord,
)


class ClinicService:
    def __init__(self, db):
        self.db = db

    def add_xray(self, name, gender, age, date, state, price, contact, address):
        rec = XrayRecord(name, gender, age, date, state, price, contact, address)
        try:
            self.db.add_xray(
                rec.address,
                rec.contact,
                str(rec.price),
                rec.state,
                rec.date,
                str(rec.age),
                rec.gender,
                rec.name,
            )
        except sqlite3.Error as ex:
            raise ValidationError(f"Database error: {ex}")

    def list_xrays(self):
        result = []
        for r in self.db.all_xrays():
            # DB order: (xid, address, contact, price, state, date, age, gender, name)
            result.append(XrayRecord(r[8], r[7], r[6], r[5], r[4], r[3], r[2], r[1], record_id=r[0]))
        return result

    def search_xrays(self, search_by, text):
        col = self._map_search_col(search_by)
        clean_q = self._clean_search_text(text)
        result = []
        for r in self.db.find_xrays(col, clean_q):
            result.append(XrayRecord(r[8], r[7], r[6], r[5], r[4], r[3], r[2], r[1], record_id=r[0]))
        return result

    def update_xray(self, record_id, name, gender, age, date, state, price, contact, address):
        rid = self._require_id(record_id)
        rec = XrayRecord(name, gender, age, date, state, price, contact, address, record_id=rid)
        try:
            self.db.update_xray(
                rec.id,
                rec.address,
                rec.contact,
                str(rec.price),
                rec.state,
                rec.date,
                str(rec.age),
                rec.gender,
                rec.name,
            )
        except sqlite3.Error as ex:
            raise ValidationError(f"Database error: {ex}")

    def delete_xray(self, record_id):
        rid = self._require_id(record_id)
        self.db.delete_xray(rid)

    def add_dental(self, name, gender, age, date, state, contact, address):
        rec = DentalRecord(name, gender, age, date, state, contact, address)
        try:
            self.db.add_dental(
                rec.address,
                rec.contact,
                rec.state,
                rec.date,
                str(rec.age),
                rec.gender,
                rec.name,
            )
        except sqlite3.Error as ex:
            raise ValidationError(f"Database error: {ex}")

    def list_dental(self):
        result = []
        for r in self.db.all_dental():
            result.append(DentalRecord(r[7], r[6], r[5], r[4], r[3], r[2], r[1], record_id=r[0]))
        return result

    def search_dental(self, search_by, text):
        col = self._map_search_col(search_by)
        clean_q = self._clean_search_text(text)
        result = []
        for r in self.db.find_dental(col, clean_q):
            result.append(DentalRecord(r[7], r[6], r[5], r[4], r[3], r[2], r[1], record_id=r[0]))
        return result

    def update_dental(self, record_id, name, gender, age, date, state, contact, address):
        rid = self._require_id(record_id)
        rec = DentalRecord(name, gender, age, date, state, contact, address, record_id=rid)
        try:
            self.db.update_dental(
                rec.id,
                rec.address,
                rec.contact,
                rec.state,
                rec.date,
                str(rec.age),
                rec.gender,
                rec.name,
            )
        except sqlite3.Error as ex:
            raise ValidationError(f"Database error: {ex}")

    def delete_dental(self, record_id):
        rid = self._require_id(record_id)
        self.db.delete_dental(rid)

    def _validate_implant_rules(self, rec):
        if rec.inst1 + rec.inst2 > rec.total:
            raise ValidationError("Installments cannot exceed total")
        if rec.total > rec.price * rec.count:
            raise ValidationError("Total cannot exceed price * count")

    def add_implant(self, name, gender, age, date, contact, address, itype, price, count, inst1, inst2, total):
        rec = ImplantRecord(name, gender, age, date, contact, address, itype, price, count, inst1, inst2, total)
        self._validate_implant_rules(rec)
        try:
            self.db.add_implant(
                rec.address,
                rec.contact,
                rec.date,
                str(rec.age),
                rec.gender,
                rec.name,
                rec.itype,
                str(rec.price),
                str(rec.count),
                str(rec.inst1),
                str(rec.inst2),
                str(rec.total),
            )
        except sqlite3.Error as ex:
            raise ValidationError(f"Database error: {ex}")

    def list_implants(self):
        result = []
        for r in self.db.all_implants():
            
            result.append(
                ImplantRecord(
                    r[6], r[5], r[4], r[3], r[2], r[1], r[7], r[8], r[9], r[10], r[11], r[12], record_id=r[0]
                )
            )
        return result

    def search_implants(self, search_by, text):
        col = self._map_search_col(search_by)
        clean_q = self._clean_search_text(text)
        result = []
        for r in self.db.find_implants(col, clean_q):
            result.append(
                ImplantRecord(
                    r[6], r[5], r[4], r[3], r[2], r[1], r[7], r[8], r[9], r[10], r[11], r[12], record_id=r[0]
                )
            )
        return result

    def update_implant(
        self, record_id, name, gender, age, date, contact, address, itype, price, count, inst1, inst2, total
    ):
        rid = self._require_id(record_id)
        rec = ImplantRecord(
            name, gender, age, date, contact, address, itype, price, count, inst1, inst2, total, record_id=rid
        )
        self._validate_implant_rules(rec)
        try:
            self.db.update_implant(
                rec.id,
                rec.address,
                rec.contact,
                rec.date,
                str(rec.age),
                rec.gender,
                rec.name,
                rec.itype,
                str(rec.price),
                str(rec.count),
                str(rec.inst1),
                str(rec.inst2),
                str(rec.total),
            )
        except sqlite3.Error as ex:
            raise ValidationError(f"Database error: {ex}")

    def delete_implant(self, record_id):
        rid = self._require_id(record_id)
        self.db.delete_implant(rid)

    def _validate_press_rules(self, rec):
        if rec.inst > rec.total:
            raise ValidationError("Installment cannot exceed total")
        if rec.total > rec.price:
            raise ValidationError("Total cannot exceed price")

    def add_press(self, name, gender, age, date, contact, address, state, price, inst, total):
        rec = PressRecord(name, gender, age, date, contact, address, state, price, inst, total)
        self._validate_press_rules(rec)
        try:
            self.db.add_press(
                rec.address,
                rec.contact,
                rec.date,
                str(rec.age),
                rec.gender,
                rec.name,
                rec.state,
                str(rec.price),
                str(rec.inst),
                str(rec.total),
            )
        except sqlite3.Error as ex:
            raise ValidationError(f"Database error: {ex}")

    def list_press(self):
        result = []
        for r in self.db.all_press():
            
            result.append(PressRecord(r[6], r[5], r[4], r[3], r[2], r[1], r[7], r[8], r[9], r[10], record_id=r[0]))
        return result

    def search_press(self, search_by, text):
        col = self._map_search_col(search_by)
        clean_q = self._clean_search_text(text)
        result = []
        for r in self.db.find_press(col, clean_q):
            result.append(PressRecord(r[6], r[5], r[4], r[3], r[2], r[1], r[7], r[8], r[9], r[10], record_id=r[0]))
        return result

    def update_press(self, record_id, name, gender, age, date, contact, address, state, price, inst, total):
        rid = self._require_id(record_id)
        rec = PressRecord(name, gender, age, date, contact, address, state, price, inst, total, record_id=rid)
        self._validate_press_rules(rec)
        try:
            self.db.update_press(
                rec.id,
                rec.address,
                rec.contact,
                rec.date,
                str(rec.age),
                rec.gender,
                rec.name,
                rec.state,
                str(rec.price),
                str(rec.inst),
                str(rec.total),
            )
        except sqlite3.Error as ex:
            raise ValidationError(f"Database error: {ex}")

    def delete_press(self, record_id):
        rid = self._require_id(record_id)
        self.db.delete_press(rid)

    def _require_id(self, record_id):
        text = str(record_id).strip() if record_id is not None else ""
        if not text:
            raise ValidationError("Please select a record from the table")
        try:
            rid = int(text)
        except ValueError:
            raise ValidationError("Invalid record ID")
        if rid <= 0:
            raise ValidationError("Invalid record ID")
        return rid

    def _map_search_col(self, search_by):
        mapping = {"Name": "name", "Contact": "contact"}
        if search_by not in mapping:
            raise ValidationError("Select search criteria (Name or Contact)")
        return mapping[search_by]

    def _clean_search_text(self, text):
        cleaned = str(text).strip() if text is not None else ""
        if not cleaned:
            raise ValidationError("Enter value to search")
        return cleaned

    def export_section_csv(self, section, file_path):
        if not file_path:
            raise ValidationError("File path is required for export")
        if section == "xrays":
            headers = ["id", "name", "gender", "age", "date", "state", "price", "contact", "address"]
            rows = [[r.id, r.name, r.gender, r.age, r.date, r.state, r.price, r.contact, r.address] for r in self.list_xrays()]
        elif section == "dental":
            headers = ["id", "name", "gender", "age", "date", "state", "contact", "address"]
            rows = [[r.id, r.name, r.gender, r.age, r.date, r.state, r.contact, r.address] for r in self.list_dental()]
        elif section == "implant":
            headers = ["id", "name", "gender", "age", "date", "contact", "address", "type", "price", "count", "inst1", "inst2", "total"]
            rows = [
                [r.id, r.name, r.gender, r.age, r.date, r.contact, r.address, r.itype, r.price, r.count, r.inst1, r.inst2, r.total]
                for r in self.list_implants()
            ]
        elif section == "press":
            headers = ["id", "name", "gender", "age", "date", "contact", "address", "state", "price", "installment", "total"]
            rows = [
                [r.id, r.name, r.gender, r.age, r.date, r.contact, r.address, r.state, r.price, r.inst, r.total]
                for r in self.list_press()
            ]
        else:
            raise ValidationError("Unknown section")

        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)