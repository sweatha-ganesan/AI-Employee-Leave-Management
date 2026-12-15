# AI-Employee-Leave-Management
A Python and Streamlit-based employee leave management prototype with AI-assisted policy Q&amp;A and automated leave balance calculations.
# AI-Assisted Employee Leave Management

A Business Analyst portfolio project that demonstrates how Python and a locally hosted Large Language Model (LLM) can support employee leave management through policy-based assistance and automated leave balance calculations.

## 1. Project Overview

The project addresses a hypothetical business problem at ABC Technologies, an organisation with approximately 80 employees.

The existing leave management process relies on emails, messages and Excel spreadsheets, creating challenges such as:

- Delays in handling leave-related queries.
- Manual effort in checking leave balances.
- Limited visibility into leave information.
- Inconsistent access to leave policy information.

This project presents a functional proof of concept to improve access to leave information and reduce repetitive HR queries.

## 2. Project Objectives

- Provide employees with access to leave policy information.
- Automate individual leave balance calculations.
- Restrict employees to viewing their own leave balances.
- Reduce repetitive HR-related queries.
- Demonstrate the practical application of AI in a business workflow.

## 3. Key Features

- **Employee Authentication:** Login and logout functionality.
- **Policy Q&A:** Employees can ask questions about the company's leave policy using a locally hosted LLM.
- **Leave Balance Calculation:** Python-based deterministic calculation of CL and SL entitlement, used leave, upcoming approved leave and available balance.
- **Access Control:** Employees can access only their own leave balance.
- **Policy Safeguards:** Deterministic handling of selected unsupported or exceptional policy queries.

## 4. Technology Stack

| Technology   | Purpose                               |
| ------------ | ------------------------------------- |
| Python       | Application logic and calculations    |
| Streamlit    | User interface                        |
| Ollama       | Local LLM execution                   |
| Qwen2.5:1.5b | Policy question answering             |
| CSV          | Synthetic employee and leave datasets |
| Unittest     | Automated testing                     |

## 5. Project Structure

```text
AI_Employee_Leave_Management/
│
├── src/
│   ├── streamlit_app.py
│   ├── app.py
│   ├── access_control.py
│   ├── auth.py
│   ├── leave_calculator.py
│   ├── generate_data.py
│   └── validate_data.py
│
├── tests/
│   ├── test_access_control.py
│   ├── test_auth.py
│   └── test_leave_calculator.py
│
├── data/
│   ├── employees.csv
│   └── leave_records.csv
│
├── policy/
│   └── leave_policy.txt
│
├── documentation/
│   └── BA_Case_Study.pdf
│
├── .gitignore
└── requirements.txt
```

## 6. Business Rules

The prototype uses the following hypothetical 2026 leave policy:

- Casual Leave (CL): 12 days annually.
- Sick Leave (SL): 10 days annually.
- Only approved leave is deducted.
- Pending and rejected requests are excluded.
- Upcoming approved leave is reserved.
- Weekends are excluded from working-day calculations.
- Unused leave cannot be carried forward.
- Manager approval is required.
- Medical certificates are required for sick leave exceeding two consecutive working days.

## 7. Setup and Execution

### Prerequisites

- Python 3.12
- Conda (recommended)
- Ollama
- Qwen2.5:1.5b model

### Step 1: Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd AI_Employee_Leave_Management
```

### Step 2: Create and activate the environment

```bash
conda create -n leave_assistant python=3.12
conda activate leave_assistant
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set up Ollama

Install Ollama and download the model:

```bash
ollama pull qwen2.5:1.5b
```

Ensure Ollama is running locally.

### Step 5: Generate synthetic data (optional)

```bash
python src/generate_data.py
```

**Note:** Running this script regenerates the employee and leave CSV files.

### Step 6: Validate the datasets

```bash
python src/validate_data.py
```

### Step 7: Run the application

```bash
streamlit run src/streamlit_app.py
```

## 8. Demo Credentials

The project uses synthetic employee records for demonstration.

- Employee ID: `EMP007`
- Password: `Test@2026!`

The same demo password is generated for the synthetic employee accounts. These credentials are strictly for demonstration and must not be reused for real accounts.

## 9. Testing

The project includes automated unit tests covering:

- Leave balance calculations.
- Working-day calculations.
- Employee authentication.
- Employee-level access control.

Previously executed test suite: **22 tests passed**.

Run the tests from the project root:

```bash
python -m unittest discover -s tests -v
```

## 10. Scope and Limitations

This is a local functional proof of concept developed using hypothetical business scenarios and synthetic data.

The current prototype does not include:

- Leave application submission.
- Manager approval workflows.
- HR dashboards.
- Actual HR ticket creation or notifications.
- Integration with external HRMS or payroll systems.
- A public holiday calendar.

Leave balance calculations are handled through deterministic Python logic. The LLM is used for policy-related question answering and does not calculate leave balances.

The prototype is not production-ready and would require additional security, integration and deployment controls before organisational use.

## 11. Future Enhancements

- Implement employee leave application submission.
- Introduce manager approval workflows.
- Develop an HR dashboard.
- Integrate with HRMS platforms.
- Add notification and HR escalation mechanisms.
- Expand policy validation and testing.

---

**Project Type:** Self-Initiated Business Analyst Portfolio Project
**Domain:** HR Technology / Employee Leave Management
**Status:** Functional Proof of Concept
