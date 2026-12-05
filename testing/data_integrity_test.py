# Data integrity test 
import time
import pytest

from backend.models import Company, Employee, Policy
from backend.database import SessionLocal
from testing.results.results_recorder import record_result

NUM_RUNS = 50

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_company_data(run):
    db = SessionLocal()
    start_time = time.perf_counter()
    records_checked = 0

    try:
        companies = db.query(Company).all()
        records_checked = len(companies)

        assert len(companies) > 0

        for company in companies:
            assert company.id is not None
            assert company.name is not None
            assert company.name != ""

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Data Integrity", "Company Data", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Data Integrity", "Company Data", "Pass", duration_ms, records_checked)
            
    finally:
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_employee_data(run):
    db = SessionLocal()
    start_time = time.perf_counter()
    records_checked = 0

    try:
        employees = db.query(Employee).all()
        records_checked = len(employees)

        assert len(employees) > 0

        for employee in employees:
            assert employee.id is not None
            assert employee.employee_number is not None
            assert employee.employee_number != ""
            assert employee.company_id is not None

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Data Integrity", "Employee Data", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Data Integrity", "Employee Data", "Pass", duration_ms, records_checked)
        
    finally:
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_employee_company_relationship(run):
    db = SessionLocal()
    start_time = time.perf_counter()
    records_checked = 0

    try:
        employees = db.query(Employee).all()
        records_checked = len(employees)

        assert len(employees) > 0

        for employee in employees:
            company = db.query(Company).filter(
                Company.id == employee.company_id
            ).first()

            assert company is not None

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Data Integrity", "Employee-Company Relationship", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Data Integrity", "Employee-Company Relationship", "Pass", duration_ms, records_checked)
            
    finally:
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_policy_data(run):
    db = SessionLocal()
    start_time = time.perf_counter()
    records_checked = 0

    try:
        policies = db.query(Policy).all()
        records_checked = len(policies)

        assert len(policies) > 0

        for policy in policies:
            company = db.query(Company).filter(
                Company.id == policy.company_id
            ).first()

            assert policy.id is not None
            assert policy.name is not None
            assert policy.name != ""
            assert company is not None
            assert policy.status in ["Draft", "Published"]

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Data Integrity", "Policy Data", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Data Integrity", "Policy Data", "Pass", duration_ms, records_checked)
            
    finally:
        db.close()