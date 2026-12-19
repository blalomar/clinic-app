from tkinter import *
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import time
from models import ValidationError
from reports import ReportService, ReportsWindow


class BaseSectionWindow:
    def __init__(self, root, service, title, image_path, cols, headings, widths):
        self.root = root
        self.svc = service
        self.root.geometry("995x550+50+120")
        self.root.title(title)
        self.root.resizable(False, False)
        self.root.config(bg="white")

        self.var_search_by = StringVar()
        self.var_search_txt = StringVar()
        self.var_id = StringVar()
        self.var_name = StringVar()
        self.var_gender = StringVar()
        self.var_age = StringVar()
        self.var_date = StringVar()
        self.var_contact = StringVar()
        self.var_address = StringVar()

        self._build_search_bar()
        self._build_header_and_image(image_path)
        self._build_action_buttons()
        self._build_table(cols, headings, widths)

    def _build_search_bar(self):
        search_frame = LabelFrame(
            self.root,
            text="Search",
            font=("Goudy Old Style", 12, "bold"),
            bd=2,
            relief=RIDGE,
            bg="white",
        )
        search_frame.place(x=370, y=15, width=615, height=65)

        cmb_search = ttk.Combobox(
            search_frame,
            textvariable=self.var_search_by,
            values=("Select", "Name", "Contact"),
            justify=CENTER,
            state="readonly",
            font=("Goudy Old Style", 15),
        )
        cmb_search.place(x=10, y=8, width=180)
        cmb_search.current(0)

        Entry(
            search_frame,
            textvariable=self.var_search_txt,
            font=("Goudy Old Style", 15),
            bg="lightyellow",
            justify=CENTER,
        ).place(x=200, y=8, width=220)

        Button(
            search_frame,
            text="Search",
            command=self.search,
            font=("Goudy Old Style", 15),
            bg="#055C78",
            fg="white",
            cursor="hand2",
        ).place(x=430, y=7, width=165, height=30)

    def _build_header_and_image(self, image_path):
        Label(
            self.root,
            text="Details",
            font=("Goudy Old Style", 15),
            bg="#055C78",
            fg="white",
        ).place(x=340, y=88, width=645)

        self.logo = ImageTk.PhotoImage(Image.open(image_path).resize((325, 200)))
        Label(self.root, image=self.logo, bg="white").place(x=5, y=5, width=325, height=200)

    def _build_action_buttons(self):
        btn_style = {"font": ("Goudy Old Style", 14), "bg": "#055C78", "fg": "white", "cursor": "hand2"}
        Button(self.root, text="Add", command=self.add, **btn_style).place(x=5, y=212, width=102, height=30)
        Button(self.root, text="Update", command=self.update, **btn_style).place(x=115, y=212, width=105, height=30)
        Button(self.root, text="Delete", command=self.delete, **btn_style).place(x=228, y=212, width=102, height=30)
        Button(self.root, text="Clear", command=self.clear, **btn_style).place(x=5, y=248, width=155, height=30)
        Button(self.root, text="Export CSV", command=self.export_csv, **btn_style).place(x=175, y=248, width=155, height=30)

    def _build_table(self, cols, headings, widths):
        table_frame = Frame(self.root, bd=3, relief=RIDGE, bg="white")
        table_frame.place(x=0, y=290, width=995, height=260)

        scroll_y = Scrollbar(table_frame, orient=VERTICAL)
        scroll_x = Scrollbar(table_frame, orient=HORIZONTAL)

        self.table = ttk.Treeview(
            table_frame, columns=cols, yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set
        )
        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.table.xview)
        scroll_y.config(command=self.table.yview)

        for col, text, width in zip(cols, headings, widths):
            self.table.heading(col, text=text)
            self.table.column(col, width=width, anchor=W)

        self.table["show"] = "headings"
        self.table.pack(fill=BOTH, expand=1)
        self.table.bind("<ButtonRelease-1>", self.get_data)

    def _selected_values(self):
        """Return the selected row as strings.

        ttk.Treeview.item() turns numeric-looking text into numbers, which would drop
        the leading zero of phone numbers (01012... -> 1012...). Reading the raw Tcl
        values keeps every cell exactly as it was stored.
        """
        item = self.table.focus()
        if not item:
            return []
        raw = self.table.tk.call(str(self.table), "item", item, "-values")
        return [str(v) for v in self.table.tk.splitlist(raw)]

    def _populate_table(self, rows):
        self.table.delete(*self.table.get_children())
        for r in rows:
            self.table.insert("", END, values=r)

    def _reset_common_fields(self):
        for var in (
            self.var_id,
            self.var_name,
            self.var_age,
            self.var_date,
            self.var_contact,
            self.var_address,
            self.var_search_txt,
        ):
            var.set("")
        self.var_gender.set("Select")
        self.var_search_by.set("Select")

    def add(self):
        raise NotImplementedError

    def update(self):
        raise NotImplementedError

    def delete(self):
        raise NotImplementedError

    def search(self):
        raise NotImplementedError

    def refresh(self):
        raise NotImplementedError

    def clear(self):
        raise NotImplementedError

    def get_data(self, ev):
        raise NotImplementedError

    def export_csv(self):
        raise NotImplementedError


