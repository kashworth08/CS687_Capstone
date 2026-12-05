# Functional Test
import time
import pytest

from fastapi.testclient import TestClient
from backend.main import app
from backend.database import SessionLocal
from backend.permissions import get_current_user, HR_ADMIN, HR_REP, BUSINESS_MANAGER, EMPLOYEE
from backend.models import User, Employee, Policy, PolicyAssignment, PolicyAcknowledgment
from testing.results.results_recorder import record_result

client = TestClient(app)
NUM_RUNS = 50

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_companies_unauthorized(run):
    start_time = time.perf_counter()
    records_checked = 0

    try:
        response = client.get("/companies")
        records_checked = 1

        assert response.status_code in [401, 403]

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Companies Unauthorized", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Companies Unauthorized", "Pass", duration_ms, records_checked)

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_companies_hr_admin(run):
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
        for company in response.json():
            assert company["company_id"] is not None
            assert company["name"] != ""

        records_checked = len(response.json())

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Companies HR Administrator", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Companies HR Administrator", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()
        
@ pytest.mark.parametrize("run", range(NUM_RUNS))
def test_companies_hr_rep(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    try:
        hr_rep = db.query(User).filter(
            User.role == HR_REP
        ).first()

        assert hr_rep is not None

        def override_current_user():
            return hr_rep
        
        app.dependency_overrides[get_current_user] = override_current_user

        response = client.get("/companies")

        assert response.status_code == 200
        for company in response.json():
            assert company["company_id"] is not None
            assert company["name"] != ""

        records_checked = len(response.json())

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Companies HR Rep", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Companies HR Rep", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@ pytest.mark.parametrize("run", range(NUM_RUNS))
def test_companies_manager(run):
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

        response = client.get("/companies")

        assert response.status_code == 403
        assert "detail" in response.json()

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Companies Manager", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Companies Manager", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@ pytest.mark.parametrize("run", range(NUM_RUNS))
def test_companies_employee(run):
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

        response = client.get("/companies")

        assert response.status_code == 403
        assert "detail" in response.json()

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Companies Employee", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Companies Employee", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@ pytest.mark.parametrize("run", range(NUM_RUNS))
def test_employees_unauthorized(run):
    start_time = time.perf_counter()
    records_checked = 0

    try:
        response = client.get("/employees")
        records_checked = 1

        assert response.status_code in [401, 403]

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Employees Unauthorized", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Employees Unauthorized", "Pass", duration_ms, records_checked)

@ pytest.mark.parametrize("run", range(NUM_RUNS))
def test_employees_hr_admin(run):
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
        for employee in response.json():
            assert employee["employee_id"] is not None
            assert employee["company_id"] is not None
            assert employee["employee_number"] != ""
            assert employee["first_name"] is not None
            assert employee["last_name"] is not None

        records_checked = len(response.json())

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Employees HR Administrator", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Employees HR Administrator", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()
        
@ pytest.mark.parametrize("run", range(NUM_RUNS))
def test_employees_hr_rep(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    try:
        hr_rep = db.query(User).filter(
            User.role == HR_REP
        ).first()

        assert hr_rep is not None

        def override_current_user():
            return hr_rep
        
        app.dependency_overrides[get_current_user] = override_current_user

        response = client.get("/employees")

        assert response.status_code == 200
        for employee in response.json():
            assert employee["employee_id"] is not None
            assert employee["company_id"] is not None
            assert employee["employee_number"] != ""
            assert employee["first_name"] is not None
            assert employee["last_name"] is not None

        records_checked = len(response.json())

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Employees HR Rep", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Employees HR Rep", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@ pytest.mark.parametrize("run", range(NUM_RUNS))
def test_employees_manager(run):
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
        assert "detail" in response.json()

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Employees Manager", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Employees Manager", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@ pytest.mark.parametrize("run", range(NUM_RUNS))
def test_employees_employee(run):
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
        assert "detail" in response.json()

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Employees Employee", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Employees Employee", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@ pytest.mark.parametrize("run", range(NUM_RUNS))
def test_policies_unauthorized(run):
    start_time = time.perf_counter()
    records_checked = 0

    try:
        response = client.get("/policies")
        records_checked = 1

        assert response.status_code in [401, 403]

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Policies Unauthorized", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Policies Unauthorized", "Pass", duration_ms, records_checked)

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_policies_hr_admin(run):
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
        for policy in response.json():
            assert policy["policy_id"] is not None
            assert policy["company_id"] is not None
            assert policy["name"] != ""
            assert policy["status"] in ["Draft", "Published"]

        records_checked = len(response.json())

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Policies HR Administrator", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Policies HR Administrator", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()
        
