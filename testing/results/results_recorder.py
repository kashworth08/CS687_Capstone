# Recording results from tests

import csv
from pathlib import Path 
from datetime import datetime, timezone

RESULTS_DIR = Path(__file__).parent / "results"
RESULTS_DIR.mkdir(parents = True, exist_ok = True)

RESULTS_FILE = RESULTS_DIR / "test_results.csv"
PERFORMANCE_RESULTS_FILE = RESULTS_DIR / "performance_results.csv"

HEADERS = [
    "timestamp",
    "category",
    "test_name",
    "result",
    "duration_ms",
    "records_checked"
]

PERFORMANCE_HEADERS = [
    "timestamp",
    "mode",
    "run",
    "request_number",
    "endpoint",
    "status_code",
    "response_time_ms"
]

def record_result(category, test_name, result, duration_ms, records_checked):
    new_file = not RESULTS_FILE.exists() or RESULTS_FILE.stat().st_size == 0
    with open(RESULTS_FILE, "a", newline = "", encoding = "utf-8") as file:
        writer = csv.DictWriter(file,fieldnames = HEADERS)
        if new_file: 
            writer.writeheader()
        writer.writerow({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "category": category,
            "test_name": test_name,
            "result": result,
            "duration_ms": duration_ms,
            "records_checked": records_checked
        })

def record_performance_result(mode, run, request_number, endpoint, status_code, response_time_ms):
    new_file = not PERFORMANCE_RESULTS_FILE.exists() or PERFORMANCE_RESULTS_FILE.stat().st_size == 0
    with open(PERFORMANCE_RESULTS_FILE, "a", newline = "", encoding = "utf-8") as file:
        writer = csv.DictWriter(file,fieldnames = PERFORMANCE_HEADERS)
        if new_file: 
            writer.writeheader()
        writer.writerow({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "mode": mode,
            "run": run,
            "request_number": request_number,
            "endpoint": endpoint,
            "status_code": status_code,
            "response_time_ms": response_time_ms
        })