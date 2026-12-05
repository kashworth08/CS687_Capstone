from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Body
from backend.auth import verify_microsoft_token
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import User, Company, Employee, Policy, PolicyAssignment, PolicyAcknowledgment
from backend.permissions import get_current_user, require_roles, HR_ADMIN, HR_REP, BUSINESS_MANAGER, EMPLOYEE
from pathlib import Path
from uuid import uuid4
from datetime import datetime,timezone

app = FastAPI(
    title = "HR Management System API",
    description = "Backend API for managing HR consulting clients and employees.",
    version = "1.0.0"
)

UPLOAD_DIR = Path("uploads/policies")
UPLOAD_DIR.mkdir(parents = True, exist_ok = True)

app.add_middleware(
    CORSMiddleware,
    allow_origins = [
        "https://redesigned-telegram-v6grgpw5vp9x2xxwq-5173.app.github.dev"
    ],
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"]
)

@app.get("/")
def root():
    return {
        "message": "HR Management System API is running",
        "status": "success"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

@app.get("/protected")
def protected_route(
    microsoft_user = Depends(verify_microsoft_token),
    db: Session = Depends(get_db)
    ):
    microsoft_id = microsoft_user.get("oid")
    email = microsoft_user.get("preferred_username")

    user = db.query(User).filter(
        User.microsoft_id == microsoft_id
    ).first()
    if not user:
        return {
            "message": "Microsoft authentication successful, but no HR account exists yet.",
            "name": microsoft_user.get("name"),
            "email": email,
            "user_id": microsoft_id
        }

    return {
        "message": "Microsoft authentication and database lookup successful!",
        "name": f"{user.first_name} {user.last_name}",
        "email": user.email,
        "role": user.role,
        "user_id": user.id
    }

@app.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    employee_info = None

    if current_user.employee: 
        employee = current_user.employee

        employee_info = {
            "employee_id": employee.id,
            "company_id": employee.company_id,
            "employee_number": employee.employee_number,
            "job_title": employee.job_title,
            "department": employee.department,
            "hire_date": employee.hire_date,
            "is_active": employee.is_active
        }
    
    return {
        "user_id": current_user.id,
        "first_name": current_user.first_name,
        "last_name": current_user.last_name,
        "email": current_user.email,
        "role": current_user.role,
        "employee_info": employee_info
    }

@app.get("/hr-representatives")
def get_hr_representatives(
    current_user: User = Depends(require_roles(HR_ADMIN)),
    db: Session = Depends(get_db)
):
    representatives = db.query(User).filter(
        User.role == "HR Representative",
        User.is_active == True
    ).all()

    return [
        {
            "user_id": rep.id,
            "first_name": rep.first_name,
            "last_name": rep.last_name,
            "email": rep.email
        }
        for rep in representatives
    ]

@app.get("/companies")
def get_companies(
    current_user: User = Depends(require_roles(HR_ADMIN,HR_REP)),
    db: Session = Depends(get_db)
):
    companies = db.query(Company).filter(
        Company.is_active == True
    ).all()

    return [
        {
            "company_id": company.id,
            "name": company.name,
            "industry": company.industry,
            "address": company.address,
            "phone": company.phone
        }
        for company in companies
    ]

@app.get("/employees")
def get_all_employees(
    current_user: User = Depends(require_roles(HR_ADMIN,HR_REP)),
    db: Session = Depends(get_db)
):
    employees = db.query(Employee).join(Company).filter(
        Employee.is_active == True,
        Company.is_active == True
    ).all()

    return [
        {
            "employee_id": employee.id,
            "company_id": employee.company_id,
            "company_name": employee.company.name,
            "employee_number": employee.employee_number,
            "first_name": employee.first_name,
            "last_name": employee.last_name,
            "email": employee.email,
            "job_title": employee.job_title,
            "department": employee.department,
            "hire_date": employee.hire_date
        }
        for employee in employees
    ]


@app.get("/my-company")
def get_my_company(
    current_user: User = Depends(require_roles(BUSINESS_MANAGER)),
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id,
        Employee.is_active == True
    ).first()

    if not employee:
        raise HTTPException(
            status_code = 404,
            detail = "No active employee record is linked to this accound."
        )

    company = db.query(Company).filter(
        Company.id == employee.company_id,
        Company.is_active == True
    ).first()

    if not company:
        raise HTTPException(
            status_code = 404,
            detail = "Company not found."
        )

    return {
            "company_id": company.id,
            "name": company.name,
            "industry": company.industry,
            "address": company.address,
            "phone": company.phone
        }
    

@app.get("/my-company/employees")
def get_my_company_employees(
    current_user: User = Depends(require_roles(BUSINESS_MANAGER)),
    db: Session = Depends(get_db)
):
    manager = db.query(Employee).filter(
        Employee.user_id == current_user.id,
        Employee.is_active == True
    ).first()

    if not manager:
        raise HTTPException(
            status_code = 404,
            detail = "No active employee record is linked to this account."
        )

    employees = db.query(Employee).filter(
        Employee.company_id == manager.company_id,
        Employee.is_active == True
    ).all()

    return [
        {
            "employee_id": employee.id,
            "employee_number": employee.employee_number,
            "first_name": employee.first_name,
            "last_name": employee.last_name,
            "email": employee.email,
            "job_title": employee.job_title,
            "department": employee.department,
            "hire_date": employee.hire_date
        }
        for employee in employees
    ]
@app.get("/policies")
def get_policies(
    current_user: User = Depends(require_roles(HR_ADMIN, HR_REP, BUSINESS_MANAGER)),
    db: Session = Depends(get_db)
):
    policies_query = db.query(
        Policy, 
        Company.name.label("company_name")
        ).join(
            Company,
            Policy.company_id == Company.id
        ).filter(
        Policy.is_active == True
    )

    if current_user.role == BUSINESS_MANAGER:
        manager = db.query(Employee).filter(
            Employee.user_id == current_user.id,
            Employee.is_active == True
        ).first()

        if not manager:
            raise HTTPException(
                status_code = 404,
                detail = "No active employee record is linked to this account."
                )

        policies_query = policies_query.filter(
            Policy.company_id == manager.company_id
        )

    policies = policies_query.order_by(
        Policy.created_at.desc()
    ).all()

    return [
        {
            "policy_id": policy.id,
            "company_id": policy.company_id,
            "company_name": company_name,
            "name": policy.name,
            "description": policy.description,
            "version": policy.version,
            "file_name": policy.file_name,
            "status": policy.status,
            "effective_date": policy.effective_date,
            "published_at": policy.published_at,
            "created_at": policy.created_at
        }
        for policy, company_name in policies
    ]

@app.delete("/policies/{policy_id}")
def delete_policy(
    policy_id: int,
    current_user: User = Depends(require_roles(
        HR_ADMIN, HR_REP, BUSINESS_MANAGER
    )),
    db: Session = Depends(get_db)
):
    policy = db.query(Policy).filter(
        Policy.id == policy_id,
        Policy.is_active == True
    ).first()

    if not policy:
        raise HTTPException(
            status_code = 404,
            detail = "Policy not found."
        )

    if current_user.role == BUSINESS_MANAGER:
        manager = db.query(Employee).filter(
            Employee.user_id == current_user.id,
            Employee.is_active == True
        ).first()

        if not manager:
            raise HTTPException(
                status_code = 404,
                detail = "No active employee record is linked to this account."
            )

        if policy.company_id != manager.company_id:
            raise HTTPException(
                status_code = 403,
                detail = "You can only delete policies for your own company."
            )

    existing_assignments = db.query(PolicyAssignment).filter(
        PolicyAssignment.policy_id == policy.id 
    ).first()

    if existing_assignments:
        raise HTTPException(
            status_code = 400,
            detail = "Policies with employee assignments cannot be deleted."
        )

    policy.is_active = False

    db.commit()

    return {
        "message": "Policy deleted successfully.",
        "policy_id": policy.id
    }

@app.post("/policies")
def create_policy(
    name: str = Form(...),
    version: str = Form(...),
    company_id: int | None = Form(None),
    description: str | None = Form(None),
    pdf_file: UploadFile = File(...),
    current_user: User = Depends(
        require_roles(HR_ADMIN, HR_REP, BUSINESS_MANAGER)
    ),
    db: Session = Depends(get_db)
):
    if current_user.role == BUSINESS_MANAGER:
        manager = db.query(Employee).filter(
            Employee.user_id == current_user.id,
            Employee.is_active == True
        ).first()

        if not manager:
            raise HTTPException(
                status_code = 404,
                detail = "No active employee record is linked to this account."
            )

        company_id = manager.company_id

    if not company_id:
        raise HTTPException(
            status_code = 400,
            detail = "A company must be selected."
        )

    company = db.query(Company).filter(
        Company.id == company_id,
        Company.is_active == True
    ).first()

    if not company:
        raise HTTPException(
            status_code = 404,
            detail = "Company not found or inactive."
        )

    if not pdf_file.filename or Path(pdf_file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code = 400,
            detail = "Only PDF files are allowed."
        )

    pdf_contents = pdf_file.file.read(10 * 1024 * 1024 + 1)

    if len(pdf_contents) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code = 400,
            detail = "PDF file cannot exceed 10 MB."
        )

    if not pdf_contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code = 400,
            detail = "The uploaded file is not a valid PDF."
        )

    stored_filename = f"{uuid4()}.pdf"
    file_path = UPLOAD_DIR / stored_filename
    file_path.write_bytes(pdf_contents)

    new_policy = Policy(
        company_id = company_id,
        name = name,
        description = description, 
        file_name = pdf_file.filename,
        file_url = str(file_path),
        version = version,
        status = "Draft"
    )

    db.add(new_policy)
    db.commit()
    db.refresh(new_policy)

    return {
        "message": "Policy created successfully.",
        "policy_id": new_policy.id,
        "company_id": new_policy.company_id,
        "name": new_policy.name,
        "version": new_policy.version,
        "status": new_policy.status,
        "file_name": new_policy.file_name
        }

