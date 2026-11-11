from sqlalchemy.exc import IntegrityError

from backend.database import SessionLocal
from backend.models import (
    Company,
    User,
    Employee,
    HRCompanyAssignment,
    Policy,
    PolicyAcknowledgment
)

def expect_rejection(db, record, description):
    # Verify that PostgreSQL rejects an invalid or duplicate record.
    try:
        with db.begin_nested():
            db.add(record)
            db.flush()
    except IntegrityError:
        print(f"PASS: {description} was rejected.")
    else:
        print(f"FAIL: {description} was accepted!")

def run_tests():
    print("Starting database integrity tests...\n")

    with SessionLocal() as db:
        with db.begin_nested():
            
            # Create valid temporary test records
            company = Company(
                name = "Temporary Test Company"
            )
            db.add(company)
            db.flush()

            hr_user = User(
                email = "test_hr@example.com",
                first_name = "Test",
                last_name = "HR",
                role = "HR Administrator"
            )
            db.add(hr_user)
            db.flush()

            employee = Employee(
                company_id = company.id,
                employee_number = "TEST-001",
                first_name = "Test",
                last_name = "Employee"
            )
            db.add(employee)
            db.flush()

            policy = Policy(
                company_id = company.id,
                name = "Test Employee Handbook",
                version = "1.0"
            )
            db.add(policy)
            db.flush()

            acknoledgment = PolicyAcknowledgment(
                employee_id = employee.id,
                policy_id = policy.id
            )
            db.add(acknoledgment)
            db.flush()

            print("PASS: Valid company, user, employee, policy,")
            print("and acknowledgment records were created.\n")

            # Test 1: Duplicate employee number
            expect_rejection(
                db, 
                Employee(
                    company_id = company.id, 
                    employee_number = "TEST-001",
                    first_name = "Duplicate",
                    last_name = "Employee"
                ),
                "Duplicate employee number"
            )

            # Test 2: Employee assigned to nonexistent company
            expect_rejection(
                db,
                Employee(
                    company_id = -999999,
                    employee_number = "TEST-002",
                    first_name = "Invalid",
                    last_name = "Company"
                ),
                "Employee with nonexistent company"
            )

            # Test 3: Duplicate HR company assignment
            assignment = HRCompanyAssignment(
                hr_user_id = hr_user.id,
                company_id = company.id
            )
            db.add(assignment)
            db.flush()

            expect_rejection(
                db,
                HRCompanyAssignment(
                    hr_user_id = hr_user.id,
                    company_id = company.id
                ),
                "Duplicate HR company assignment"
            )

            # Test 4: Duplicate policy acknowledgment
            expect_rejection(
                db,
                PolicyAcknowledgment(
                    employee_id = employee.id,
                    policy_id = policy.id
                ),
                "Duplicate policy acknowledgment"
            )

            # Test 5: Duplicate user email
            expect_rejection(
                db,
                User(
                    email = hr_user.email,
                    first_name = "Duplicate",
                    last_name = "User",
                    role = "HR Representative"
                ),
                "Duplicate user email"
            )

            # Test 6: Missing required company name
            expect_rejection(
                db, 
                Company(name = None),
                "Company with missing required name"
            )

        # Closing the session rolls back the outer transaction and test records.
        print("\nAll temporary test records have been rolled back.")

if __name__ == "__main__":
    run_tests()