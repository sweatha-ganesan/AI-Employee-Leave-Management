
import unittest
from datetime import date
from unittest.mock import patch

from src.leave_calculator import (
    count_working_days,
    get_leave_balance,
)


class TestWorkingDays(unittest.TestCase):

    def test_weekdays_only(self):
        self.assertEqual(
            count_working_days(date(2026, 12, 7), date(2026, 12, 11)),
            5
        )

    def test_weekends_are_excluded(self):
        self.assertEqual(
            count_working_days(date(2026, 12, 5), date(2026, 12, 6)),
            0
        )

    def test_date_range_includes_both_endpoints(self):
        self.assertEqual(
            count_working_days(date(2026, 12, 4), date(2026, 12, 7)),
            2
        )


class TestLeaveBalance(unittest.TestCase):

    def test_invalid_leave_type_is_rejected(self):
        with self.assertRaises(ValueError):
            get_leave_balance("EMP020", "EL")

    def test_unknown_employee_is_rejected(self):
        with self.assertRaises(ValueError):
            get_leave_balance("EMP999", "CL")

    def test_balance_has_expected_fields(self):
        result = get_leave_balance("EMP020", "CL")

        expected_fields = {
            "employee_id",
            "leave_type",
            "entitlement",
            "used",
            "upcoming",
            "available",
        }

        self.assertEqual(set(result.keys()), expected_fields)

    def test_available_balance_is_calculated_correctly(self):
        result = get_leave_balance("EMP020", "CL")

        self.assertEqual(
            result["available"],
            result["entitlement"] - result["used"] - result["upcoming"]
        )

    def test_approved_past_cl_is_counted(self):
        result = get_leave_balance("EMP020", "CL")

        self.assertEqual(result["used"], 3)
        self.assertEqual(result["upcoming"], 0)
        self.assertEqual(result["available"], 9)

    def test_approved_future_sl_is_reserved(self):
        result = get_leave_balance("EMP020", "SL")

        self.assertEqual(result["used"], 1)
        self.assertEqual(result["upcoming"], 1)
        self.assertEqual(result["available"], 8)

    def test_rejected_sl_is_excluded(self):
        result = get_leave_balance("EMP020", "SL")

        # The rejected December 22–24 request must not be counted.
        self.assertEqual(result["upcoming"], 1)
    
    def test_pending_leave_is_excluded(self):
        employee = {
            "Employee_ID": "EMP020",
            "CL_Entitlement": "12",
        }

        pending_record = {
            "Employee_ID": "EMP020",
            "Leave_Type": "CL",
            "Approval_Status": "Pending",
            "Start_Date": "2026-11-02",
            "End_Date": "2026-11-02",
        }

        with patch(
            "src.leave_calculator.get_employee",
            return_value=employee
        ), patch(
            "src.leave_calculator.load_leave_records",
            return_value=[pending_record]
        ):
            result = get_leave_balance("EMP020", "CL")

        self.assertEqual(result["used"], 0)
        self.assertEqual(result["upcoming"], 0)
        self.assertEqual(result["available"], 12)

    def test_other_employee_and_leave_type_are_excluded(self):
        employee = {
            "Employee_ID": "EMP020",
            "CL_Entitlement": "12",
        }

        unrelated_records = [
            {
                "Employee_ID": "EMP999",
                "Leave_Type": "CL",
                "Approval_Status": "Approved",
                "Start_Date": "2026-11-02",
                "End_Date": "2026-11-02",
            },
            {
                "Employee_ID": "EMP020",
                "Leave_Type": "SL",
                "Approval_Status": "Approved",
                "Start_Date": "2026-11-03",
                "End_Date": "2026-11-03",
            },
        ]

        with patch(
            "src.leave_calculator.get_employee",
            return_value=employee
        ), patch(
            "src.leave_calculator.load_leave_records",
            return_value=unrelated_records
        ):
            result = get_leave_balance("EMP020", "CL")

        self.assertEqual(result["used"], 0)
        self.assertEqual(result["upcoming"], 0)
        self.assertEqual(result["available"], 12)



if __name__ == "__main__":
    unittest.main()
