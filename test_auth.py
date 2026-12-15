
import unittest
import csv
import hashlib
import tempfile
from pathlib import Path
from unittest.mock import patch

from src.auth import authenticate_employee, verify_password


class TestAuthentication(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.employee_file = Path(self.temp_dir.name) / "employees.csv"

        password = "TestPassword@2026"
        salt = "a1b2c3d4e5f6"

        iterations = 100000

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            iterations
        ).hex()

        self.stored_hash = (
            f"pbkdf2_sha256${iterations}${salt}${password_hash}"
        )

        employees = [
            {
                "Employee_ID": "EMP_TEST",
                "Employment_Status": "Active",
                "Password_Hash": self.stored_hash,
            },
            {
                "Employee_ID": "EMP_INACTIVE",
                "Employment_Status": "Inactive",
                "Password_Hash": self.stored_hash,
            },
        ]

        with open(self.employee_file, "w", newline="") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "Employee_ID",
                    "Employment_Status",
                    "Password_Hash",
                ],
            )
            writer.writeheader()
            writer.writerows(employees)

        self.patcher = patch(
            "src.auth.employee_file",
            self.employee_file
        )
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.temp_dir.cleanup()

    def test_valid_password_is_verified(self):
        self.assertTrue(
            verify_password("TestPassword@2026", self.stored_hash)
        )

    def test_wrong_password_is_rejected(self):
        self.assertFalse(
            verify_password("WrongPassword", self.stored_hash)
        )

    def test_valid_employee_login_succeeds(self):
        result = authenticate_employee(
            "EMP_TEST",
            "TestPassword@2026"
        )
        self.assertEqual(result, "EMP_TEST")

    def test_incorrect_password_login_fails(self):
        result = authenticate_employee(
            "EMP_TEST",
            "WrongPassword"
        )
        self.assertIsNone(result)

    def test_inactive_employee_login_is_rejected(self):
        result = authenticate_employee(
            "EMP_INACTIVE",
            "TestPassword@2026"
        )
        self.assertIsNone(result)

    def test_unknown_employee_login_fails(self):
        result = authenticate_employee(
            "EMP_UNKNOWN",
            "TestPassword@2026"
        )
        self.assertIsNone(result)

    def test_malformed_password_hash_is_rejected(self):
        self.assertFalse(
            verify_password("AnyPassword", "invalid_hash")
        )


if __name__ == "__main__":
    unittest.main()
