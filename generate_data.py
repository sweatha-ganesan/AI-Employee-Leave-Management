
import csv
import random
import hashlib
import secrets
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

# Project paths
PROJECT_FOLDER = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_FOLDER / "data"
DATA_FOLDER.mkdir(exist_ok=True)

EMPLOYEE_FILE = DATA_FOLDER / "employees.csv"
LEAVE_FILE = DATA_FOLDER / "leave_records.csv"

REFERENCE_DATE = date(2026, 12, 1)
YEAR_START = date(2026, 1, 1)
YEAR_END = date(2026, 12, 31)

TEST_PASSWORD = "Test@2026!"

departments = ["HR", "Finance", "IT", "Operations", "Marketing", "Sales"]
designations = ["Analyst", "Associate", "Executive", "Developer", "Specialist"]

def create_password_hash(password):
    salt = secrets.token_bytes(16)
    iterations = 200000
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, iterations
    )
    return (
        f"pbkdf2_sha256${iterations}$"
        f"{salt.hex()}${password_hash.hex()}"
    )

def count_working_days(start, end):
    days = 0
    current = start
    while current <= end:
        if current.weekday() < 5:
            days += 1
        current += timedelta(days=1)
    return days

def get_end_date(start, duration):
    current = start
    working_days = 0

    while working_days < duration:
        if current.weekday() < 5:
            working_days += 1
        if working_days < duration:
            current += timedelta(days=1)

    return current

# --------------------------------------------------
# 1. Generate employee records
# --------------------------------------------------

employees = []

for i in range(1, 81):
    employee_id = f"EMP{i:03d}"

    # First six employees are inactive; remaining are active.
    employment_status = "Inactive" if i <= 6 else "Active"

    employee = {
        "Employee_ID": employee_id,
        "Employee_Name": f"Employee {i:03d}",
        "Department": random.choice(departments),
        "Designation": random.choice(designations),
        "Joining_Date": (
            date(
                random.randint(2021, 2025),
                random.randint(1, 12),
                random.randint(1, 28)
            ).isoformat()
        ),
        "Employment_Status": employment_status,
        "CL_Entitlement": 12,
        "SL_Entitlement": 10,
        "Leave_Year": 2026,
        "Password_Hash": create_password_hash(TEST_PASSWORD)
    }

    employees.append(employee)

employee_fields = list(employees[0].keys())

with open(EMPLOYEE_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=employee_fields)
    writer.writeheader()
    writer.writerows(employees)

# --------------------------------------------------
# 2. Generate leave records
# --------------------------------------------------

leave_records = []
leave_id = 1

for employee in employees:
    # Inactive employees have no leave records in this dataset.
    if employee["Employment_Status"] != "Active":
        continue

    # 74 active employees: 28 get four records, 46 get three.
    number_of_records = 4 if int(employee["Employee_ID"][3:]) <= 34 else 3

    approved_totals = {"CL": 0, "SL": 0}
    existing_periods = []

    for _ in range(number_of_records):
        record_created = False

        for attempt in range(500):
            leave_type = random.choice(["CL", "SL"])
            duration = random.randint(1, 3)

            # Mix past and future leave.
            if random.random() < 0.75:
                period_start = YEAR_START
                period_end = date(2026, 11, 30)
            else:
                period_start = date(2026, 12, 2)
                period_end = YEAR_END

            date_range = (period_end - period_start).days
            start = period_start + timedelta(
                days=random.randint(0, date_range)
            )

            if start.weekday() >= 5:
                continue

            end = get_end_date(start, duration)

            if end > period_end:
                continue

            # Avoid overlapping leave periods for the same employee.
            overlaps = any(
                start <= old_end and end >= old_start
                for old_start, old_end in existing_periods
            )
            if overlaps:
                continue

            is_future = start > REFERENCE_DATE

            if is_future:
                status = random.choices(
                    ["Approved", "Pending", "Rejected"],
                    weights=[50, 35, 15]
                )[0]
            else:
                status = random.choices(
                    ["Approved", "Rejected"],
                    weights=[80, 20]
                )[0]

            entitlement = 12 if leave_type == "CL" else 10

            # Approved leave cannot exceed the employee's entitlement.
            if status == "Approved":
                if approved_totals[leave_type] + duration > entitlement:
                    status = "Rejected"
                else:
                    approved_totals[leave_type] += duration

            request_date = start - timedelta(
                days=random.randint(1, 14)
            )

            
            if leave_type == "SL" and duration > 2:
                certificate = "Yes"
            else:
                certificate = "Not Required"


            leave_records.append({
                "Leave_ID": f"LV{leave_id:04d}",
                "Employee_ID": employee["Employee_ID"],
                "Leave_Type": leave_type,
                "Start_Date": start.isoformat(),
                "End_Date": end.isoformat(),
                "Days_Requested": duration,
                "Request_Date": request_date.isoformat(),
                "Approval_Status": status,
                "Medical_Certificate_Submitted": certificate
            })

            existing_periods.append((start, end))
            leave_id += 1
            record_created = True
            break

        if not record_created:
            raise RuntimeError(
                f"Could not generate a leave record for "
                f"{employee['Employee_ID']}"
            )

leave_fields = list(leave_records[0].keys())

with open(LEAVE_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=leave_fields)
    writer.writeheader()
    writer.writerows(leave_records)

print("DATA GENERATION COMPLETED")
print(f"Employees generated: {len(employees)}")
print(f"Leave records generated: {len(leave_records)}")
print(f"Test login password for synthetic employees: {TEST_PASSWORD}")
print(f"Employee dataset: {EMPLOYEE_FILE}")
print(f"Leave dataset: {LEAVE_FILE}")
