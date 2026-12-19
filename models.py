class ValidationError(Exception):
    """Custom exception raised when business or input validation fails."""


def _clean_text(value):
    return str(value).strip() if value is not None else ""


def _parse_positive_int(value, field_name, min_val=1, max_val=None):
    text = _clean_text(value)
    try:
        num = int(text)
    except ValueError:
        raise ValidationError(f"{field_name} must be a valid number")
    if num < min_val:
        raise ValidationError(f"{field_name} must be at least {min_val}")
    if max_val is not None and num > max_val:
        raise ValidationError(f"{field_name} must be at most {max_val}")
    return num


def _parse_non_negative_float(value, field_name):
    text = _clean_text(value)
    try:
        num = float(text)
    except ValueError:
        raise ValidationError(f"{field_name} must be a valid number")
    if num < 0:
        raise ValidationError(f"{field_name} cannot be negative")
    return num


class BaseClinicRecord:
    def __init__(self, name, gender, age, date, contact, address, record_id=None):
        self.id = record_id
        self.name = _clean_text(name)
        self.gender = _clean_text(gender)
        self.age = _parse_positive_int(age, "Age", min_val=1, max_val=120)
        self.date = _clean_text(date)
        self.contact = _clean_text(contact)
        self.address = _clean_text(address)

    def validate_common(self):
        if not self.name:
            raise ValidationError("Name is required")
        if self.gender not in ("Male", "Female"):
            raise ValidationError("Gender must be Male or Female")
        if not self.date:
            raise ValidationError("Date is required")
        if not self.contact:
            raise ValidationError("Contact is required")
        if not self.address:
            raise ValidationError("Address is required")


class XrayRecord(BaseClinicRecord):
    def __init__(self, name, gender, age, date, state, price, contact, address, record_id=None):
        super().__init__(name, gender, age, date, contact, address, record_id)
        self.state = _clean_text(state)
        self.price = _parse_non_negative_float(price, "Price")
        self.validate()

    def validate(self):
        self.validate_common()
        if not self.state:
            raise ValidationError("State is required")


class DentalRecord(BaseClinicRecord):
    def __init__(self, name, gender, age, date, state, contact, address, record_id=None):
        super().__init__(name, gender, age, date, contact, address, record_id)
        self.state = _clean_text(state)
        self.validate()

    def validate(self):
        self.validate_common()
        if not self.state:
            raise ValidationError("State is required")


class ImplantRecord(BaseClinicRecord):
    def __init__(self,name,gender,age,date,contact,address,itype,price,count,inst1,inst2,total,record_id=None,):
        super().__init__(name, gender, age, date, contact, address, record_id)
        self.itype = _clean_text(itype)
        self.price = _parse_non_negative_float(price, "Price")
        self.count = _parse_positive_int(count, "Count", min_val=1, max_val=50)
        self.inst1 = _parse_non_negative_float(inst1, "Inst 1")
        self.inst2 = _parse_non_negative_float(inst2, "Inst 2")
        self.total = _parse_non_negative_float(total, "Total")
        self.validate()

    def validate(self):
        self.validate_common()
        if not self.itype:
            raise ValidationError("Type is required")


class PressRecord(BaseClinicRecord):
    def __init__(self,name,gender,age,date,contact,address,state,price,inst,total,record_id=None,):
        super().__init__(name, gender, age, date, contact, address, record_id)
        self.state = _clean_text(state)
        self.price = _parse_non_negative_float(price, "Price")
        self.inst = _parse_non_negative_float(inst, "Installment")
        self.total = _parse_non_negative_float(total, "Total")
        self.validate()

    def validate(self):
        self.validate_common()
        if not self.state:
            raise ValidationError("State is required")