from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .db import get_db
from . import models as m

router = APIRouter(prefix="/api")


def ser(obj):
    if obj is None:
        return None
    d = {c.name: getattr(obj, c.name) for c in obj.__table__.columns}
    if isinstance(d.get("apply_time"), datetime):
        d["apply_time"] = d["apply_time"].strftime("%Y-%m-%d %H:%M")
    if isinstance(d.get("check_time"), datetime):
        d["check_time"] = d["check_time"].strftime("%Y-%m-%d %H:%M")
    if isinstance(d.get("review_time"), datetime):
        d["review_time"] = d["review_time"].strftime("%Y-%m-%d %H:%M")
    if isinstance(d.get("recruit_time"), datetime):
        d["recruit_time"] = d["recruit_time"].strftime("%Y-%m-%d %H:%M")
    if isinstance(d.get("op_time"), datetime):
        d["op_time"] = d["op_time"].strftime("%Y-%m-%d %H:%M")
    return d


def _next_id(db, model, prefix, pad=3):
    if not hasattr(db, "_idc"):
        db._idc = {}
    pk = model.__table__.primary_key.columns[0].name
    base = 0
    for r in db.query(model).all():
        v = getattr(r, pk)
        if isinstance(v, str) and v.startswith(prefix):
            try:
                base = max(base, int(v[len(prefix):]))
            except ValueError:
                pass
    key = (model.__name__, prefix)
    db._idc[key] = db._idc.get(key, base) + 1
    return f"{prefix}{db._idc[key]:0{pad}d}"


def _minutes(t):
    h, mm = t.split(":")
    return int(h) * 60 + int(mm)


# ---------- 登录 ----------
@router.post("/auth/login")
def login(body: dict, db: Session = Depends(get_db)):
    user = db.query(m.UserRole).filter_by(login_name=body.get("login_name", "")).first()
    if not user or user.password != body.get("password", ""):
        raise HTTPException(401, "账号或密码错误")
    return {"user_id": user.user_id, "login_name": user.login_name,
            "role": user.role, "ref_no": user.ref_no}


# ---------- 部门 ----------
@router.get("/departments")
def list_departments(db: Session = Depends(get_db)):
    return [ser(d) for d in db.query(m.Department).all()]


# ---------- 岗位 ----------
@router.get("/posts")
def list_posts(db: Session = Depends(get_db)):
    rows = db.query(m.Post).all()
    dept = {d.dept_id: d.dept_name for d in db.query(m.Department).all()}
    out = []
    for r in rows:
        d = ser(r)
        d["dept_name"] = dept.get(r.dept_id, "")
        out.append(d)
    return out


@router.post("/posts")
def create_post(body: dict, db: Session = Depends(get_db)):
    pid = _next_id(db, m.Post, "P")
    post = m.Post(post_id=pid, post_name=body["post_name"], dept_id=body["dept_id"],
                  work_content=body.get("work_content", ""), hourly_wage=body.get("hourly_wage", 15),
                  weekly_slots=body.get("weekly_slots", ""),
                  monthly_hour_limit=body.get("monthly_hour_limit", 40), status="待审核")
    db.add(post)
    db.commit()
    return ser(post)


@router.put("/posts/{post_id}")
def update_post(post_id: str, body: dict, db: Session = Depends(get_db)):
    post = db.query(m.Post).get(post_id)
    if not post:
        raise HTTPException(404, "岗位不存在")
    for k in ("post_name", "work_content", "weekly_slots", "status"):
        if k in body:
            setattr(post, k, body[k])
    if "hourly_wage" in body:
        post.hourly_wage = body["hourly_wage"]
    if "monthly_hour_limit" in body:
        post.monthly_hour_limit = body["monthly_hour_limit"]
    db.commit()
    return ser(post)


