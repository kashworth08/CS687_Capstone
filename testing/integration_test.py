# Integration Test
import time
import pytest

from fastapi.testclient import TestClient
from backend.main import app
from backend.database import SessionLocal
from backend.models import User, Policy, Employee, PolicyAssignment, PolicyAcknowledgment, Company
from backend.permissions import get_current_user, EMPLOYEE, BUSINESS_MANAGER, HR_ADMIN
from testing.results.results_recorder import record_result

client = TestClient(app)
NUM_RUNS = 50

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_policy_api_db_consistency(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    try:
        hr_admin = db.query(User).filter(
            User.role == HR_ADMIN
        ).first()

        assert hr_admin is not None

        def override_current_user():
            return hr_admin

        app.dependency_overrides[get_current_user] = override_current_user

        response = client.get("/policies")

        assert response.status_code == 200

        api_policies = response.json()
        db_policies = db.query(Policy).filter(
            Policy.is_active == True
        ).all()

        assert len(api_policies) == len(db_policies)

        api_policy_ids = {
            policy["policy_id"] for policy in api_policies
        }
        db_policy_ids = {
            policy.id for policy in db_policies
        }

        assert api_policy_ids == db_policy_ids

        records_checked = len(db_policies)

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Integration", "Policy API Database Consistency", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Integration", "Policy API Database Consistency", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_employee_api_db_consistency(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    try:
        hr_admin = db.query(User).filter(
            User.role == HR_ADMIN
        ).first()

        assert hr_admin is not None

        def override_current_user():
            return hr_admin

        app.dependency_overrides[get_current_user] = override_current_user

        response = client.get("/employees")

        assert response.status_code == 200

        api_employees = response.json()
        db_employees = db.query(Employee).filter(
            Employee.is_active == True
        ).all()

        assert len(api_employees) == len(db_employees)

        api_employee_ids = {
            employee["employee_id"] for employee in api_employees
        }
        db_employee_ids = {
            employee.id for employee in db_employees
        }

        assert api_employee_ids == db_employee_ids

        records_checked = len(db_employees)

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Integration", "Employee API Database Consistency", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Integration", "Employee API Database Consistency", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_policy_assignment_api_db_consistency(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    try:
        employee = db.query(User).filter(
            User.role == EMPLOYEE
        ).first()

        assert employee is not None

        def override_current_user():
            return employee

        app.dependency_overrides[get_current_user] = override_current_user

        response = client.get("/my-policies")

        assert response.status_code == 200

        api_assignments = response.json()
        db_assignments = db.query(PolicyAssignment).join(
            Employee, PolicyAssignment.employee_id == Employee.id
        ).filter(
            Employee.user_id == employee.id
        ).all()

        api_assignment_ids = {
            assignment["assignment_id"] for assignment in api_assignments
        }
        db_assignment_ids = {
            assignment.id for assignment in db_assignments
        }

        assert api_assignment_ids == db_assignment_ids

        records_checked = len(db_assignments)

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Integration", "Policy Assignment API Database Consistency", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Integration", "Policy Assignment API Database Consistency", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_policy_acknowledge_api_db_consistency(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    try:
        employee = db.query(User).filter(
            User.role == EMPLOYEE
        ).first()

        assert employee is not None

        def override_current_user():
            return employee

        app.dependency_overrides[get_current_user] = override_current_user

        response = client.get("/my-policies")

        assert response.status_code == 200

        api_assignments = response.json()
        db_assignments = db.query(PolicyAssignment).filter(
            PolicyAssignment.id == 1
        ).first()

        assert db_assignments is not None

        acknowledgment = db.query(PolicyAcknowledgment).filter(
            PolicyAcknowledgment.assignment_id == 1
        ).first()

        assert acknowledgment is not None
        assert db_assignments.employee.user_id == employee.id
        assert acknowledgment.acknowledged_version == db_assignments.assigned_version
        assert acknowledgment.acknowledged_at is not None

        api_assignments = next(
            (
                assignment for assignment in api_assignments if assignment["assignment_id"] == 1
            ),
            None
        )

        assert api_assignments is not None
        assert api_assignments["acknowledged"] is True

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Integration", "Policy Acknowledged API Database Consistency", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Integration", "Policy Acknowledged API Database Consistency", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_company_api_db_consistency(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    try:
        hr_admin = db.query(User).filter(
            User.role == HR_ADMIN
        ).first()

        assert hr_admin is not None

        def override_current_user():
            return hr_admin

        app.dependency_overrides[get_current_user] = override_current_user

        response = client.get("/companies")

        assert response.status_code == 200

        api_companies = response.json()
        db_companies = db.query(Company).filter(
            Company.is_active == True
        ).all()

        assert len(api_companies) == len(db_companies)

        api_company_ids = {
            company["company_id"] for company in api_companies
        }
        db_company_ids = {
            company.id for company in db_companies
        }

        assert api_company_ids == db_company_ids

        records_checked = len(db_companies)

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Integration", "Company API Database Consistency", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Integration", "Company API Database Consistency", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()