@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_policies_hr_rep(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    try:
        hr_rep = db.query(User).filter(
            User.role == HR_REP
        ).first()

        assert hr_rep is not None

        def override_current_user():
            return hr_rep
        
        app.dependency_overrides[get_current_user] = override_current_user

        response = client.get("/policies")

        assert response.status_code == 200
        for policy in response.json():
            assert policy["policy_id"] is not None
            assert policy["company_id"] is not None
            assert policy["name"] != ""
            assert policy["status"] in ["Draft", "Published"]

        records_checked = len(response.json())

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Policies HR Rep", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Policies HR Rep", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_policies_manager(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    try:
        manager = db.query(User).filter(
            User.role == BUSINESS_MANAGER
        ).first()

        assert manager is not None

        manager_employee = db.query(Employee).filter(
            Employee.user_id == manager.id,
            Employee.is_active == True
        ).first()

        assert manager_employee is not None

        def override_current_user():
            return manager
        
        app.dependency_overrides[get_current_user] = override_current_user

        response = client.get("/policies")

        assert response.status_code == 200
        for policy in response.json():
            assert policy["company_id"] == manager_employee.company_id

        records_checked = len(response.json())

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Policies Manager", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Policies Manager", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_policies_employee(run):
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

        response = client.get("/policies")

        assert response.status_code == 403
        assert "detail" in response.json()

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Policies Employee", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Policies Employee", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_publish_policy_already_published(run):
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

        response = client.patch("/policies/4/publish")

        assert response.status_code == 400
        assert response.json()["detail"] == "Policy is already published."

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy Already Published", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy Already Published", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_publish_policy_not_found(run):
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

        response = client.patch("/policies/9999/publish")

        assert response.status_code == 404
        assert response.json()["detail"] == "Policy not found."

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy Not Found", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy Not Found", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_publish_policy_employee(run):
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

        response = client.patch("/policies/4/publish")

        assert response.status_code == 403
        assert "detail" in response.json()

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy Employee", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy Employee", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_publish_policy_manager_isolation(run):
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
        record_result("Functional", "Publish Policy Manager Isolation", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy Manager Isolation", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_publish_policy_unauthorized(run):
    start_time = time.perf_counter()
    records_checked = 0

    try:

        response = client.patch("/policies/9999/publish")

        assert response.status_code in [401, 403]

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy Unauthorized", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy Unauthorized", "Pass", duration_ms, records_checked)

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_publish_policy_hr_admin_success(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    policy = None
    original_status = None
    published_at_before = None

    try:
        hr_admin = db.query(User).filter(
            User.role == HR_ADMIN
        ).first()

        assert hr_admin is not None

        policy = db.query(Policy).filter(
            Policy.id == 16
        ).first()

        assert policy is not None

        original_status = policy.status

        published_at_before = policy.published_at

        policy.status = "Draft"
        policy.published_at = None
        db.commit()

        def override_current_user():
            return hr_admin

        app.dependency_overrides[get_current_user] = override_current_user

        response = client.patch("/policies/16/publish")

        assert response.status_code == 200
        assert response.json()["policy_id"] == 16
        assert response.json()["status"] == "Published"
        assert response.json()["published_at"] is not None

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy HR Admin", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy HR Admin", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        try:
            if policy is not None and original_status is not None:
                db.rollback()
                db.refresh(policy)
                policy.status = original_status
                policy.published_at = published_at_before
                db.commit()
        finally:
            db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_publish_policy_manager_success(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    policy = None
    original_status = None
    published_at_before = None

    try:
        manager = db.query(User).filter(
            User.role == BUSINESS_MANAGER
        ).first()

        assert manager is not None

        policy = db.query(Policy).filter(
            Policy.id == 17
        ).first()

        assert policy is not None

        original_status = policy.status

        published_at_before = policy.published_at

        policy.status = "Draft"
        policy.published_at = None
        db.commit()

        def override_current_user():
            return manager

        app.dependency_overrides[get_current_user] = override_current_user

        response = client.patch("/policies/17/publish")

        assert response.status_code == 200
        assert response.json()["policy_id"] == 17
        assert response.json()["status"] == "Published"
        assert response.json()["published_at"] is not None

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy Manager", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Publish Policy Manager", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        try:
            if policy is not None and original_status is not None:
                db.rollback()
                db.refresh(policy)
                policy.status = original_status
                policy.published_at = published_at_before
                db.commit()
        finally:
            db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_assign_draft_policy(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    policy = None
    policy_status_before = None
    policy_published_at_before = None

    try:
        hr_admin = db.query(User).filter(
            User.role == HR_ADMIN
        ).first()

        assert hr_admin is not None

        policy = db.query(Policy).filter(
            Policy.id == 17
        ).first()

        assert policy is not None

        policy_status_before = policy.status
        policy_published_at_before = policy.published_at

        policy.status = "Draft"
        policy.published_at = None
        db.commit()

        assert policy.status == "Draft"

        def override_current_user():
            return hr_admin

        app.dependency_overrides[get_current_user] = override_current_user

        PolicyAssignment.policy_id == 17;
        PolicyAssignment.employee_id == 12;

        response = client.post("/policies/17/assign", json=[12])

        assert response.status_code == 400
        assert response.json()["detail"] == "Only published policies can be assigned."

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Assign Draft Policy", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Assign Draft Policy", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)

        try:
            if policy is not None and policy_status_before is not None:
                db.rollback()
                db.refresh(policy)
                policy.status = policy_status_before
                policy.published_at = policy_published_at_before
                db.commit()
        finally:
            db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_assign_published_policy(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    assignment = None
    assignment_cleanup = False

    try:
        hr_admin = db.query(User).filter(
            User.role == HR_ADMIN
        ).first()

        assert hr_admin is not None

        policy = db.query(Policy).filter(
            Policy.id == 16
        ).first()

        assert policy is not None
        assert policy.status == "Published"

        assignment = db.query(PolicyAssignment).filter(
            PolicyAssignment.policy_id == 16,
            PolicyAssignment.employee_id == 13
        ).first()

        assert assignment is None

        def override_current_user():
            return hr_admin

        app.dependency_overrides[get_current_user] = override_current_user

        assignment_cleanup = True

        response = client.post("/policies/16/assign", json=[13])

        assert response.status_code == 200
        assert response.json()["policy_id"] == 16
        assert response.json()["assigned_employee_ids"] == [13]
        assert response.json()["total_assigned"] == 1

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Assign Published Policy", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Assign Published Policy", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)

        try:
            if assignment_cleanup:
                db.rollback()
                assignment = db.query(PolicyAssignment).filter(
                    PolicyAssignment.policy_id == 16,
                    PolicyAssignment.employee_id == 13
                ).first()

                if assignment is not None:
                    db.delete(assignment)
                    db.commit()
        finally:
            db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_assign_employee_wrong_company(run):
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

        response = client.post("/policies/16/assign", json=[12])

        assert response.status_code == 400
        assert response.json()["detail"] == "One or more employees are invalid or do not belong to this company."

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Assign Employee Wrong Company", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Assign Employee Wrong Company", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_assign_policy_manager_isolation(run):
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

        response = client.post("/policies/16/assign", json=[13])

        assert response.status_code == 403
        assert response.json()["detail"] == "You can only assign policies for your own company."

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Assign Policy Manager Isolation", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Assign Policy Manager Isolation", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_assign_policy_employee(run):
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

        response = client.post("/policies/16/assign", json=[13])

        assert response.status_code == 403
        assert "detail" in response.json()

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Assign Policy Employee", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Assign Policy Employee", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_assign_policy_unauthorized(run):
    start_time = time.perf_counter()
    records_checked = 0

    try:

        response = client.post("/policies/16/assign", json = [13])

        assert response.status_code in [401, 403]

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Assign Policy Unauthorized", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Assign Policy Unauthorized", "Pass", duration_ms, records_checked)

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_acknowledge_already_acknowledged(run):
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

        response = client.post("/my-policies/1/acknowledge")

        assert response.status_code == 400
        assert response.json()["detail"] == "This policy has already been acknowledged."

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Acknowledge Already Acknowledged", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Acknowledge Already Acknowledged", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_acknowledge_unassigned_policy(run):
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

        response = client.post("/my-policies/99999/acknowledge")

        assert response.status_code == 404
        assert response.json()["detail"] == "Policy assignment not found."

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Acknowledge Unassigned Policy", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Acknowledge Unassigned Policy", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_acknowledge_hr_admin(run):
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

        response = client.post("/my-policies/1/acknowledge")

        assert response.status_code == 403
       
        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Acknowledge Policy HR Admin", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Acknowledge Policy HR Admin", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_acknowledge_policy_unauthorized(run):
    start_time = time.perf_counter()
    records_checked = 0

    try:

        response = client.post("/my-policies/1/acknowledge")

        assert response.status_code in [401, 403]

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Acknowledge Policy Unauthorized", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Acknowledge Policy Unauthorized", "Pass", duration_ms, records_checked)

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_acknowledge_success(run):
    start_time = time.perf_counter()
    records_checked = 0
    db = SessionLocal()

    acknowledge = None
    acknowledge_cleanup = False

    try:
        employee = db.query(User).filter(
            User.role == EMPLOYEE,
        ).first()

        assert employee is not None

        employee_record = db.query(Employee).filter(
            Employee.user_id == employee.id
        ).first()

        assert employee_record is not None

        assignment = db.query(PolicyAssignment).filter(
            PolicyAssignment.id == 11,
        ).first()

        assert assignment is not None
        assert assignment.employee_id == employee_record.id

        policy = db.query(Policy).filter(
            Policy.id == assignment.policy_id
        ).first()

        assert policy is not None
        assert policy.status == "Published"

        acknowledge = db.query(PolicyAcknowledgment).filter(
            PolicyAcknowledgment.assignment_id == 11
        ).first()

        assert acknowledge is None

        def override_current_user():
            return employee

        app.dependency_overrides[get_current_user] = override_current_user

        acknowledge_cleanup = True

        response = client.post("/my-policies/11/acknowledge")

        assert response.status_code == 200
        
        data = response.json()

        assert data["message"] == "Policy acknowledged successfully."
        assert data["assignment_id"] == 11
        assert data["acknowledged_version"] == "1"
        assert data["acknowledged_at"] is not None

        records_checked = 1

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Acknowledge Success", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Functional", "Acknowledge Success", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        
        try:
            if acknowledge_cleanup:
                db.rollback()
                acknowledge = db.query(PolicyAcknowledgment).filter(
                    PolicyAcknowledgment.assignment_id == 11
                ).first()

                if acknowledge is not None:
                    db.delete(acknowledge)
                    db.commit()
        finally:
            db.close()