# ---------- 申请与录用 ----------
@router.get("/applications")
def list_applications(student_id: str = None, post_id: str = None, db: Session = Depends(get_db)):
    q = db.query(m.Application)
    if student_id:
        q = q.filter_by(student_id=student_id)
    if post_id:
        q = q.filter_by(post_id=post_id)
    out = [ser(a) for a in q.all()]
    names = {s.student_id: s.name for s in db.query(m.Student).all()}
    pnames = {p.post_id: p.post_name for p in db.query(m.Post).all()}
    for a in out:
        a["student_name"] = names.get(a["student_id"], "")
        a["post_name"] = pnames.get(a["post_id"], "")
    return out


@router.post("/applications")
def apply(body: dict, db: Session = Depends(get_db)):
    exist = db.query(m.Application).filter_by(
        student_id=body["student_id"], post_id=body["post_id"]).first()
    if exist:
        raise HTTPException(409, "已申请过该岗位")
    app = m.Application(app_id=_next_id(db, m.Application, "A"),
                        student_id=body["student_id"], post_id=body["post_id"],
                        preference_order=body.get("preference_order", 1))
    db.add(app)
    db.commit()
    return ser(app)


@router.put("/applications/{app_id}/audit")
def audit_application(app_id: str, body: dict, db: Session = Depends(get_db)):
    app = db.query(m.Application).get(app_id)
    if not app:
        raise HTTPException(404, "申请不存在")
    app.audit_status = body.get("status", "通过")
    db.commit()
    return ser(app)


@router.get("/recruits")
def list_recruits(student_id: str = None, db: Session = Depends(get_db)):
    q = db.query(m.Recruitment)
    if student_id:
        q = q.filter_by(student_id=student_id)
    out = [ser(r) for r in q.all()]
    names = {s.student_id: s.name for s in db.query(m.Student).all()}
    pnames = {p.post_id: p.post_name for p in db.query(m.Post).all()}
    for r in out:
        r["student_name"] = names.get(r["student_id"], "")
        r["post_name"] = pnames.get(r["post_id"], "")
    return out


@router.post("/recruits/hire")
def hire(body: dict, db: Session = Depends(get_db)):
    app = db.query(m.Application).get(body["app_id"])
    if not app:
        raise HTTPException(404, "申请不存在")
    app.audit_status = "已录用"
    rec = m.Recruitment(recruit_id=_next_id(db, m.Recruitment, "R"),
                        student_id=app.student_id, post_id=app.post_id,
                        onboard_date=datetime.now().strftime("%Y-%m-%d"), status="在岗")
    db.add(rec)
    db.commit()
    return ser(rec)


# ---------- 排班与班次 ----------
@router.get("/shifts")
def list_shifts(post_id: str = None, student_id: str = None, date: str = None, db: Session = Depends(get_db)):
    q = db.query(m.Shift)
    if post_id:
        q = q.filter_by(post_id=post_id)
    if student_id:
        q = q.filter_by(student_id=student_id)
    if date:
        q = q.filter_by(date=date)
    return [ser(s) for s in q.all()]


@router.post("/shifts")
def add_shift(body: dict, db: Session = Depends(get_db)):
    # 同一学生同一时段冲突校验
    same_day = db.query(m.Shift).filter_by(student_id=body["student_id"], date=body["date"]).all()
    for s in same_day:
        if _minutes(body["start_time"]) < _minutes(s.end_time) and \
           _minutes(body["end_time"]) > _minutes(s.start_time):
            raise HTTPException(409, "该学生此时段已有排班，存在冲突")
    shift = m.Shift(shift_id=_next_id(db, m.Shift, "SH"), post_id=body["post_id"],
                    student_id=body["student_id"], date=body["date"],
                    start_time=body["start_time"], end_time=body["end_time"], status="已发布")
    db.add(shift)
    sch = m.Schedule(schedule_id=_next_id(db, m.Schedule, "SC"), post_id=body["post_id"],
                     student_id=body["student_id"], week=body.get("week", ""),
                     publisher=body.get("publisher", ""), status="已发布")
    db.add(sch)
    db.commit()
    return ser(shift)


