
import json
import urllib.request
from pathlib import Path
from getpass import getpass

from auth import authenticate_employee
from access_control import get_authorized_leave_balance


# Load company leave policy
def load_company_policy():
    project_folder = Path(__file__).resolve().parent.parent
    policy_file = project_folder / "policy" / "leave_policy.txt"

    with open(policy_file, "r", encoding="utf-8") as file:
        return file.read()


# Handle policy questions using the local LLM
def process_policy_question(company_policy, user_question):

    unsupported_topics = {
        "carry forward": "Leave carry-forward rules are not specified in the available policy.",
        "carry-forward": "Leave carry-forward rules are not specified in the available policy.",
        "encashment": "Leave encashment rules are not specified in the available policy.",
        "maternity": "Maternity leave rules are not specified in the available policy.",
        "paternity": "Paternity leave rules are not specified in the available policy.",
        "public holiday": "Public holiday rules are not specified in the available policy."
    }

    question_lower = user_question.lower()

    for topic, message in unsupported_topics.items():
        if topic in question_lower:
            print("\nASSISTANT RESPONSE:")
            print(message + " Please contact HR for clarification.")
            return

    prompt = f"""
You are the Employee Leave Management Assistant for ABC Technologies.

Answer employee questions using ONLY the company policy provided below.

Rules:
1. Do not invent or assume any leave rules.
2. Do not use general knowledge to override the company policy.
3. If the policy does not contain the answer, clearly say that the information
   is not specified in the available policy and advise the employee to contact HR.
4. Keep answers simple, clear and concise.
5. Do not calculate or invent individual employee leave balances.

COMPANY LEAVE POLICY:
{company_policy}

EMPLOYEE QUESTION:
{user_question}

ANSWER:
"""

    url = "http://localhost:11434/api/generate"

    data = {
        "model": "qwen2.5:1.5b",
        "prompt": prompt,
        "stream": False
    }

    request_data = json.dumps(data).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=request_data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))

        print("\nASSISTANT RESPONSE:")
        print(result["response"])

        total_time = result["total_duration"] / 1_000_000_000
        load_time = result["load_duration"] / 1_000_000_000
        generation_time = result["eval_duration"] / 1_000_000_000

        print("\nPERFORMANCE METRICS:")
        print(f"Total time: {total_time:.2f} seconds")
        print(f"Model loading time: {load_time:.2f} seconds")
        print(f"Response generation time: {generation_time:.2f} seconds")
        print(f"Output tokens: {result['eval_count']}")

    except Exception as error:
        print("\nUnable to connect to the local AI assistant.")
        print("Please check whether Ollama is running.")
        print(f"Technical details: {error}")


# Employee application workflow
def main():

    print("\n===== ABC TECHNOLOGIES =====")
    print("EMPLOYEE LEAVE MANAGEMENT ASSISTANT")

    # Employee login
    employee_id = input("\nEnter Employee ID: ").strip().upper()
    password = getpass("Enter Password: ")

    authenticated_id = authenticate_employee(employee_id, password)

    if not authenticated_id:
        print("\nLogin failed. Invalid employee ID or password.")
        return

    print(f"\nWelcome, {authenticated_id}!")

    # Load company policy
    company_policy = load_company_policy()
    print("Company leave policy loaded successfully.")

    # Display assistant menu
    print("\n===== ASSISTANT MENU =====")
    print("1. Ask Leave Policy Questions")
    print("2. Check My Leave Balance")

    choice = input("\nSelect an option (1/2): ").strip()

    # Option 1: Policy questions
    if choice == "1":

        user_question = input("\nEnter your leave policy question: ")

        process_policy_question(company_policy, user_question)

    # Option 2: Personal leave balance
    elif choice == "2":

        leave_type = input("\nEnter Leave Type (CL/SL): ").strip().upper()

        try:
            balance = get_authorized_leave_balance(
                authenticated_id,
                authenticated_id,
                leave_type
            )

            print("\n===== YOUR LEAVE BALANCE =====")
            print(f"Employee ID: {balance['employee_id']}")
            print(f"Leave Type: {balance['leave_type']}")
            print(f"Annual Entitlement: {balance['entitlement']} days")
            print(f"Approved Leave Used: {balance['used']} days")
            print(f"Upcoming Approved Leave: {balance['upcoming']} days")
            print(f"Available Balance: {balance['available']} days")

        except (ValueError, PermissionError) as error:
            print(f"\nError: {error}")

    else:
        print("\nInvalid option. Please select 1 or 2.")


# Run application only when executed directly
if __name__ == "__main__":
    main()