class XraysWindow(BaseSectionWindow):
    def __init__(self, root, service):
        self.var_state = StringVar()
        self.var_price = StringVar()
        cols = ("xid", "name", "gender", "age", "date", "state", "price", "contact", "address")
        headings = ["ID", "Name", "Gender", "Age", "Date", "State", "Price", "Contact", "Address"]
        widths = [50, 120, 80, 60, 100, 110, 90, 120, 180]
        super().__init__(root, service, "X-Rays", "images/a.png", cols, headings, widths)
        self._build_fields()
        self.refresh()

    def _build_fields(self):
        lbl_style = {"font": ("Goudy Old Style", 15), "bg": "white"}
        entry_style = {"font": ("Goudy Old Style", 15), "bg": "lightyellow", "justify": CENTER}

        Label(self.root, text="Name", **lbl_style).place(x=340, y=145)
        Entry(self.root, textvariable=self.var_name, **entry_style).place(x=405, y=150, width=150)

        Label(self.root, text="Gender", **lbl_style).place(x=565, y=145)
        cmb_gender = ttk.Combobox(
            self.root,
            textvariable=self.var_gender,
            values=("Select", "Male", "Female"),
            state="readonly",
            justify=CENTER,
            font=("Goudy Old Style", 15),
        )
        cmb_gender.place(x=635, y=150, width=150)
        cmb_gender.current(0)

        Label(self.root, text="Age", **lbl_style).place(x=795, y=145)
        Entry(self.root, textvariable=self.var_age, **entry_style).place(x=835, y=150, width=150)

        Label(self.root, text="Date", **lbl_style).place(x=340, y=195)
        Entry(self.root, textvariable=self.var_date, **entry_style).place(x=405, y=200, width=150)

        Label(self.root, text="State", **lbl_style).place(x=565, y=195)
        Entry(self.root, textvariable=self.var_state, **entry_style).place(x=635, y=200, width=150)

        Label(self.root, text="Price", **lbl_style).place(x=795, y=195)
        Entry(self.root, textvariable=self.var_price, **entry_style).place(x=850, y=200, width=135)

        Label(self.root, text="Contact", **lbl_style).place(x=340, y=245)
        Entry(self.root, textvariable=self.var_contact, **entry_style).place(x=415, y=250, width=150)

        Label(self.root, text="Address", **lbl_style).place(x=575, y=245)
        Entry(self.root, textvariable=self.var_address, **entry_style).place(x=650, y=250, width=335)

    def refresh(self):
        try:
            items = self.svc.list_xrays()
            rows = [
                (r.id, r.name, r.gender, r.age, r.date, r.state, r.price, r.contact, r.address)
                for r in items
            ]
            self._populate_table(rows)
        except ValidationError as err:
            messagebox.showerror("Error", str(err))

    def clear(self):
        self._reset_common_fields()
        self.var_state.set("")
        self.var_price.set("")
        self.refresh()

    def get_data(self, ev):
        row = self._selected_values()
        if row:
            for var, val in zip(
                (
                    self.var_id,
                    self.var_name,
                    self.var_gender,
                    self.var_age,
                    self.var_date,
                    self.var_state,
                    self.var_price,
                    self.var_contact,
                    self.var_address,
                ),
                row,
            ):
                var.set(val)

    def add(self):
        try:
            self.svc.add_xray(
                self.var_name.get(),
                self.var_gender.get(),
                self.var_age.get(),
                self.var_date.get(),
                self.var_state.get(),
                self.var_price.get(),
                self.var_contact.get(),
                self.var_address.get(),
            )
            messagebox.showinfo("Success", "Added Successfully")
            self.clear()
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def update(self):
        try:
            self.svc.update_xray(
                self.var_id.get(),
                self.var_name.get(),
                self.var_gender.get(),
                self.var_age.get(),
                self.var_date.get(),
                self.var_state.get(),
                self.var_price.get(),
                self.var_contact.get(),
                self.var_address.get(),
            )
            messagebox.showinfo("Success", "Updated Successfully")
            self.clear()
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def delete(self):
        try:
            if not self.var_id.get().strip():
                raise ValidationError("Please select a record from the table")
            if messagebox.askyesno("Confirm", "Do you really want to delete?"):
                self.svc.delete_xray(self.var_id.get())
                messagebox.showinfo("Delete", "X-Ray Deleted Successfully")
                self.clear()
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def search(self):
        try:
            items = self.svc.search_xrays(self.var_search_by.get(), self.var_search_txt.get())
            if not items:
                messagebox.showerror("Error", "No result")
                return
            rows = [
                (r.id, r.name, r.gender, r.age, r.date, r.state, r.price, r.contact, r.address)
                for r in items
            ]
            self._populate_table(rows)
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            self.svc.export_section_csv("xrays", path)
            messagebox.showinfo("Export", "Exported to CSV successfully")
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))