# ---------- 考勤与工时 ----------
@router.get("/attendance")
def list_attendance(student_id: str = None, abnormal: str = None, db: Session = Depends(get_db)):
    q = db.query(m.Attendance)
    if student_id:
        q = q.filter_by(student_id=student_id)
    if abnormal:
        q = q.filter_by(abnormal_type=abnormal)
    out = [ser(a) for a in q.all()]
    names = {s.student_id: s.name for s in db.query(m.Student).all()}
    for a in out:
        a["student_name"] = names.get(a["student_id"], "")
    return out


@router.post("/attendance/checkin")
def checkin(body: dict, db: Session = Depends(get_db)):
    att = m.Attendance(att_id=_next_id(db, m.Attendance, "A"), shift_id=body["shift_id"],
                       student_id=body["student_id"], check_method=body.get("check_method", "扫码"),
                       check_location=body.get("check_location", ""), abnormal_type="正常")
    db.add(att)
    db.commit()
    return ser(att)


@router.put("/attendance/{att_id}/mark")
def mark_attendance(att_id: str, body: dict, db: Session = Depends(get_db)):
    att = db.query(m.Attendance).get(att_id)
    if not att:
        raise HTTPException(404, "考勤记录不存在")
    att.abnormal_type = body.get("abnormal_type", "正常")
    db.commit()
    return ser(att)


def _shift_hours(shift):
    return round((_minutes(shift.end_time) - _minutes(shift.start_time)) / 60, 2)


@router.post("/workhours/aggregate")
def aggregate_workhours(body: dict, db: Session = Depends(get_db)):
    month = body["month"]
    # 正常考勤按班次时长汇总，缺卡不计入
    atts = db.query(m.Attendance).filter_by(abnormal_type="正常").all()
    grouped = {}
    for a in atts:
        shift = db.query(m.Shift).get(a.shift_id)
        if not shift:
            continue
        key = (a.student_id, shift.post_id)
        grouped.setdefault(key, 0)
        grouped[key] += _shift_hours(shift)
    for (sid, pid), hours in grouped.items():
        exist = db.query(m.WorkHour).filter_by(student_id=sid, post_id=pid, month=month).first()
        if exist:
            exist.valid_hours = hours
        else:
            db.add(m.WorkHour(hour_id=_next_id(db, m.WorkHour, "W"), student_id=sid, post_id=pid,
                              month=month, valid_hours=hours, status="待审核"))
    db.commit()
    return {"month": month, "count": len(grouped)}


@router.get("/workhours")
def list_workhours(month: str = None, student_id: str = None, db: Session = Depends(get_db)):
    q = db.query(m.WorkHour)
    if month:
        q = q.filter_by(month=month)
    if student_id:
        q = q.filter_by(student_id=student_id)
    out = [ser(w) for w in q.all()]
    names = {s.student_id: s.name for s in db.query(m.Student).all()}
    pnames = {p.post_id: p.post_name for p in db.query(m.Post).all()}
    for w in out:
        w["student_name"] = names.get(w["student_id"], "")
        w["post_name"] = pnames.get(w["post_id"], "")
    return out


@router.put("/workhours/{hour_id}/review")
def review_workhour(hour_id: str, body: dict, db: Session = Depends(get_db)):
    wh = db.query(m.WorkHour).get(hour_id)
    if not wh:
        raise HTTPException(404, "工时单不存在")
    wh.status = body.get("status", "已审核")
    wh.reviewer = body.get("reviewer", "")
    wh.review_time = datetime.now()
    db.commit()
    return ser(wh)


# ---------- 薪酬核算与发放 ----------
MONTHLY_CAP = 1500.0


