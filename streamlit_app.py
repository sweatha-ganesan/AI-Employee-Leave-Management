


import streamlit as st
import json
import urllib.request
from pathlib import Path

from auth import authenticate_employee
from access_control import get_authorized_leave_balance


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="ABC Technologies | Leave Assistant",
    page_icon="🏢",
    layout="centered"
)


# ==========================================
# 2. SESSION STATE
# ==========================================

if "authenticated_employee_id" not in st.session_state:
    st.session_state.authenticated_employee_id = None


# ==========================================
# 3. LOAD COMPANY POLICY
# ==========================================

def load_company_policy():

    project_folder = Path(__file__).resolve().parent.parent
    policy_file = project_folder / "policy" / "leave_policy.txt"

    with open(policy_file, "r", encoding="utf-8") as file:
        return file.read()


# ==========================================
# 4. POLICY Q&A AND HR GUIDANCE
# ==========================================

def get_policy_answer(company_policy, user_question):

    # Normalise question to handle hyphenated wording
    question_lower = user_question.lower().replace("-", " ")

    # Deterministic response: Carry-forward rule
    if "carry forward" in question_lower or "carried forward" in question_lower:

        return (
            "Unused leave cannot be carried forward to the next leave year.",
            None
        )

    # Deterministic response: Public holiday rule
    if "public holiday" in question_lower:

        return (
            "The prototype does not maintain a separate public-holiday calendar. "
            "A public holiday falling on a weekday is counted as a working day.",
            None
        )

    # Topics outside the supported policy scope
    unsupported_topics = {
        "encashment": "Leave encashment is outside the scope of this prototype.",
        "maternity": "Maternity leave is outside the scope of this prototype.",
        "paternity": "Paternity leave is outside the scope of this prototype.",
        "half day": "Half-day leave is not supported in this prototype.",
        "earned leave": "Earned leave is outside the scope of this prototype.",
        "parental leave": "Parental leave rules are not specified in the available policy."
    }

    # Deterministic checks for unsupported topics
    for topic, message in unsupported_topics.items():

        if topic in question_lower:

            return (
                "HR GUIDANCE REQUIRED\n\n"
                + message
                + " Please contact HR for clarification.",
                None
            )

    # Policy-grounded prompt for the local LLM
    prompt = f"""
You are the Employee Leave Management Assistant for ABC Technologies.

Answer employee questions using ONLY the company policy provided below.

Rules:
1. Do not invent or assume any leave rules.
2. Do not use general knowledge to override the company policy.
3. If the policy does not contain the answer, clearly state that
   the information is not specified in the available policy.
4. For unsupported or exceptional situations, advise the employee
   to contact HR.
5. Keep answers simple, clear and concise.
6. Do not calculate or invent individual employee leave balances.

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

        answer = result.get("response", "").strip()

        metrics = {
            "Total time": round(
                result["total_duration"] / 1_000_000_000, 2
            ),
            "Model loading time": round(
                result["load_duration"] / 1_000_000_000, 2
            ),
            "Response generation time": round(
                result["eval_duration"] / 1_000_000_000, 2
            ),
            "Output tokens": result["eval_count"]
        }

        return answer, metrics

    except Exception:

        return (
            "Unable to connect to the local AI assistant. "
            "Please check whether Ollama is running.",
            None
        )


# ==========================================
# 5. EMPLOYEE LOGIN
# ==========================================

def login_screen():

    st.title("ABC Technologies")

    st.subheader("Employee Leave Management Assistant")

    st.write("Please log in to access your leave information.")

    with st.form("login_form"):

        employee_id = st.text_input("Employee ID")

        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button("Login")

        if submitted:

            employee_id = employee_id.strip().upper()

            authenticated_id = authenticate_employee(
                employee_id,
                password
            )

            if authenticated_id:

                st.session_state.authenticated_employee_id = authenticated_id

                st.success("Login successful!")

                st.rerun()

            else:

                st.error(
                    "Invalid credentials or inactive employee account."
                )


# ==========================================
# 6. EMPLOYEE DASHBOARD
# ==========================================

def employee_dashboard():

    employee_id = st.session_state.authenticated_employee_id

    st.title("ABC Technologies")

    st.subheader("Employee Leave Management Assistant")

    st.success(f"Welcome, {employee_id}!")

    # Logout
    if st.button("Logout"):

        st.session_state.authenticated_employee_id = None

        st.rerun()

    # ======================================
    # 6A. POLICY Q&A
    # ======================================

    st.divider()

    st.header("Ask Leave Policy Questions")

    question = st.text_input(
        "Enter your leave-related question",
        placeholder="Example: How many days of casual leave am I entitled to?"
    )

    if st.button("Get Answer"):

        if not question.strip():

            st.warning("Please enter a question.")

        else:

            with st.spinner(
                "Getting an answer from the local AI assistant..."
            ):

                try:

                    policy = load_company_policy()

                    answer, metrics = get_policy_answer(
                        policy,
                        question
                    )

                except OSError:

                    answer = (
                        "Company leave policy could not be loaded. "
                        "Please contact HR."
                    )

                    metrics = None

            st.subheader("Assistant Response")

            if answer.startswith("HR GUIDANCE REQUIRED"):

                st.warning(
                    answer.replace(
                        "HR GUIDANCE REQUIRED\n\n", ""
                    )
                )

            else:

                st.write(answer)

            if metrics:

                with st.expander("Response Performance"):

                    for metric, value in metrics.items():

                        st.write(f"**{metric}:** {value}")

    # ======================================
    # 6B. PERSONAL LEAVE BALANCE
    # ======================================

    st.divider()

    st.header("Check My Leave Balance")

    leave_type = st.selectbox(
        "Select Leave Type",
        ["CL", "SL"],
        format_func=lambda x: (
            "Casual Leave (CL)"
            if x == "CL"
            else "Sick Leave (SL)"
        )
    )

    if st.button("Check Balance"):

        try:

            balance = get_authorized_leave_balance(
                employee_id,
                employee_id,
                leave_type
            )

            st.subheader("Your Leave Balance")

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Annual Entitlement",
                    f"{balance['entitlement']} days"
                )

                st.metric(
                    "Approved Leave Used",
                    f"{balance['used']} days"
                )

            with col2:

                st.metric(
                    "Upcoming Approved Leave",
                    f"{balance['upcoming']} days"
                )

                st.metric(
                    "Available Balance",
                    f"{balance['available']} days"
                )

        except (ValueError, PermissionError) as error:

            st.error(str(error))

        except Exception:

            st.error(
                "Unable to retrieve leave balance. "
                "Please contact HR."
            )


# ==========================================
# 7. APPLICATION ENTRY POINT
# ==========================================

if st.session_state.authenticated_employee_id is None:

    login_screen()

else:

    employee_dashboard()