@app.patch("/policies/{policy_id}/publish")
def publish_policy(
    policy_id: int, 
    current_user: User = Depends(
        require_roles(HR_ADMIN, HR_REP, BUSINESS_MANAGER)
    ),
    db: Session = Depends(get_db)
):

    policy = db.query(Policy).filter(
        Policy.id == policy_id,
        Policy.is_active == True
    ).first()

    if not policy:
        raise HTTPException(
            status_code = 404,
            detail = "Policy not found."
        )
    
    if current_user.role == BUSINESS_MANAGER:
        manager = db.query(Employee).filter(
            Employee.user_id == current_user.id,
            Employee.is_active == True
        ).first()

        if not manager: 
            raise HTTPException(
                status_code = 404,
                detail = "No active employee record is linked to this account."
            )
        if policy.company_id != manager.company_id:
            raise HTTPException(
                status_code = 403,
                detail = "You can only publish policies for your own company."
            )
    if policy.status == "Published":
        raise HTTPException(
            status_code = 400, 
            detail = "Policy is already published."
        )
    policy.status = "Published"
    policy.published_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(policy)

    return {
        "message": "Policy published successfully.",
        "policy_id": policy.id,
        "name": policy.name,
        "status": policy.status,
        "published_at": policy.published_at
    }

@app.post("/policies/{policy_id}/assign")
def assign_policy(
    policy_id: int,
    employee_ids: list[int] = Body(...),
    current_user: User = Depends(require_roles(
        HR_ADMIN,
        HR_REP,
        BUSINESS_MANAGER
    )),
    db: Session = Depends(get_db)
):
    policy = db.query(Policy).filter(
        Policy.id == policy_id,
        Policy.is_active == True
    ).first()

    if not policy:
        raise HTTPException(
            status_code = 404,
            detail = "Policy not found."
        )

    if current_user.role == BUSINESS_MANAGER:
        manager = db.query(Employee).filter(
            Employee.user_id == current_user.id,
            Employee.is_active == True
        ).first()

        if not manager:
            raise HTTPException(
                status_code = 404,
                detail = "No active employee record is linked to this account."
            )

        if policy.company_id != manager.company_id:
            raise HTTPException(
                status_code = 403,
                detail = "You can only assign policies for your own company."
            )

    if policy.status != "Published":
        raise HTTPException(
            status_code = 400,
            detail = "Only published policies can be assigned."
        )

    employees = db.query(Employee).filter(
        Employee.id.in_(employee_ids),
        Employee.company_id == policy.company_id,
        Employee.is_active == True
    ).all()

    # print("DEBUG employee_ids:", employee_ids)
    # print("DEBUG employees found:", [(e.id, e.company_id, e.is_active) for e in employees])

    if not employee_ids or len(employees) != len(set(employee_ids)):
        raise HTTPException(
            status_code = 400,
            detail = "One or more employees are invalid or do not belong to this company."
        )

    created_assignments = []

    for employee in employees:
        existing_assignment = db.query(PolicyAssignment).filter(
            PolicyAssignment.policy_id == policy.id,
            PolicyAssignment.employee_id == employee.id,
            PolicyAssignment.assigned_version == policy.version
        ).first()

        if existing_assignment:
            continue

        assignment = PolicyAssignment(
            policy_id = policy.id,
            employee_id =employee.id,
            assigned_version = policy.version,
            assignment_source = current_user.role
        )

        db.add(assignment)
        created_assignments.append(employee.id)

    db.commit()

    return {
        "message": "Policy assignments created successfully.",
        "policy_id": policy.id,
        "policy_name": policy.name,
        "assigned_employee_ids": created_assignments,
        "total_assigned": len(created_assignments)
    }

