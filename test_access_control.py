import unittest
import sys
from pathlib import Path
from unittest.mock import patch

# Add the src folder to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from access_control import get_authorized_leave_balance


class TestAccessControl(unittest.TestCase):

    @patch("access_control.get_leave_balance")
    def test_employee_can_access_own_balance(self, mock_balance):

        mock_balance.return_value = {
            "entitlement": 12,
            "used": 3,
            "upcoming": 1,
            "available": 8
        }

        result = get_authorized_leave_balance(
            "EMP001", "EMP001", "CL"
        )

        self.assertEqual(result["available"], 8)
        mock_balance.assert_called_once_with("EMP001", "CL")

    @patch("access_control.get_leave_balance")
    def test_employee_cannot_access_another_employee_balance(self, mock_balance):

        with self.assertRaises(PermissionError):
            get_authorized_leave_balance(
                "EMP001", "EMP002", "CL"
            )

        mock_balance.assert_not_called()

    def test_error_message_for_unauthorized_access(self):

        with self.assertRaisesRegex(
            PermissionError,
            "You can only view your own leave balance"
        ):
            get_authorized_leave_balance(
                "EMP001", "EMP002", "SL"
            )


if __name__ == "__main__":
    unittest.main()