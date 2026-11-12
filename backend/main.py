from fastapi import FastAPI, Depends, HTTPException
from backend.auth import verify_microsoft_token
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import User, Company, Employee
from backend.permissions import get_current_user, require_roles, HR_ADMIN, HR_REP, BUSINESS_MANAGER

app = FastAPI(
    title = "HR Management System API",
    description = "Backend API for managing HR consulting clients and employees.",
    version = "1.0.0"
)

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
