
import csv
import hashlib
import hmac
from pathlib import Path
from getpass import getpass

# Locate the employee dataset
project_folder = Path(__file__).resolve().parent.parent
employee_file = project_folder / "data" / "employees.csv"


# Verify the entered password against the stored hash
def verify_password(password, stored_hash):

    try:
        algorithm, iterations, salt, expected_hash = stored_hash.split("$")

        if algorithm != "pbkdf2_sha256":
            return False

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            int(iterations)
        ).hex()

        return hmac.compare_digest(calculated_hash, expected_hash)

    except (ValueError, TypeError):
        return False


# Authenticate an employee
def authenticate_employee(employee_id, password):

    with open(employee_file, "r", newline="", encoding="utf-8-sig") as file:
        employees = csv.DictReader(file)

        for employee in employees:

            if employee["Employee_ID"] == employee_id:

                if employee["Employment_Status"].strip().lower() != "active":
                    return None

                if verify_password(password, employee["Password_Hash"]):
                    return employee_id

                return None

    return None


# Run login test
if __name__ == "__main__":

    employee_id = input("Enter Employee ID: ").strip().upper()
    password = getpass("Enter Password: ")

    authenticated_id = authenticate_employee(employee_id, password)

    if authenticated_id:
        print("\nLogin successful!")
        print("Authenticated Employee:", authenticated_id)
    else:
        print("\nLogin failed. Invalid employee ID or password.")

