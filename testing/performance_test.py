# Performance Test
import time
import pytest

from fastapi.testclient import TestClient
from backend.main import app
from backend.database import SessionLocal
from backend.models import User 
from backend.permissions import get_current_user, HR_ADMIN
from testing.results.results_recorder import record_result, record_performance_result
from concurrent.futures import ThreadPoolExecutor

client = TestClient(app)
NUM_RUNS = 50

def make_request():
    request_start = time.perf_counter()
        
    try:
        response = client.get("/companies")
        duration_ms = (time.perf_counter() - request_start) * 1000

        return duration_ms, response.status_code
        
    except Exception as e:
        duration_ms = (time.perf_counter() - request_start) * 1000
        print(f"Request failed: {e}")

        return duration_ms, None

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_seq_api_perf(run):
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

        request_results = []

        for i in range(15):
            request_results.append(make_request())

        response_times = []

        for i, (duration_ms, status_code) in enumerate(request_results):
            record_performance_result("Sequential", run + 1, i + 1, "/companies", status_code, duration_ms)
            response_times.append(duration_ms)
            records_checked += 1

        assert all(status_code == 200 for _, status_code in request_results)
        
        average_ms = sum(response_times) / len(response_times)

        print(f"\nSequential average response time: {average_ms:.2f} ms")
        print(f"Minimum response time: {min(response_times):.2f} ms")
        print(f"Maximum response time: {max(response_times):.2f} ms")

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Performance", "Sequential API Performance", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Performance", "Sequential API Performance", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()

@pytest.mark.parametrize("run", range(NUM_RUNS))
def test_conc_api_perf(run):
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

        with ThreadPoolExecutor(max_workers = 3) as executor:
            request_results = list(executor.map(
                lambda _: make_request(), range(15)
            ))

        response_times = []
        for i, (duration_ms, status_code) in enumerate(request_results):
            record_performance_result("Concurrent", run + 1, i + 1, "/companies", status_code, duration_ms)
            response_times.append(duration_ms)
            records_checked += 1

        average_ms = sum(response_times) / len(response_times)

        assert all(status_code == 200 for _, status_code in request_results)

        print(f"\nConcurrent average response time: {average_ms:.2f} ms")
        print(f"Minimum response time: {min(response_times):.2f} ms")
        print(f"Maximum response time: {max(response_times):.2f} ms")

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Performance", "Concurrent API Performance", "Fail", duration_ms, records_checked)
        raise
    else:
        duration_ms = (time.perf_counter() - start_time) * 1000
        record_result("Performance", "Concurrent API Performance", "Pass", duration_ms, records_checked)

    finally:
        app.dependency_overrides.pop(get_current_user, None)
        db.close()