class DentalWindow(BaseSectionWindow):
    def __init__(self, root, service):
        self.var_state = StringVar()
        cols = ("did", "name", "gender", "age", "date", "state", "contact", "address")
        headings = ["ID", "Name", "Gender", "Age", "Date", "State", "Contact", "Address"]
        widths = [50, 130, 80, 70, 110, 140, 130, 220]
        super().__init__(root, service, "Dental Clinic", "images/m.png", cols, headings, widths)
        self._build_fields()
        self.refresh()

    def _build_fields(self):
        lbl_style = {"font": ("Goudy Old Style", 15), "bg": "white"}
        entry_style = {"font": ("Goudy Old Style", 15), "bg": "lightyellow", "justify": CENTER}

        Label(self.root, text="Name", **lbl_style).place(x=340, y=145)
        Entry(self.root, textvariable=self.var_name, **entry_style).place(x=405, y=150, width=150)

        Label(self.root, text="Gender", **lbl_style).place(x=565, y=145)
        cmb_gender = ttk.Combobox(
            self.root,
            textvariable=self.var_gender,
            values=("Select", "Male", "Female"),
            state="readonly",
            justify=CENTER,
            font=("Goudy Old Style", 15),
        )
        cmb_gender.place(x=635, y=150, width=150)
        cmb_gender.current(0)

        Label(self.root, text="Age", **lbl_style).place(x=795, y=145)
        Entry(self.root, textvariable=self.var_age, **entry_style).place(x=835, y=150, width=150)

        Label(self.root, text="Date", **lbl_style).place(x=340, y=195)
        Entry(self.root, textvariable=self.var_date, **entry_style).place(x=405, y=200, width=165)

        Label(self.root, text="State", **lbl_style).place(x=580, y=195)
        Entry(self.root, textvariable=self.var_state, **entry_style).place(x=640, y=200, width=345)

        Label(self.root, text="Contact", **lbl_style).place(x=340, y=245)
        Entry(self.root, textvariable=self.var_contact, **entry_style).place(x=415, y=250, width=150)

        Label(self.root, text="Address", **lbl_style).place(x=575, y=245)
        Entry(self.root, textvariable=self.var_address, **entry_style).place(x=650, y=250, width=335)

    def refresh(self):
        try:
            items = self.svc.list_dental()
            rows = [(r.id, r.name, r.gender, r.age, r.date, r.state, r.contact, r.address) for r in items]
            self._populate_table(rows)
        except ValidationError as err:
            messagebox.showerror("Error", str(err))

    def clear(self):
        self._reset_common_fields()
        self.var_state.set("")
        self.refresh()

    def get_data(self, ev):
        row = self._selected_values()
        if row:
            for var, val in zip(
                (
                    self.var_id,
                    self.var_name,
                    self.var_gender,
                    self.var_age,
                    self.var_date,
                    self.var_state,
                    self.var_contact,
                    self.var_address,
                ),
                row,
            ):
                var.set(val)

    def add(self):
        try:
            self.svc.add_dental(
                self.var_name.get(),
                self.var_gender.get(),
                self.var_age.get(),
                self.var_date.get(),
                self.var_state.get(),
                self.var_contact.get(),
                self.var_address.get(),
            )
            messagebox.showinfo("Success", "Added Successfully")
            self.clear()
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def update(self):
        try:
            self.svc.update_dental(
                self.var_id.get(),
                self.var_name.get(),
                self.var_gender.get(),
                self.var_age.get(),
                self.var_date.get(),
                self.var_state.get(),
                self.var_contact.get(),
                self.var_address.get(),
            )
            messagebox.showinfo("Success", "Updated Successfully")
            self.clear()
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def delete(self):
        try:
            if not self.var_id.get().strip():
                raise ValidationError("Please select a record from the table")
            if messagebox.askyesno("Confirm", "Do you really want to delete?"):
                self.svc.delete_dental(self.var_id.get())
                messagebox.showinfo("Delete", "Deleted Successfully")
                self.clear()
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def search(self):
        try:
            items = self.svc.search_dental(self.var_search_by.get(), self.var_search_txt.get())
            if not items:
                messagebox.showerror("Error", "No result")
                return
            rows = [(r.id, r.name, r.gender, r.age, r.date, r.state, r.contact, r.address) for r in items]
            self._populate_table(rows)
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            self.svc.export_section_csv("dental", path)
            messagebox.showinfo("Export", "Exported to CSV successfully")
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))