@app.get("/my-policies")
def get_my_policies(
    current_user: User = Depends(require_roles(EMPLOYEE)),
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id,
        Employee.is_active == True
    ).first()

    if not employee:
        raise HTTPException(
            status_code = 404,
            detail = "No active employee record is linked to this account."
        )
    
    assignments = db.query(PolicyAssignment).join(
        Policy,
        PolicyAssignment.policy_id == Policy.id
    ).filter(
        PolicyAssignment.employee_id == employee.id,
        Policy.is_active == True,
        Policy.status == "Published"
    ).all()

    return [
        {
            "assignment_id": assignment.id,
            "policy_id": assignment.policy.id,
            "name": assignment.policy.name,
            "description": assignment.policy.description,
            "version": assignment.assigned_version,
            "file_name": assignment.policy.file_name,
            "assigned_at": assignment.assigned_at,
            "due_date": assignment.due_date,
            "acknowledged": assignment.acknowledgment is not None,
            "acknowledged_at": (
                assignment.acknowledgment.acknowledged_at if assignment.acknowledgment else None
            )
        }
        for assignment in assignments
    ]

@app.get("/my-policies/{assignment_id}/document")
def get_my_policy_document(
    assignment_id: int,
    current_user: User = Depends(require_roles(EMPLOYEE)),
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id,
        Employee.is_active == True
    ).first()

    if not employee:
        raise HTTPException(
            status_code = 404,
            detail = "No active employee record is linked to this account."
        )

    assignment = db.query(PolicyAssignment).join(
        Policy,
        PolicyAssignment.policy_id == Policy.id
    ).filter(
        PolicyAssignment.id == assignment_id,
        PolicyAssignment.employee_id == employee.id, 
        Policy.is_active == True,
        Policy.status == "Published"
    ).first()

    if not assignment:
        raise HTTPException(
            status_code = 404,
            detail = "Assigned policy not found."
        )

    file_path = Path(assignment.policy.file_url)

    if not file_path.is_file():
        raise HTTPException(
            status_code = 404,
            detail = "Policy document not found."
        )

    return FileResponse(
        path = file_path,
        filename = assignment.policy.file_name,
        media_type = "application/pdf"
    )

