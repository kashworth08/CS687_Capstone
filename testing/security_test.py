# Security test
import time
import pytest

from fastapi.testclient import TestClient
from backend.main import app
from backend.database import SessionLocal
from backend.models import User
from backend.permissions import get_current_user, EMPLOYEE, BUSINESS_MANAGER, HR_ADMIN
from testing.results.results_recorder import record_result

client = TestClient(app)

NUM_RUNS = 50

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_employee_cant_access_hr_employees(run):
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

        response = client.get("/employees")

        assert response.status_code == 403

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Employee HR Data Restriction", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Employee HR Data Restriction", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_manager_cant_access_hr_employees(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    try:
        manager = db.query(User).filter(
            User.role == BUSINESS_MANAGER
        ).first()

        assert manager is not None

        def override_current_user():
            return manager

        app.dependency_overrides[get_current_user] = override_current_user

        response = client.get("/employees")

        assert response.status_code == 403

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Manager HR Data Restriction", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Manager HR Data Restriction", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_manager_cant_publish_other_company_policy(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    try:
        manager = db.query(User).filter(
            User.role == BUSINESS_MANAGER
        ).first()

        assert manager is not None

        def override_current_user():
            return manager

        app.dependency_overrides[get_current_user] = override_current_user

        response = client.patch("/policies/16/publish")

        assert response.status_code == 403
        assert response.json()["detail"] == "You can only publish policies for your own company."

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Manager Policy Publishing Restriction", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Manager Policy Publishing Restriction", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_manager_cant_assign_other_company_policy(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    try:
        manager = db.query(User).filter(
            User.role == BUSINESS_MANAGER
        ).first()

        assert manager is not None

        def override_current_user():
            return manager

        app.dependency_overrides[get_current_user] = override_current_user

        response = client.post("/policies/16/assign", json = [13])

        assert response.status_code == 403
        assert response.json()["detail"] == "You can only assign policies for your own company."

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Manager Policy Assigning Restriction", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Manager Policy Assigning Restriction", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_hr_admin_cant_acknowledge_policy(run):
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

        response = client.post("/my-policies/11/acknowledge")

        assert response.status_code == 403

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "HR Admin Acknowledging Restriction", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "HR Admin Acknowledging Restriction", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_employee_cant_publish_policy(run):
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

        response = client.patch("/policies/17/publish")

        assert response.status_code == 403

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Employee Policy Publishing Restriction", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Employee Policy Publishing Restriction", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_employee_cant_assign_policy(run):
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

        response = client.post("/policies/17/assign", json = [12])

        assert response.status_code == 403

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Employee Policy Assigning Restriction", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Employee Policy Assigning Restriction", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_unauth_my_policy_access(run):
    start_time = time.perf_counter()
    records_checked = 0

    try:

        response = client.get("/my-policies")

        assert response.status_code in [401, 403]

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Unauth Employee Policy Access", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Security", "Unauth Employee Policy Access", "Pass", duration_ms, records_checked)
