from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from .db import Base


class Department(Base):
    __tablename__ = "department"
    dept_id = Column(String(20), primary_key=True)
    dept_name = Column(String(50), nullable=False)
    office_location = Column(String(100))
    leader_emp_no = Column(String(20))


class Student(Base):
    __tablename__ = "student"
    student_id = Column(String(20), primary_key=True)
    name = Column(String(30), nullable=False)
    college = Column(String(50))
    major = Column(String(50))
    grade = Column(String(10))
    phone = Column(String(20))
    available_time = Column(String(200))
    status = Column(String(10), default="在岗")


class Post(Base):
    __tablename__ = "post"
    post_id = Column(String(20), primary_key=True)
    post_name = Column(String(50), nullable=False)
    dept_id = Column(String(20), nullable=False)
    work_content = Column(String(200))
    hourly_wage = Column(Float, default=15.0)
    weekly_slots = Column(String(200))
    monthly_hour_limit = Column(Float, default=40)
    status = Column(String(10), default="待审核")


class Application(Base):
    __tablename__ = "application"
    app_id = Column(String(20), primary_key=True)
    student_id = Column(String(20), nullable=False)
    post_id = Column(String(20), nullable=False)
    preference_order = Column(Integer, default=1)
    apply_time = Column(DateTime, default=datetime.now)
    audit_status = Column(String(10), default="待审核")


class Recruitment(Base):
    __tablename__ = "recruitment"
    recruit_id = Column(String(20), primary_key=True)
    student_id = Column(String(20), nullable=False)
    post_id = Column(String(20), nullable=False)
    recruit_time = Column(DateTime, default=datetime.now)
    onboard_date = Column(String(20))
    offboard_date = Column(String(20))
    status = Column(String(10), default="在岗")


class Schedule(Base):
    __tablename__ = "schedule"
    schedule_id = Column(String(20), primary_key=True)
    post_id = Column(String(20), nullable=False)
    student_id = Column(String(20), nullable=False)
    week = Column(String(20))
    publisher = Column(String(20))
    status = Column(String(10), default="草稿")


class Shift(Base):
    __tablename__ = "shift"
    shift_id = Column(String(20), primary_key=True)
    schedule_id = Column(String(20))
    post_id = Column(String(20), nullable=False)
    student_id = Column(String(20), nullable=False)
    date = Column(String(20), nullable=False)
    start_time = Column(String(10), nullable=False)
    end_time = Column(String(10), nullable=False)
    status = Column(String(10), default="已发布")


class Attendance(Base):
    __tablename__ = "attendance"
    att_id = Column(String(20), primary_key=True)
    shift_id = Column(String(20), nullable=False)
    student_id = Column(String(20), nullable=False)
    check_time = Column(DateTime, default=datetime.now)
    check_method = Column(String(10))
    check_location = Column(String(100))
    abnormal_type = Column(String(20), default="正常")


class WorkHour(Base):
    __tablename__ = "work_hour"
    hour_id = Column(String(20), primary_key=True)
    student_id = Column(String(20), nullable=False)
    post_id = Column(String(20), nullable=False)
    month = Column(String(10), nullable=False)
    valid_hours = Column(Float, default=0)
    status = Column(String(10), default="待审核")
    reviewer = Column(String(20))
    review_time = Column(DateTime)


class PayrollStandard(Base):
    __tablename__ = "payroll_standard"
    std_id = Column(String(20), primary_key=True)
    post_id = Column(String(20), nullable=False)
    hourly_wage = Column(Float, default=15.0)
    time_coefficient = Column(Float, default=1.0)
    effective_date = Column(String(20))
    expire_date = Column(String(20))


class PayrollSheet(Base):
    __tablename__ = "payroll_sheet"
    sheet_id = Column(String(20), primary_key=True)
    month = Column(String(10), nullable=False)
    student_id = Column(String(20), nullable=False)
    post_id = Column(String(20), nullable=False)
    valid_hours = Column(Float, default=0)
    wage = Column(Float, default=15.0)
    amount = Column(Float, default=0)
    status = Column(String(10), default="待复核")


class Payment(Base):
    __tablename__ = "payment"
    pay_id = Column(String(20), primary_key=True)
    sheet_id = Column(String(20), nullable=False)
    pay_method = Column(String(10))
    pay_date = Column(String(20))
    amount = Column(Float, default=0)
    operator = Column(String(20))


class UserRole(Base):
    __tablename__ = "user_role"
    user_id = Column(String(20), primary_key=True)
    login_name = Column(String(30), nullable=False, unique=True)
    password = Column(String(30), default="123456")
    role = Column(String(20), nullable=False)
    ref_no = Column(String(20))
    status = Column(String(10), default="启用")


class OperationLog(Base):
    __tablename__ = "operation_log"
    log_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(20))
    op_type = Column(String(20))
    op_target = Column(String(50))
    op_time = Column(DateTime, default=datetime.now)
    result = Column(String(20))