@app.post("/my-policies/{assignment_id}/acknowledge")
def acknowledge_policy(
    assignment_id: int,
    current_user: User = Depends(require_roles(EMPLOYEE)),
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id,
        Employee.is_active == True
    ).first()

    if not employee:
        raise HTTPException(
            status_code = 404,
            detail = "No active employee record is linked to this account."
        )

    assignment = db.query(PolicyAssignment).filter(
        PolicyAssignment.id == assignment_id,
        PolicyAssignment.employee_id == employee.id
    ).first()

    if not assignment:
        raise HTTPException(
            status_code = 404,
            detail  = "Policy assignment not found."
        )

    if assignment.acknowledgment:
        raise HTTPException(
            status_code = 400,
            detail = "This policy has already been acknowledged."
        )

    acknowledgment = PolicyAcknowledgment(
        assignment_id = assignment.id,
        acknowledged_version = assignment.assigned_version,
        acknowledged_at = datetime.now(timezone.utc)
    )

    db.add(acknowledgment)
    db.commit()
    db.refresh(acknowledgment)

    return {
        "message": "Policy acknowledged successfully.",
        "assignment_id": assignment.id,
        "policy_name": assignment.policy.name,
        "acknowledged_version": acknowledgment.acknowledged_version,
        "acknowledged_at": acknowledgment.acknowledged_at
    }

@app.get("/my-company/policy-status")
def get_company_policy_status(
    current_user: User = Depends(require_roles(BUSINESS_MANAGER, HR_ADMIN, HR_REP)),
    db: Session = Depends(get_db)
):
    if current_user.role == BUSINESS_MANAGER:
        manager = db.query(Employee).filter(
            Employee.user_id == current_user.id,
            Employee.is_active == True
        ).first()

        if not manager:
            raise HTTPException(
                status_code = 404,
                detail = "No active employee record is linked to this account."
            )

    assignments_query = db.query(PolicyAssignment).join(
        Employee,
        PolicyAssignment.employee_id == Employee.id
    ).join(
        Policy,
        PolicyAssignment.policy_id == Policy.id
    ).filter(
        Employee.company_id == Policy.company_id,
        Employee.is_active == True,
        Policy.is_active == True,
        Policy.status == "Published"
    )

    if current_user.role == BUSINESS_MANAGER:
        assignments_query = assignments_query.filter(
            Employee.company_id == manager.company_id
        )

    assignments = assignments_query.all()

    return [
        {
            "assignment_id": assignment.id,
            "employee_id": assignment.employee.id,
            "employee_name": (
                f"{assignment.employee.first_name} "
                f"{assignment.employee.last_name}"
            ),
            "policy_id": assignment.policy.id,
            "policy_name": assignment.policy.name,
            "version": assignment.assigned_version,
            "assigned_at": assignment.assigned_at,
            "due_date": assignment.due_date,
            "acknowledged": assignment.acknowledgment is not None,
            "acknowledged_at": (
                assignment.acknowledgment.acknowledged_at if assignment.acknowledgment else None
            )
        }
        for assignment in assignments
    ]