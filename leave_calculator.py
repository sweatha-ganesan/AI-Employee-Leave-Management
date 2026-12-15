
import csv
from pathlib import Path
from datetime import date, datetime, timedelta

# Locate the main project folder
project_folder = Path(__file__).resolve().parent.parent

# Define the employee and leave dataset paths
employee_file = project_folder / "data" / "employees.csv"
leave_file = project_folder / "data" / "leave_records.csv"

# Set the reference date for leave balance calculations
REFERENCE_DATE = date(2026, 12, 1)


# Load employee records from the CSV file
def load_employees():
    with open(employee_file, "r", newline="", encoding="utf-8-sig") as file:
        employees = list(csv.DictReader(file))

    return employees

# Load leave records from the CSV file
def load_leave_records():
    with open(leave_file, "r", newline="", encoding="utf-8-sig") as file:
        leave_records = list(csv.DictReader(file))

    return leave_records

# Find an employee using their Employee ID
def get_employee(employee_id):
    employees = load_employees()

    for employee in employees:
        if employee["Employee_ID"] == employee_id:
            return employee

    return None

# Count working days between two dates (inclusive)
def count_working_days(start_date, end_date):
    working_days = 0
    current_date = start_date

    while current_date <= end_date:
        # Monday = 0, Tuesday = 1, ..., Sunday = 6
        if current_date.weekday() < 5:
            working_days += 1

        current_date += timedelta(days=1)

    return working_days

# Calculate an employee's leave balance
def get_leave_balance(employee_id, leave_type):

    # Validate leave type
    if leave_type not in ("CL", "SL"):
        raise ValueError("Leave type must be CL or SL.")

    # Find employee details
    employee = get_employee(employee_id)

    if employee is None:
        raise ValueError("Employee ID not found.")

    # Get the employee's annual entitlement
    entitlement_column = f"{leave_type}_Entitlement"
    entitlement = int(employee[entitlement_column])

    # Load leave records
    leave_records = load_leave_records()

    used = 0
    upcoming = 0

    # Check each leave record
    for record in leave_records:

        # Consider only this employee's approved leave of the requested type
        if (
            record["Employee_ID"] == employee_id
            and record["Leave_Type"] == leave_type
            and record["Approval_Status"].strip().lower() == "approved"
        ):

            start_date = datetime.strptime(
                record["Start_Date"], "%Y-%m-%d"
            ).date()

            end_date = datetime.strptime(
                record["End_Date"], "%Y-%m-%d"
            ).date()

            # Count approved leave up to the reference date
            if start_date <= REFERENCE_DATE:
                used_end = min(end_date, REFERENCE_DATE)
                used += count_working_days(start_date, used_end)

            # Count approved leave after the reference date
            upcoming_start = REFERENCE_DATE + timedelta(days=1)

            if end_date >= upcoming_start:
                future_start = max(start_date, upcoming_start)
                upcoming += count_working_days(future_start, end_date)

    # Calculate remaining balance
    available = entitlement - used - upcoming

    return {
        "employee_id": employee_id,
        "leave_type": leave_type,
        "entitlement": entitlement,
        "used": used,
        "upcoming": upcoming,
        "available": available
    }

# Run the leave balance calculator
if __name__ == "__main__":

    employee_id = input("Enter Employee ID: ").strip().upper()

    leave_type = input("Enter Leave Type (CL/SL): ").strip().upper()

    try:
        balance = get_leave_balance(employee_id, leave_type)

        print("\n===== EMPLOYEE LEAVE BALANCE =====")
        print(f"Employee ID: {balance['employee_id']}")
        print(f"Leave Type: {balance['leave_type']}")
        print(f"Annual Entitlement: {balance['entitlement']} days")
        print(f"Approved Leave Used: {balance['used']} days")
        print(f"Upcoming Approved Leave: {balance['upcoming']} days")
        print(f"Available Balance: {balance['available']} days")

    except ValueError as error:
        print(f"\nError: {error}")
