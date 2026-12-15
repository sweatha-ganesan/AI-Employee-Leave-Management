
from leave_calculator import get_leave_balance


# Check whether an employee can access the requested record
def get_authorized_leave_balance(authenticated_employee_id, requested_employee_id, leave_type):

    if authenticated_employee_id != requested_employee_id:
        raise PermissionError("Access denied. You can only view your own leave balance.")

    return get_leave_balance(authenticated_employee_id, leave_type)