@router.post("/payroll/run")
def run_payroll(body: dict, db: Session = Depends(get_db)):
    month = body["month"]
    reviewed = db.query(m.WorkHour).filter_by(month=month, status="已审核").all()
    db.query(m.PayrollSheet).filter_by(month=month, status="待复核").delete()
    sheets = []
    student_total = {}
    for wh in reviewed:
        std = db.query(m.PayrollStandard).filter_by(post_id=wh.post_id).first()
        wage = std.hourly_wage if std else 15.0
        coef = std.time_coefficient if std else 1.0
        amount = round(wh.valid_hours * wage * coef, 2)
        prev = student_total.get(wh.student_id, 0)
        if prev + amount > MONTHLY_CAP:
            amount = round(max(MONTHLY_CAP - prev, 0), 2)
        student_total[wh.student_id] = prev + amount
        sheet = m.PayrollSheet(sheet_id=_next_id(db, m.PayrollSheet, "PS"), month=month,
                               student_id=wh.student_id, post_id=wh.post_id,
                               valid_hours=wh.valid_hours, wage=wage, amount=amount, status="待复核")
        db.add(sheet)
        sheets.append(sheet)
    db.commit()
    return {"month": month, "count": len(sheets), "monthly_cap": MONTHLY_CAP}


@router.get("/payroll")
def list_payroll(month: str = None, db: Session = Depends(get_db)):
    q = db.query(m.PayrollSheet)
    if month:
        q = q.filter_by(month=month)
    out = [ser(s) for s in q.all()]
    names = {s.student_id: s.name for s in db.query(m.Student).all()}
    pnames = {p.post_id: p.post_name for p in db.query(m.Post).all()}
    for s in out:
        s["student_name"] = names.get(s["student_id"], "")
        s["post_name"] = pnames.get(s["post_id"], "")
    return out


@router.put("/payroll/{sheet_id}/review")
def review_sheet(sheet_id: str, body: dict, db: Session = Depends(get_db)):
    sheet = db.query(m.PayrollSheet).get(sheet_id)
    if not sheet:
        raise HTTPException(404, "薪酬单不存在")
    sheet.status = body.get("status", "已锁定")
    db.commit()
    return ser(sheet)


@router.post("/payments/{sheet_id}/pay")
def pay(sheet_id: str, body: dict, db: Session = Depends(get_db)):
    sheet = db.query(m.PayrollSheet).get(sheet_id)
    if not sheet:
        raise HTTPException(404, "薪酬单不存在")
    if sheet.status != "已锁定":
        raise HTTPException(400, "薪酬单未复核锁定，不能发放")
    pay = m.Payment(pay_id=_next_id(db, m.Payment, "PAY"), sheet_id=sheet_id,
                    pay_method=body.get("pay_method", "银行代发"),
                    pay_date=datetime.now().strftime("%Y-%m-%d"), amount=sheet.amount,
                    operator=body.get("operator", ""))
    db.add(pay)
    db.commit()
    return ser(pay)


@router.get("/payments")
def list_payments(db: Session = Depends(get_db)):
    return [ser(p) for p in db.query(m.Payment).all()]


# ---------- 看板 ----------
@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    onboard = db.query(m.Recruitment).filter_by(status="在岗").count()
    post_count = db.query(m.Post).count()
    pending_app = db.query(m.Application).filter_by(audit_status="待审核").count()
    abnormal = db.query(m.Attendance).filter(m.Attendance.abnormal_type != "正常").count()
    pending_hour = db.query(m.WorkHour).filter_by(status="待审核").count()
    unpaid = db.query(m.PayrollSheet).filter_by(status="已锁定").count()
    sheets = db.query(m.PayrollSheet).all()
    unpaid_amount = round(sum(s.amount for s in sheets if s.status == "已锁定"), 2)
    return {"onboard_students": onboard, "post_count": post_count,
            "pending_application": pending_app, "abnormal_attendance": abnormal,
            "pending_workhour": pending_hour, "unpaid_sheets": unpaid,
            "unpaid_amount": unpaid_amount}
