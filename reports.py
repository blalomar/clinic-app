import csv
from tkinter import *
from tkinter import ttk, messagebox, filedialog


class ReportService:
    """SQL queries behind the Reports screen. Each report joins several tables."""

    REPORTS = {
        "Revenue by service": (
            ("Service", "Records", "Revenue"),
            (260, 150, 200),
        ),
        "Patient summary": (
            ("Patient", "Contact", "X-Rays", "Appointments", "Implants", "Fillings", "Total billed"),
            (190, 120, 70, 110, 80, 80, 120),
        ),
        "Outstanding balances": (
            ("Patient", "Contact", "Service", "Total", "Paid", "Remaining"),
            (190, 130, 110, 110, 110, 120),
        ),
    }

    def __init__(self, db):
        self.db = db

    def revenue_by_service(self):
        rows = self.db._run(
            """
            SELECT 'X-Ray', COUNT(*), COALESCE(SUM(price), 0) FROM xrays
            UNION ALL
            SELECT 'Appointments (no fee)', COUNT(*), 0 FROM dental
            UNION ALL
            SELECT 'Implants', COUNT(*), COALESCE(SUM(total), 0) FROM implant
            UNION ALL
            SELECT 'Fillings', COUNT(*), COALESCE(SUM(total), 0) FROM press
            """
        )
        rows = [(s, n, f"{rev:,.2f}") for s, n, rev in rows]
        total_records = sum(r[1] for r in rows)
        total_rev = sum(float(r[2].replace(",", "")) for r in rows)
        rows.append(("TOTAL", total_records, f"{total_rev:,.2f}"))
        return rows

    def patient_summary(self):
        rows = self.db._run(
            """
            SELECT p.name, p.contact,
                   (SELECT COUNT(*) FROM xrays  x WHERE x.patient_id = p.patient_id),
                   (SELECT COUNT(*) FROM dental d WHERE d.patient_id = p.patient_id),
                   (SELECT COUNT(*) FROM implant i WHERE i.patient_id = p.patient_id),
                   (SELECT COUNT(*) FROM press  r WHERE r.patient_id = p.patient_id),
                   (SELECT COALESCE(SUM(price), 0) FROM xrays  x WHERE x.patient_id = p.patient_id)
                 + (SELECT COALESCE(SUM(total), 0) FROM implant i WHERE i.patient_id = p.patient_id)
                 + (SELECT COALESCE(SUM(total), 0) FROM press  r WHERE r.patient_id = p.patient_id)
                   AS total_billed
            FROM patients p
            ORDER BY total_billed DESC, p.name
            """
        )
        return [r[:6] + (f"{r[6]:,.2f}",) for r in rows]

    def outstanding_balances(self):
        rows = self.db._run(
            """
            SELECT p.name, p.contact, 'Implants', i.total, i.inst1 + i.inst2,
                   i.total - (i.inst1 + i.inst2)
            FROM implant i JOIN patients p ON p.patient_id = i.patient_id
            WHERE i.total - (i.inst1 + i.inst2) > 0
            UNION ALL
            SELECT p.name, p.contact, 'Fillings', r.total, r.inst, r.total - r.inst
            FROM press r JOIN patients p ON p.patient_id = r.patient_id
            WHERE r.total - r.inst > 0
            ORDER BY 6 DESC
            """
        )
        return [(n, c, s, f"{t:,.2f}", f"{pd:,.2f}", f"{rem:,.2f}") for n, c, s, t, pd, rem in rows]

    def run(self, report_name):
        if report_name == "Revenue by service":
            return self.revenue_by_service()
        if report_name == "Patient summary":
            return self.patient_summary()
        if report_name == "Outstanding balances":
            return self.outstanding_balances()
        return []


class ReportsWindow:
    def __init__(self, root, report_service):
        self.root = root
        self.reports = report_service
        self.root.geometry("995x550+50+120")
        self.root.title("Reports")
        self.root.resizable(False, False)
        self.root.config(bg="white")

        self.var_report = StringVar()
        self.var_summary = StringVar()

        Label(
            self.root,
            text="Clinic Reports & Analysis",
            font=("Goudy Old Style", 20, "bold"),
            bg="#055C78",
            fg="white",
        ).place(x=0, y=0, width=995, height=60)

        Label(self.root, text="Report", font=("Goudy Old Style", 15), bg="white").place(x=20, y=80)
        cmb = ttk.Combobox(
            self.root,
            textvariable=self.var_report,
            values=list(ReportService.REPORTS.keys()),
            state="readonly",
            justify=CENTER,
            font=("Goudy Old Style", 15),
        )
        cmb.place(x=100, y=78, width=300)
        cmb.current(0)

        btn_style = {"font": ("Goudy Old Style", 14), "bg": "#055C78", "fg": "white", "cursor": "hand2"}
        Button(self.root, text="Show", command=self.show, **btn_style).place(x=420, y=76, width=130, height=32)
        Button(self.root, text="Export CSV", command=self.export_csv, **btn_style).place(
            x=565, y=76, width=150, height=32
        )

        Label(
            self.root,
            textvariable=self.var_summary,
            font=("Goudy Old Style", 14, "bold"),
            bg="white",
            fg="#055C78",
            anchor=W,
        ).place(x=20, y=122, width=950)

        frame = Frame(self.root, bd=3, relief=RIDGE, bg="white")
        frame.place(x=0, y=160, width=995, height=390)
        scroll_y = Scrollbar(frame, orient=VERTICAL)
        self.table = ttk.Treeview(frame, show="headings", yscrollcommand=scroll_y.set)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_y.config(command=self.table.yview)
        self.table.pack(fill=BOTH, expand=1)

        self.headers = []
        self.rows = []
        self.show()

    def show(self):
        name = self.var_report.get()
        headers, widths = ReportService.REPORTS[name]
        self.rows = self.reports.run(name)
        self.headers = list(headers)

        self.table.delete(*self.table.get_children())
        self.table["columns"] = headers
        for col, w in zip(headers, widths):
            self.table.heading(col, text=col)
            self.table.column(col, width=w, anchor=W)
        for r in self.rows:
            self.table.insert("", END, values=r)

        if name == "Revenue by service":
            self.var_summary.set(f"Total revenue: {self.rows[-1][2]}")
        elif name == "Patient summary":
            self.var_summary.set(f"Registered patients: {len(self.rows)}")
        else:
            total_due = sum(float(r[5].replace(",", "")) for r in self.rows)
            self.var_summary.set(f"Open balances: {len(self.rows)}   |   Total remaining: {total_due:,.2f}")

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(self.headers)
            writer.writerows(self.rows)
        messagebox.showinfo("Export", "Report exported to CSV successfully")