class ImplantWindow(BaseSectionWindow):
    def __init__(self, root, service):
        self.var_type = StringVar()
        self.var_price = StringVar()
        self.var_count = StringVar()
        self.var_inst1 = StringVar()
        self.var_inst2 = StringVar()
        self.var_total = StringVar()
        cols = (
            "pid",
            "name",
            "gender",
            "age",
            "date",
            "contact",
            "address",
            "itype",
            "price",
            "count",
            "inst1",
            "inst2",
            "total",
        )
        headings = ["ID", "Name", "Gender", "Age", "Date", "Contact", "Address", "Type", "Price", "Count", "Inst 1", "Inst 2", "Total"]
        widths = [50, 120, 80, 60, 100, 115, 140, 110, 85, 70, 85, 85, 90]
        super().__init__(root, service, "Implant", "images/b.png", cols, headings, widths)
        self._build_fields()
        self.refresh()

    def _build_fields(self):
        lbl_style = {"font": ("Goudy Old Style", 14), "bg": "white"}
        entry_style = {"font": ("Goudy Old Style", 14), "bg": "lightyellow", "justify": CENTER}

        Label(self.root, text="Name", **lbl_style).place(x=340, y=122)
        Entry(self.root, textvariable=self.var_name, **entry_style).place(x=400, y=124, width=155)

        Label(self.root, text="Gender", **lbl_style).place(x=565, y=122)
        cmb_gender = ttk.Combobox(
            self.root,
            textvariable=self.var_gender,
            values=("Select", "Male", "Female"),
            state="readonly",
            justify=CENTER,
            font=("Goudy Old Style", 14),
        )
        cmb_gender.place(x=635, y=124, width=150)
        cmb_gender.current(0)

        Label(self.root, text="Age", **lbl_style).place(x=795, y=122)
        Entry(self.root, textvariable=self.var_age, **entry_style).place(x=835, y=124, width=150)

        Label(self.root, text="Date", **lbl_style).place(x=340, y=162)
        Entry(self.root, textvariable=self.var_date, **entry_style).place(x=400, y=164, width=155)

        Label(self.root, text="Contact", **lbl_style).place(x=565, y=162)
        Entry(self.root, textvariable=self.var_contact, **entry_style).place(x=635, y=164, width=150)

        Label(self.root, text="Address", **lbl_style).place(x=795, y=162)
        Entry(self.root, textvariable=self.var_address, **entry_style).place(x=875, y=164, width=110)

        Label(self.root, text="Type", **lbl_style).place(x=340, y=202)
        Entry(self.root, textvariable=self.var_type, **entry_style).place(x=400, y=204, width=155)

        Label(self.root, text="Price", **lbl_style).place(x=565, y=202)
        Entry(self.root, textvariable=self.var_price, **entry_style).place(x=635, y=204, width=150)

        Label(self.root, text="Count", **lbl_style).place(x=795, y=202)
        Entry(self.root, textvariable=self.var_count, **entry_style).place(x=855, y=204, width=130)

        Label(self.root, text="Inst 1", **lbl_style).place(x=340, y=242)
        Entry(self.root, textvariable=self.var_inst1, **entry_style).place(x=400, y=244, width=155)

        Label(self.root, text="Inst 2", **lbl_style).place(x=565, y=242)
        Entry(self.root, textvariable=self.var_inst2, **entry_style).place(x=635, y=244, width=150)

        Label(self.root, text="Total", **lbl_style).place(x=795, y=242)
        Entry(self.root, textvariable=self.var_total, **entry_style).place(x=850, y=244, width=135)

    def refresh(self):
        try:
            items = self.svc.list_implants()
            rows = [
                (r.id, r.name, r.gender, r.age, r.date, r.contact, r.address, r.itype, r.price, r.count, r.inst1, r.inst2, r.total)
                for r in items
            ]
            self._populate_table(rows)
        except ValidationError as err:
            messagebox.showerror("Error", str(err))

    def clear(self):
        self._reset_common_fields()
        for var in (self.var_type, self.var_price, self.var_count, self.var_inst1, self.var_inst2, self.var_total):
            var.set("")
        self.refresh()

    def get_data(self, ev):
        row = self._selected_values()
        if row:
            for var, val in zip(
                (
                    self.var_id,
                    self.var_name,
                    self.var_gender,
                    self.var_age,
                    self.var_date,
                    self.var_contact,
                    self.var_address,
                    self.var_type,
                    self.var_price,
                    self.var_count,
                    self.var_inst1,
                    self.var_inst2,
                    self.var_total,
                ),
                row,
            ):
                var.set(val)

    def add(self):
        try:
            self.svc.add_implant(
                self.var_name.get(),
                self.var_gender.get(),
                self.var_age.get(),
                self.var_date.get(),
                self.var_contact.get(),
                self.var_address.get(),
                self.var_type.get(),
                self.var_price.get(),
                self.var_count.get(),
                self.var_inst1.get(),
                self.var_inst2.get(),
                self.var_total.get(),
            )
            messagebox.showinfo("Success", "Added Successfully")
            self.clear()
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def update(self):
        try:
            self.svc.update_implant(
                self.var_id.get(),
                self.var_name.get(),
                self.var_gender.get(),
                self.var_age.get(),
                self.var_date.get(),
                self.var_contact.get(),
                self.var_address.get(),
                self.var_type.get(),
                self.var_price.get(),
                self.var_count.get(),
                self.var_inst1.get(),
                self.var_inst2.get(),
                self.var_total.get(),
            )
            messagebox.showinfo("Success", "Updated Successfully")
            self.clear()
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def delete(self):
        try:
            if not self.var_id.get().strip():
                raise ValidationError("Please select a record from the table")
            if messagebox.askyesno("Confirm", "Do you really want to delete?"):
                self.svc.delete_implant(self.var_id.get())
                messagebox.showinfo("Delete", "Deleted Successfully")
                self.clear()
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def search(self):
        try:
            items = self.svc.search_implants(self.var_search_by.get(), self.var_search_txt.get())
            if not items:
                messagebox.showerror("Error", "No result")
                return
            rows = [
                (r.id, r.name, r.gender, r.age, r.date, r.contact, r.address, r.itype, r.price, r.count, r.inst1, r.inst2, r.total)
                for r in items
            ]
            self._populate_table(rows)
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            self.svc.export_section_csv("implant", path)
            messagebox.showinfo("Export", "Exported to CSV successfully")
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))


