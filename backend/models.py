from datetime import datetime, timezone

from sqlalchemy import(
    Column, 
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    String
)
from sqlalchemy.orm import relationship
from backend.database import Base

# 1. Client companies
class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key = True, index = True)
    name = Column(String(200), nullable = False)
    industry = Column(String(100))
    address = Column(String(300))
    phone = Column(String(30))
    is_active = Column(Boolean, default = True, nullable = False)
    created_at = Column(
        DateTime(timezone = True),
        default = lambda: datetime.now(timezone.utc),
        nullable = False
    )

    employees = relationship(
        "Employee", back_populates = "company"
    )
    policies = relationship(
        "Policy", back_populates = "company"
    )
    hr_assignments = relationship(
        "HRCompanyAssignment", back_populates = "company"
    )

# 2. System users
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key = True, index = True)
    email = Column(String(255), unique = True, nullable = False, index = True)
    microsoft_id = Column(String(255), unique = True, nullable = True)
    first_name = Column(String(100), nullable = False)
    last_name = Column(String(100), nullable = False)
    role = Column(String(50), nullable = False)
    is_active = Column(Boolean, default = True, nullable = False)
    created_at = Column(
        DateTime(timezone = True),
        default = lambda: datetime.now(timezone.utc),
        nullable = False
    )

    employee = relationship(
        "Employee", back_populates = "user", uselist = False
    )
    hr_assignments = relationship(
        "HRCompanyAssignment", back_populates = "hr_user"
    )

# 3. Client company employees
class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key = True, index = True)
    company_id = Column(
        Integer, ForeignKey("companies.id", ondelete = "CASCADE"),
        nullable = False
    )
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete = "SET NULL"),
        unique = True
    )
    employee_number = Column(String(50), nullable = False)
    first_name = Column(String(100), nullable = False)
    last_name = Column(String(100), nullable = False)
    email = Column(String(255))
    job_title = Column(String(150))
    department = Column(String(100))
    hire_date = Column(DateTime(timezone = True))
    is_active = Column(Boolean, default = True, nullable = False)

    company = relationship(
        "Company", back_populates = "employees"
    )
    user = relationship(
        "User", back_populates = "employee"
    )
    policy_assignments = relationship(
        "PolicyAssignment", back_populates = "employee"
    )

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "employee_number",
            name = "uq_employee_company_number"
        ),
    )

# 4. HR staff-to-company assignments
class HRCompanyAssignment(Base):
    __tablename__ = "hr_company_assignments"

    id = Column(Integer, primary_key = True, index = True)
    hr_user_id = Column(
        Integer, ForeignKey("users.id", ondelete = "CASCADE"),
        nullable = False
    )
    company_id = Column(
        Integer, ForeignKey("companies.id", ondelete = "CASCADE"),
        nullable = False
    )
    assigned_at = Column(
        DateTime(timezone = True),
        default = lambda: datetime.now(timezone.utc),
        nullable = False
    )

    hr_user = relationship(
        "User", back_populates = "hr_assignments"
    )
    company = relationship(
        "Company", back_populates = "hr_assignments"
    )

    __table_args__ = (
        UniqueConstraint(
            "hr_user_id",
            "company_id",
            name = "uq_hr_company_assignment"
        ),
    )

# 5. Company policies
class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key = True, index = True)
    company_id = Column(
        Integer, ForeignKey("companies.id", ondelete = "CASCADE"),
        nullable = False
    )
    name = Column(String(200), nullable = False)
    description = Column(String(1000))
    version = Column(String(30), nullable = False)
    file_name = Column(String(255), nullable = True)
    file_url = Column(String(500), nullable = True)
    effective_date = Column(DateTime(timezone = True))
    status = Column(String(20), default = "Draft", server_default = "Draft", nullable = False)
    published_at = Column(DateTime(timezone = True))
    is_active = Column(Boolean, default = True, nullable = False)
    created_at = Column(
        DateTime(timezone = True),
        default = lambda: datetime.now(timezone.utc),
        nullable = False
    )

    company = relationship(
        "Company", back_populates = "policies"
    )
    assignments = relationship(
        "PolicyAssignment", back_populates = "policy"
    )
# 6. Employee policy assignments
class PolicyAssignment(Base):
    __tablename__ = "policy_assignments"

    id = Column(Integer, primary_key = True, index = True)
    policy_id = Column(Integer, ForeignKey("policies.id", ondelete = "CASCADE"), nullable = False)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete = "CASCADE"), nullable = False)
    assigned_version = Column(String(30), nullable = False)
    assignment_source = Column(String(30), nullable = False)
    assigned_at = Column(
        DateTime(timezone = True),
        default = lambda: datetime.now(timezone.utc),
        nullable = False
    )
    due_date = Column(DateTime(timezone = True))

    policy = relationship(
        "Policy", back_populates = "assignments"
        )
    employee = relationship(
        "Employee", back_populates = "policy_assignments"
    )
    acknowledgment = relationship(
        "PolicyAcknowledgment", back_populates = "assignment", uselist = False
    )

    __table_args__ = (
        UniqueConstraint(
            "policy_id",
            "employee_id",
            "assigned_version",
            name = "uq_policy_employee_version"
        ),
    )

# 7. Employee policy acknoledgments
class PolicyAcknowledgment(Base):
    __tablename__ = "policy_acknowledgments"

    id = Column(Integer, primary_key = True, index = True)
    assignment_id = Column(
        Integer, ForeignKey("policy_assignments.id", ondelete = "CASCADE"),
        unique = True,
        nullable = False
    )
    acknowledged_version = Column(String(30), nullable = False)
    acknowledged_at = Column(
        DateTime(timezone = True),
        default = lambda: datetime.now(timezone.utc), 
        nullable = False
    )

    assignment = relationship(
        "PolicyAssignment", back_populates = "acknowledgment"
    )
