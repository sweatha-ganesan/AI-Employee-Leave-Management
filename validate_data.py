
import csv
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

def count_working_days(start, end):
    count = 0
    current = start

    while current <= end:
        if current.weekday() < 5:
            count += 1
        current += timedelta(days=1)

    return count

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_FOLDER / "data"

REFERENCE_DATE = date(2026, 12, 1)
YEAR_START = date(2026, 1, 1)
YEAR_END = date(2026, 12, 31)

def read_csv(filename):
    with open(DATA_FOLDER / filename, "r", encoding="utf-8") as file:
        return list(csv.DictReader(file))

employees = read_csv("employees.csv")
leaves = read_csv("leave_records.csv")

errors = []

def check(condition, message):
    if not condition:
        errors.append(message)

# 1. Dataset size and unique IDs
employee_ids = [e["Employee_ID"] for e in employees]
leave_ids = [l["Leave_ID"] for l in leaves]

check(len(employees) == 80, "Expected 80 employees.")
check(len(leaves) == 250, "Expected 250 leave records.")
check(len(employee_ids) == len(set(employee_ids)), "Duplicate employee IDs.")
check(len(leave_ids) == len(set(leave_ids)), "Duplicate leave IDs.")

employee_lookup = {e["Employee_ID"]: e for e in employees}

# 2. Employee checks
for employee in employees:
    joining_date = date.fromisoformat(employee["Joining_Date"])

    check(
        joining_date < YEAR_START,
        f"{employee['Employee_ID']}: joining date is not before 2026."
    )
    check(
        employee["CL_Entitlement"] == "12",
        f"{employee['Employee_ID']}: incorrect CL entitlement."
    )
    check(
        employee["SL_Entitlement"] == "10",
        f"{employee['Employee_ID']}: incorrect SL entitlement."
    )
    check(
        employee["Leave_Year"] == "2026",
        f"{employee['Employee_ID']}: incorrect leave year."
    )
    check(
        employee["Employment_Status"] in ["Active", "Inactive"],
        f"{employee['Employee_ID']}: invalid employment status."
    )
    check(
        bool(employee["Password_Hash"]),
        f"{employee['Employee_ID']}: missing password hash."
    )

# 3. Leave record checks
approved_totals = defaultdict(lambda: {"CL": 0, "SL": 0})
employee_periods = defaultdict(list)

for leave in leaves:
    emp_id = leave["Employee_ID"]

    check(
        emp_id in employee_lookup,
        f"{leave['Leave_ID']}: employee does not exist."
    )

    if emp_id not in employee_lookup:
        continue

    employee = employee_lookup[emp_id]

    start = date.fromisoformat(leave["Start_Date"])
    end = date.fromisoformat(leave["End_Date"])
    request_date = date.fromisoformat(leave["Request_Date"])

    leave_type = leave["Leave_Type"]
    status = leave["Approval_Status"]
    days_requested = int(leave["Days_Requested"])
    certificate = leave["Medical_Certificate_Submitted"]

    check(
        YEAR_START <= start <= YEAR_END and YEAR_START <= end <= YEAR_END,
        f"{leave['Leave_ID']}: leave dates outside 2026."
    )
    check(end >= start, f"{leave['Leave_ID']}: end date before start date.")
    check(
        days_requested == count_working_days(start, end),
        f"{leave['Leave_ID']}: incorrect working-day count."
    )
    check(
        request_date <= start,
        f"{leave['Leave_ID']}: request date is after leave start."
    )
    check(
        leave_type in ["CL", "SL"],
        f"{leave['Leave_ID']}: invalid leave type."
    )
    check(
        status in ["Approved", "Pending", "Rejected"],
        f"{leave['Leave_ID']}: invalid approval status."
    )
    check(
        employee["Employment_Status"] == "Active",
        f"{leave['Leave_ID']}: inactive employee has a leave record."
    )

    if status == "Pending":
        check(
            start > REFERENCE_DATE,
            f"{leave['Leave_ID']}: pending leave includes a past date."
        )

    # No overlapping leave periods for the same employee
    for old_start, old_end in employee_periods[emp_id]:
        check(
            not (start <= old_end and end >= old_start),
            f"{leave['Leave_ID']}: overlapping leave for {emp_id}."
        )

    employee_periods[emp_id].append((start, end))

    # Only approved leave counts towards entitlement
    if status == "Approved" and leave_type in ["CL", "SL"]:
        approved_totals[emp_id][leave_type] += days_requested

    # Medical certificate rule
    if leave_type == "SL" and days_requested > 2:
        check(
            certificate in ["Yes", "No"],
            f"{leave['Leave_ID']}: invalid certificate status."
        )
    else:
        check(
            certificate == "Not Required",
            f"{leave['Leave_ID']}: certificate should be Not Required."
        )

# 4. Approved leave must not exceed entitlement
for emp_id, totals in approved_totals.items():
    check(
        totals["CL"] <= 12,
        f"{emp_id}: approved CL exceeds 12 days."
    )
    check(
        totals["SL"] <= 10,
        f"{emp_id}: approved SL exceeds 10 days."
    )

# 5. Report
print("\nDATA VALIDATION REPORT")
print("----------------------")
print(f"Employees checked: {len(employees)}")
print(f"Leave records checked: {len(leaves)}")

if errors:
    print(f"\nVALIDATION FAILED: {len(errors)} issue(s) found.")
    for error in errors:
        print("-", error)
else:
    print("\nVALIDATION PASSED")
    print("All programmed data checks passed.")