class PressWindow(BaseSectionWindow):
    def __init__(self, root, service):
        self.var_state = StringVar()
        self.var_price = StringVar()
        self.var_inst = StringVar()
        self.var_total = StringVar()
        cols = ("prid", "name", "gender", "age", "date", "contact", "address", "state", "price", "inst", "total")
        headings = ["ID", "Name", "Gender", "Age", "Date", "Contact", "Address", "State", "Price", "Installment", "Total"]
        widths = [50, 120, 80, 60, 100, 115, 150, 120, 90, 100, 95]
        super().__init__(root, service, "Fillings & Press", "images/d.jpg", cols, headings, widths)
        self._build_fields()
        self.refresh()

    def _build_fields(self):
        lbl_style = {"font": ("Goudy Old Style", 14), "bg": "white"}
        entry_style = {"font": ("Goudy Old Style", 14), "bg": "lightyellow", "justify": CENTER}

        Label(self.root, text="Name", **lbl_style).place(x=340, y=125)
        Entry(self.root, textvariable=self.var_name, **entry_style).place(x=400, y=127, width=155)

        Label(self.root, text="Gender", **lbl_style).place(x=565, y=125)
        cmb_gender = ttk.Combobox(
            self.root,
            textvariable=self.var_gender,
            values=("Select", "Male", "Female"),
            state="readonly",
            justify=CENTER,
            font=("Goudy Old Style", 14),
        )
        cmb_gender.place(x=635, y=127, width=150)
        cmb_gender.current(0)

        Label(self.root, text="Age", **lbl_style).place(x=795, y=125)
        Entry(self.root, textvariable=self.var_age, **entry_style).place(x=835, y=127, width=150)

        Label(self.root, text="Date", **lbl_style).place(x=340, y=167)
        Entry(self.root, textvariable=self.var_date, **entry_style).place(x=400, y=169, width=155)

        Label(self.root, text="Contact", **lbl_style).place(x=565, y=167)
        Entry(self.root, textvariable=self.var_contact, **entry_style).place(x=635, y=169, width=150)

        Label(self.root, text="Address", **lbl_style).place(x=795, y=167)
        Entry(self.root, textvariable=self.var_address, **entry_style).place(x=878, y=169, width=107)

        Label(self.root, text="State", **lbl_style).place(x=340, y=209)
        Entry(self.root, textvariable=self.var_state, **entry_style).place(x=400, y=211, width=220)

        Label(self.root, text="Price", **lbl_style).place(x=635, y=209)
        Entry(self.root, textvariable=self.var_price, **entry_style).place(x=690, y=211, width=295)

        Label(self.root, text="Installment", **lbl_style).place(x=340, y=250)
        Entry(self.root, textvariable=self.var_inst, **entry_style).place(x=435, y=252, width=215)

        Label(self.root, text="Total", **lbl_style).place(x=665, y=250)
        Entry(self.root, textvariable=self.var_total, **entry_style).place(x=725, y=252, width=260)

    def refresh(self):
        try:
            items = self.svc.list_press()
            rows = [
                (r.id, r.name, r.gender, r.age, r.date, r.contact, r.address, r.state, r.price, r.inst, r.total)
                for r in items
            ]
            self._populate_table(rows)
        except ValidationError as err:
            messagebox.showerror("Error", str(err))

    def clear(self):
        self._reset_common_fields()
        for var in (self.var_state, self.var_price, self.var_inst, self.var_total):
            var.set("")
        self.refresh()

    def get_data(self, ev):
        row = self._selected_values()
        if row:
            for var, val in zip(
                (
                    self.var_id,
                    self.var_name,
                    self.var_gender,
                    self.var_age,
                    self.var_date,
                    self.var_contact,
                    self.var_address,
                    self.var_state,
                    self.var_price,
                    self.var_inst,
                    self.var_total,
                ),
                row,
            ):
                var.set(val)

    def add(self):
        try:
            self.svc.add_press(
                self.var_name.get(),
                self.var_gender.get(),
                self.var_age.get(),
                self.var_date.get(),
                self.var_contact.get(),
                self.var_address.get(),
                self.var_state.get(),
                self.var_price.get(),
                self.var_inst.get(),
                self.var_total.get(),
            )
            messagebox.showinfo("Success", "Added Successfully")
            self.clear()
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def update(self):
        try:
            self.svc.update_press(
                self.var_id.get(),
                self.var_name.get(),
                self.var_gender.get(),
                self.var_age.get(),
                self.var_date.get(),
                self.var_contact.get(),
                self.var_address.get(),
                self.var_state.get(),
                self.var_price.get(),
                self.var_inst.get(),
                self.var_total.get(),
            )
            messagebox.showinfo("Success", "Updated Successfully")
            self.clear()
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def delete(self):
        try:
            if not self.var_id.get().strip():
                raise ValidationError("Please select a record from the table")
            if messagebox.askyesno("Confirm", "Do you really want to delete?"):
                self.svc.delete_press(self.var_id.get())
                messagebox.showinfo("Delete", "Deleted Successfully")
                self.clear()
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def search(self):
        try:
            items = self.svc.search_press(self.var_search_by.get(), self.var_search_txt.get())
            if not items:
                messagebox.showerror("Error", "No result")
                return
            rows = [
                (r.id, r.name, r.gender, r.age, r.date, r.contact, r.address, r.state, r.price, r.inst, r.total)
                for r in items
            ]
            self._populate_table(rows)
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            self.svc.export_section_csv("press", path)
            messagebox.showinfo("Export", "Exported to CSV successfully")
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))


class ClinicApp:
    def __init__(self, root, service):
        self.root = root
        self.svc = service
        self.root.geometry("1200x650+50+20")
        self.root.resizable(False, False)
        self.root.title("Dental Clinic")
        self.root.config(bg="white")

        self.lbl_date = Label(
            self.root,
            text="Dental Clinic Management System\t\t\t\tDate:\t\t\t\tTime:",
            font=("Times New Roman", 15, "bold"),
            bg="#055C78",
            fg="white",
        )
        self.lbl_date.place(x=0, y=0, width=1200, height=70)

        btn_frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        btn_frame.place(x=998, y=70, width=200, height=579)

        self.menu_img = ImageTk.PhotoImage(Image.open("images/v.png").resize((200, 270)))
        Label(btn_frame, image=self.menu_img, bg="white").pack(side=TOP, fill=X)

        Label(
            btn_frame,
            text="Menu",
            font=("Times New Roman", 20, "bold"),
            bg="white",
            fg="#055C78",
            relief=RIDGE,
        ).pack(fill=X)

        btn_style = {
            "font": ("Times New Roman", 16, "bold"),
            "bg": "#055C78",
            "fg": "white",
            "bd": 3,
            "cursor": "hand2",
        }

        Button(btn_frame, text="X-Ray", command=self.xrays_win, **btn_style).pack(side=TOP, fill=X)
        Button(btn_frame, text="Appointments", command=self.dental_win, **btn_style).pack(side=TOP, fill=X)
        Button(btn_frame, text="Implants", command=self.implant_win, **btn_style).pack(side=TOP, fill=X)
        Button(btn_frame, text="Fillings", command=self.press_win, **btn_style).pack(side=TOP, fill=X)
        Button(btn_frame, text="Reports", command=self.reports_win, **btn_style).pack(side=TOP, fill=X)
        Button(btn_frame, text="Exit", command=self.root.quit, **btn_style).pack(side=TOP, fill=X)

        frame_img = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        frame_img.place(x=1, y=72, width=995, height=577)

        self.logo = ImageTk.PhotoImage(Image.open("images/logo.jpg").resize((995, 577)))
        Label(frame_img, image=self.logo, bg="white").place(x=0, y=0, width=995, height=577)

        self.update_time()

    def update_time(self):
        current_time = time.strftime("%H:%M:%S")
        current_date = time.strftime("%d-%m-%Y")
        self.lbl_date.config(
            text=f"Dental Clinic Management System\t\t\t\tDate: {current_date}\t\t\t\tTime: {current_time}"
        )
        self.lbl_date.after(1000, self.update_time)

    def xrays_win(self):
        win = Toplevel(self.root)
        XraysWindow(win, self.svc)

    def dental_win(self):
        win = Toplevel(self.root)
        DentalWindow(win, self.svc)

    def implant_win(self):
        win = Toplevel(self.root)
        ImplantWindow(win, self.svc)

    def press_win(self):
        win = Toplevel(self.root)
        PressWindow(win, self.svc)

    def reports_win(self):
        win = Toplevel(self.root)
        ReportsWindow(win, ReportService(self.svc.db))
