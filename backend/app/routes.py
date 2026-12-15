from datetime import datetime, date, timedelta
import re
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from .db import get_db
from . import models as m

router = APIRouter(prefix="/api")

ROLE_LABEL = {
    "student": "学生",
    "manager": "岗位负责人",
    "center_admin": "中心管理员",
    "finance": "财务人员",
    "sysadmin": "系统管理员",
}


# ---------- 序列化与工具 ----------
def ser(obj):
    if obj is None:
        return None
    d = {c.name: getattr(obj, c.name) for c in obj.__table__.columns}
    for k in ("apply_time", "check_time", "review_time", "recruit_time", "op_time", "apply_time", "review_time"):
        if isinstance(d.get(k), datetime):
            d[k] = d[k].strftime("%Y-%m-%d %H:%M")
    return d


def _student_map(db):
    return {s.student_id: {"name": s.name, "no": s.student_no or ""} for s in db.query(m.Student).all()}


def _attendance_map(db):
    return {a.shift_id: ser(a) for a in db.query(m.Attendance).all()}


def _att_status(att):
    return "已完成" if att and att.get("abnormal_type") == "正常" else "未完成"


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


def _hours(start, end):
    return round((_minutes(end) - _minutes(start)) / 60, 2)


def _param(db, key, default):
    row = db.query(m.SystemParam).filter_by(param_key=key).first()
    return row.param_value if row else default


def _dept_post_ids(db, dept_id):
    return [p.post_id for p in db.query(m.Post).filter_by(dept_id=dept_id).all()]


def _log(db, user, op_type, target, result="成功", detail=""):
    db.add(m.OperationLog(user_id=user.login_name, op_type=op_type, op_target=target,
                          result=result, detail=detail))


# ---------- 鉴权与角色 ----------
def auth_user(x_user_name: str = Header(default=""), db: Session = Depends(get_db)):
    if not x_user_name:
        raise HTTPException(401, "未登录，请先登录")
    user = db.query(m.UserRole).filter_by(login_name=x_user_name).first()
    if not user:
        raise HTTPException(401, "账号不存在")
    if user.status != "启用":
        raise HTTPException(403, "账号已停用")
    return user


def require(*roles):
    def dep(u: m.UserRole = Depends(auth_user)):
        if u.role not in roles:
            raise HTTPException(403, f"当前角色（{ROLE_LABEL.get(u.role, u.role)}）无此操作权限")
        return u
    return dep


# ---------- 登录 ----------
@router.post("/auth/login")
def login(body: dict, db: Session = Depends(get_db)):
    user = db.query(m.UserRole).filter_by(login_name=body.get("login_name", "")).first()
    if not user or user.password != body.get("password", ""):
        raise HTTPException(401, "账号或密码错误")
    return {"user_id": user.user_id, "login_name": user.login_name,
            "role": user.role, "ref_no": user.ref_no, "role_label": ROLE_LABEL[user.role]}


@router.post("/auth/register")
def register(body: dict, db: Session = Depends(get_db)):
    login_name = (body.get("login_name") or "").strip()
    password = body.get("password") or ""
    name = (body.get("name") or "").strip()
    college = (body.get("college") or "").strip()
    major = (body.get("major") or "").strip()
    grade = (body.get("grade") or "").strip()
    phone = (body.get("phone") or "").strip()

    if not re.fullmatch(r"\d{10}", login_name):
        raise HTTPException(400, "请输入10位数字学号")
    if not password or not name:
        raise HTTPException(400, "姓名、密码不能为空")
    if len(password) < 6:
        raise HTTPException(400, "密码长度至少 6 位")
    dup = db.query(m.UserRole).filter_by(login_name=login_name).first() \
        or db.query(m.Student).filter_by(student_no=login_name).first()
    if dup:
        raise HTTPException(400, "该学号已注册账号")

    sid = _next_id(db, m.Student, "S", 3)
    uid = _next_id(db, m.UserRole, "U", 3)
    db.add(m.Student(student_id=sid, student_no=login_name, name=name, college=college, major=major,
                     grade=grade, phone=phone, available_time="待填写", status="待入职"))
    db.add(m.UserRole(user_id=uid, login_name=login_name, password=password,
                      role="student", ref_no=sid, status="启用"))
    db.commit()
    return {"message": "注册成功，请使用新账号登录", "login_name": login_name}


@router.get("/me")
def me(user: m.UserRole = Depends(auth_user), db: Session = Depends(get_db)):
    out = {"user_id": user.user_id, "login_name": user.login_name, "role": user.role,
           "ref_no": user.ref_no, "role_label": ROLE_LABEL[user.role]}
    if user.role == "student":
        s = db.query(m.Student).get(user.ref_no)
        if s:
            out["name"] = s.name
            out["student_no"] = s.student_no
            out["college"] = s.college
            out["major"] = s.major
            out["grade"] = s.grade
    elif user.role == "manager":
        d = db.query(m.Department).get(user.ref_no)
        if d:
            out["dept_name"] = d.dept_name
    return out


# ---------- 部门 ----------
@router.get("/departments")
def list_departments(user: m.UserRole = Depends(auth_user), db: Session = Depends(get_db)):
    return [ser(d) for d in db.query(m.Department).all()]


@router.post("/departments")
def create_department(body: dict, user: m.UserRole = Depends(require("sysadmin")), db: Session = Depends(get_db)):
    did = _next_id(db, m.Department, "D")
    d = m.Department(dept_id=did, dept_name=body["dept_name"],
                     office_location=body.get("office_location", ""),
                     leader_emp_no=body.get("leader_emp_no", ""))
    db.add(d)
    _log(db, user, "新增部门", did)
    db.commit()
    return ser(d)


@router.put("/departments/{dept_id}")
def update_department(dept_id: str, body: dict, user: m.UserRole = Depends(require("sysadmin")), db: Session = Depends(get_db)):
    d = db.query(m.Department).get(dept_id)
    if not d:
        raise HTTPException(404, "部门不存在")
    for k in ("dept_name", "office_location", "leader_emp_no"):
        if k in body:
            setattr(d, k, body[k])
    _log(db, user, "维护部门", dept_id)
    db.commit()
    return ser(d)


# ---------- 岗位 ----------
@router.get("/posts")
def list_posts(user: m.UserRole = Depends(require("student", "manager", "center_admin", "sysadmin")), db: Session = Depends(get_db)):
    q = db.query(m.Post)
    if user.role == "manager":
        q = q.filter_by(dept_id=user.ref_no)
    rows = q.all()
    dept = {d.dept_id: d.dept_name for d in db.query(m.Department).all()}
    out = []
    for r in rows:
        d = ser(r)
        d["dept_name"] = dept.get(r.dept_id, "")
        out.append(d)
    return out


@router.post("/posts")
def create_post(body: dict, user: m.UserRole = Depends(require("manager", "center_admin")), db: Session = Depends(get_db)):
    dept_id = body["dept_id"]
    if user.role == "manager" and dept_id != user.ref_no:
        raise HTTPException(403, "只能为本部门发布岗位")
    pid = _next_id(db, m.Post, "P")
    post = m.Post(post_id=pid, post_name=body["post_name"], dept_id=dept_id,
                  work_content=body.get("work_content", ""), headcount=body.get("headcount", 1),
                  hourly_wage=body.get("hourly_wage", 15), weekly_slots=body.get("weekly_slots", ""),
                  monthly_hour_limit=body.get("monthly_hour_limit", 40), status="待审核")
    db.add(post)
    _log(db, user, "发布岗位", pid, detail=body["post_name"])
    db.commit()
    return ser(post)


@router.put("/posts/{post_id}")
def update_post(post_id: str, body: dict, user: m.UserRole = Depends(require("manager", "center_admin")), db: Session = Depends(get_db)):
    post = db.query(m.Post).get(post_id)
    if not post:
        raise HTTPException(404, "岗位不存在")
    if user.role == "manager" and post.dept_id != user.ref_no:
        raise HTTPException(403, "只能管理本部门岗位")
    for k in ("post_name", "work_content", "weekly_slots", "status", "headcount"):
        if k in body:
            setattr(post, k, body[k])
    if "hourly_wage" in body:
        post.hourly_wage = body["hourly_wage"]
    if "monthly_hour_limit" in body:
        post.monthly_hour_limit = body["monthly_hour_limit"]
    _log(db, user, "编辑岗位", post_id)
    db.commit()
    return ser(post)


# ---------- 申请与录用 ----------
def _app_names(db, rows):
    smap = _student_map(db)
    pnames = {p.post_id: p.post_name for p in db.query(m.Post).all()}
    for a in rows:
        st = smap.get(a["student_id"], {"name": "", "no": ""})
        a["student_name"] = st["name"]
        a["student_no"] = st["no"]
        a["post_name"] = pnames.get(a["post_id"], "")
    return rows


@router.get("/applications")
def list_applications(student_id: str = None, post_id: str = None,
                      user: m.UserRole = Depends(require("student", "manager", "center_admin")), db: Session = Depends(get_db)):
    q = db.query(m.Application)
    if user.role == "student":
        q = q.filter_by(student_id=user.ref_no)
    elif user.role == "manager":
        q = q.filter(m.Application.post_id.in_(_dept_post_ids(db, user.ref_no)))
    if student_id:
        q = q.filter_by(student_id=student_id)
    if post_id:
        q = q.filter_by(post_id=post_id)
    return _app_names(db, [ser(a) for a in q.all()])


@router.post("/applications")
def apply(body: dict, user: m.UserRole = Depends(require("student")), db: Session = Depends(get_db)):
    sid = user.ref_no
    exist = db.query(m.Application).filter_by(student_id=sid, post_id=body["post_id"]).first()
    if exist:
        raise HTTPException(409, "已申请过该岗位")
    app = m.Application(app_id=_next_id(db, m.Application, "A"),
                        student_id=sid, post_id=body["post_id"],
                        preference_order=body.get("preference_order", 1))
    db.add(app)
    _log(db, user, "提交申请", body["post_id"])
    db.commit()
    return ser(app)


@router.put("/applications/{app_id}/audit")
def audit_application(app_id: str, body: dict, user: m.UserRole = Depends(require("manager", "center_admin")), db: Session = Depends(get_db)):
    app = db.query(m.Application).get(app_id)
    if not app:
        raise HTTPException(404, "申请不存在")
    if user.role == "manager":
        post = db.query(m.Post).get(app.post_id)
        if not post or post.dept_id != user.ref_no:
            raise HTTPException(403, "只能审核本部门申请")
    app.audit_status = body.get("status", "通过")
    _log(db, user, "审核申请", app_id, detail=app.audit_status)
    db.commit()
    return ser(app)


@router.get("/recruits")
def list_recruits(student_id: str = None, user: m.UserRole = Depends(require("student", "manager", "center_admin")), db: Session = Depends(get_db)):
    q = db.query(m.Recruitment)
    if user.role == "student":
        q = q.filter_by(student_id=user.ref_no)
    elif user.role == "manager":
        q = q.filter(m.Recruitment.post_id.in_(_dept_post_ids(db, user.ref_no)))
    if student_id:
        q = q.filter_by(student_id=student_id)
    out = [ser(r) for r in q.all()]
    smap = _student_map(db)
    pnames = {p.post_id: p.post_name for p in db.query(m.Post).all()}
    for r in out:
        st = smap.get(r["student_id"], {"name": "", "no": ""})
        r["student_name"] = st["name"]
        r["student_no"] = st["no"]
        r["post_name"] = pnames.get(r["post_id"], "")
    return out


@router.post("/recruits/hire")
def hire(body: dict, user: m.UserRole = Depends(require("manager", "center_admin")), db: Session = Depends(get_db)):
    app = db.query(m.Application).get(body["app_id"])
    if not app:
        raise HTTPException(404, "申请不存在")
    if user.role == "manager":
        post = db.query(m.Post).get(app.post_id)
        if not post or post.dept_id != user.ref_no:
            raise HTTPException(403, "只能录用本部门申请")
    app.audit_status = "已录用"
    rec = m.Recruitment(recruit_id=_next_id(db, m.Recruitment, "R"),
                        student_id=app.student_id, post_id=app.post_id,
                        onboard_date=datetime.now().strftime("%Y-%m-%d"), status="在岗")
    db.add(rec)
    _log(db, user, "录用上岗", app.student_id, detail=app.post_id)
    db.commit()
    return ser(rec)


# ---------- 排班与班次 ----------
def _current_monday():
    today = date.today()
    return today - timedelta(days=today.weekday())


def _prune_old_shifts(db):
    """只保留过去三周、本周、下周；早于过去三周周一的班次连同考勤、排班记录一并删除。"""
    cutoff = _current_monday() - timedelta(days=21)
    old = db.query(m.Shift).filter(m.Shift.date < cutoff.isoformat()).all()
    for s in old:
        db.query(m.Attendance).filter_by(shift_id=s.shift_id).delete()
        db.query(m.Schedule).filter_by(schedule_id=s.schedule_id).delete()
        db.delete(s)
    if old:
        db.commit()
    return len(old)


def _shift_conflict(db, sid, date, start, end, exclude_id=None):
    for s in db.query(m.Shift).filter_by(student_id=sid, date=date).all():
        if exclude_id and s.shift_id == exclude_id:
            continue
        if _minutes(start) < _minutes(s.end_time) and _minutes(end) > _minutes(s.start_time):
            return True
    return False


@router.get("/shifts")
def list_shifts(post_id: str = None, student_id: str = None, date: str = None,
                start: str = None, end: str = None,
                user: m.UserRole = Depends(require("student", "manager", "center_admin")), db: Session = Depends(get_db)):
    _prune_old_shifts(db)
    q = db.query(m.Shift)
    if user.role == "student":
        q = q.filter_by(student_id=user.ref_no)
    elif user.role == "manager":
        q = q.filter(m.Shift.post_id.in_(_dept_post_ids(db, user.ref_no)))
    if post_id:
        q = q.filter_by(post_id=post_id)
    if student_id:
        q = q.filter_by(student_id=student_id)
    if date:
        q = q.filter_by(date=date)
    if start:
        q = q.filter(m.Shift.date >= start)
    if end:
        q = q.filter(m.Shift.date <= end)
    smap = _student_map(db)
    pnames = {p.post_id: p.post_name for p in db.query(m.Post).all()}
    amap = _attendance_map(db)
    out = []
    for s in q.all():
        d = ser(s)
        st = smap.get(s.student_id, {"name": "", "no": ""})
        d["student_name"] = st["name"]
        d["student_no"] = st["no"]
        d["post_name"] = pnames.get(s.post_id, "")
        att = amap.get(s.shift_id)
        d["attendance"] = att
        d["att_status"] = _att_status(att)
        out.append(d)
    return out


@router.post("/shifts")
def add_shift(body: dict, user: m.UserRole = Depends(require("manager", "center_admin")), db: Session = Depends(get_db)):
    sid, pid, date = body["student_id"], body["post_id"], body["date"]
    if _minutes(body["end_time"]) <= _minutes(body["start_time"]):
        raise HTTPException(400, "结束时间必须晚于开始时间")
    if user.role == "manager":
        post = db.query(m.Post).get(pid)
        if not post or post.dept_id != user.ref_no:
            raise HTTPException(403, "只能为本部门排班")

    new_hours = _hours(body["start_time"], body["end_time"])
    daily_limit = float(_param(db, "daily_limit", 4))
    weekly_limit = float(_param(db, "weekly_limit", 20))
    monthly_limit = float(_param(db, "monthly_limit", 40))

    if _shift_conflict(db, sid, date, body["start_time"], body["end_time"]):
        raise HTTPException(409, "BR1：该学生此时段已有排班，存在冲突")

    same_day = db.query(m.Shift).filter_by(student_id=sid, date=date).all()
    day_hours = sum(_hours(s.start_time, s.end_time) for s in same_day)
    if day_hours + new_hours > daily_limit + 1e-6:
        raise HTTPException(409, f"BR2：单日工时超上限 {daily_limit} 小时")

    month = date[:7]
    month_hours = 0
    week_hours = 0
    week = body.get("week", "")
    for s in db.query(m.Shift).filter_by(student_id=sid).all():
        if s.date[:7] == month:
            month_hours += _hours(s.start_time, s.end_time)
        if week and s.date[:7] == month:
            week_hours += _hours(s.start_time, s.end_time)
    if month_hours + new_hours > monthly_limit + 1e-6:
        raise HTTPException(409, f"BR2：月度工时超上限 {monthly_limit} 小时")
    if week and week_hours + new_hours > weekly_limit + 1e-6:
        raise HTTPException(409, f"BR2：周工时超上限 {weekly_limit} 小时")

    sch = m.Schedule(schedule_id=_next_id(db, m.Schedule, "SC"), post_id=pid, student_id=sid,
                     week=week, publisher=user.login_name, status="已发布")
    db.add(sch)
    db.flush()
    shift = m.Shift(shift_id=_next_id(db, m.Shift, "SH"), schedule_id=sch.schedule_id,
                    post_id=pid, student_id=sid, date=date,
                    start_time=body["start_time"], end_time=body["end_time"],
                    shift_type=body.get("shift_type", "工作日"), status="已发布")
    db.add(shift)
    _log(db, user, "发布排班", sid, detail=f"{date} {body['start_time']}-{body['end_time']}")
    db.commit()
    return ser(shift)


@router.put("/shifts/{shift_id}")
def update_shift(shift_id: str, body: dict, user: m.UserRole = Depends(require("manager", "center_admin")), db: Session = Depends(get_db)):
    shift = db.query(m.Shift).get(shift_id)
    if not shift:
        raise HTTPException(404, "班次不存在")
    if shift.date < date.today().isoformat():
        raise HTTPException(400, "已过期的班次不能再编辑")
    sid, pid, new_date = body["student_id"], body["post_id"], body["date"]
    if _minutes(body["end_time"]) <= _minutes(body["start_time"]):
        raise HTTPException(400, "结束时间必须晚于开始时间")
    if user.role == "manager":
        post = db.query(m.Post).get(pid)
        if not post or post.dept_id != user.ref_no:
            raise HTTPException(403, "只能为本部门排班")
    if _shift_conflict(db, sid, new_date, body["start_time"], body["end_time"], exclude_id=shift_id):
        raise HTTPException(409, "BR1：该学生此时段已有排班，存在冲突")

    shift.post_id = pid
    shift.student_id = sid
    shift.date = new_date
    shift.start_time = body["start_time"]
    shift.end_time = body["end_time"]
    shift.shift_type = body.get("shift_type", "工作日")
    sch = db.query(m.Schedule).filter_by(schedule_id=shift.schedule_id).first()
    if sch:
        sch.post_id = pid
        sch.student_id = sid
        sch.week = body.get("week", sch.week)
    _log(db, user, "编辑排班", shift_id, detail=f"{new_date} {body['start_time']}-{body['end_time']}")
    db.commit()
    return ser(shift)


@router.delete("/shifts/{shift_id}")
def delete_shift(shift_id: str, user: m.UserRole = Depends(require("manager", "center_admin")), db: Session = Depends(get_db)):
    shift = db.query(m.Shift).get(shift_id)
    if not shift:
        raise HTTPException(404, "班次不存在")
    if shift.date < date.today().isoformat():
        raise HTTPException(400, "已过期的班次不能再删除")
    if user.role == "manager":
        post = db.query(m.Post).get(shift.post_id)
        if not post or post.dept_id != user.ref_no:
            raise HTTPException(403, "只能删除本部门班次")
    db.query(m.Schedule).filter_by(schedule_id=shift.schedule_id).delete()
    db.delete(shift)
    _log(db, user, "删除排班", shift_id)
    db.commit()
    return {"ok": True}


# ---------- 考勤与工时 ----------
def _shift_post_map(db):
    return {s.shift_id: s.post_id for s in db.query(m.Shift).all()}


@router.get("/attendance")
def list_attendance(student_id: str = None, abnormal: str = None,
                    user: m.UserRole = Depends(require("student", "manager", "center_admin")), db: Session = Depends(get_db)):
    q = db.query(m.Attendance)
    if user.role == "student":
        q = q.filter_by(student_id=user.ref_no)
    elif user.role == "manager":
        post_ids = _dept_post_ids(db, user.ref_no)
        smap = _shift_post_map(db)
        q = q.filter(m.Attendance.shift_id.in_([k for k, v in smap.items() if v in post_ids]))
    if student_id:
        q = q.filter_by(student_id=student_id)
    if abnormal:
        q = q.filter_by(abnormal_type=abnormal)
    out = [ser(a) for a in q.all()]
    smap = _student_map(db)
    for a in out:
        st = smap.get(a["student_id"], {"name": "", "no": ""})
        a["student_name"] = st["name"]
        a["student_no"] = st["no"]
    return out


@router.post("/attendance/checkin")
def checkin(body: dict, user: m.UserRole = Depends(require("student")), db: Session = Depends(get_db)):
    shift = db.query(m.Shift).get(body["shift_id"])
    if not shift:
        raise HTTPException(404, "班次不存在")
    if shift.student_id != user.ref_no:
        raise HTTPException(403, "只能对本人班次打卡")
    att = m.Attendance(att_id=_next_id(db, m.Attendance, "A"), shift_id=body["shift_id"],
                       student_id=user.ref_no, check_method=body.get("check_method", "扫码"),
                       check_location=body.get("check_location", "岗位现场"), abnormal_type="正常")
    db.add(att)
    _log(db, user, "打卡", body["shift_id"])
    db.commit()
    return ser(att)


@router.put("/attendance/{att_id}/mark")
def mark_attendance(att_id: str, body: dict, user: m.UserRole = Depends(require("manager", "center_admin")), db: Session = Depends(get_db)):
    att = db.query(m.Attendance).get(att_id)
    if not att:
        raise HTTPException(404, "考勤记录不存在")
    if user.role == "manager":
        smap = _shift_post_map(db)
        post = db.query(m.Post).get(smap.get(att.shift_id, ""))
        if not post or post.dept_id != user.ref_no:
            raise HTTPException(403, "只能处理本部门考勤")
    att.abnormal_type = body.get("abnormal_type", "正常")
    _log(db, user, "考勤判定", att_id, detail=att.abnormal_type)
    db.commit()
    return ser(att)


def _shift_hours(shift):
    return _hours(shift.start_time, shift.end_time)


@router.post("/workhours/aggregate")
def aggregate_workhours(body: dict, user: m.UserRole = Depends(require("manager", "center_admin")), db: Session = Depends(get_db)):
    month = body["month"]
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
    _log(db, user, "工时汇总", month, detail=f"{len(grouped)} 条")
    db.commit()
    return {"month": month, "count": len(grouped)}


@router.get("/workhours")
def list_workhours(month: str = None, student_id: str = None,
                   user: m.UserRole = Depends(require("student", "manager", "center_admin")), db: Session = Depends(get_db)):
    q = db.query(m.WorkHour)
    if user.role == "student":
        q = q.filter_by(student_id=user.ref_no)
    elif user.role == "manager":
        q = q.filter(m.WorkHour.post_id.in_(_dept_post_ids(db, user.ref_no)))
    if month:
        q = q.filter_by(month=month)
    if student_id:
        q = q.filter_by(student_id=student_id)
    out = [ser(w) for w in q.all()]
    smap = _student_map(db)
    pnames = {p.post_id: p.post_name for p in db.query(m.Post).all()}
    for w in out:
        st = smap.get(w["student_id"], {"name": "", "no": ""})
        w["student_name"] = st["name"]
        w["student_no"] = st["no"]
        w["post_name"] = pnames.get(w["post_id"], "")
    return out


@router.put("/workhours/{hour_id}/review")
def review_workhour(hour_id: str, body: dict, user: m.UserRole = Depends(require("manager", "center_admin")), db: Session = Depends(get_db)):
    wh = db.query(m.WorkHour).get(hour_id)
    if not wh:
        raise HTTPException(404, "工时单不存在")
    if user.role == "manager":
        post = db.query(m.Post).get(wh.post_id)
        if not post or post.dept_id != user.ref_no:
            raise HTTPException(403, "只能审核本部门工时")
    wh.status = body.get("status", "已审核")
    wh.reviewer = user.login_name
    wh.review_time = datetime.now()
    _log(db, user, "工时审核", hour_id, detail=wh.status)
    db.commit()
    return ser(wh)


# ---------- 薪酬标准 ----------
@router.get("/standards")
def list_standards(user: m.UserRole = Depends(require("center_admin", "finance", "sysadmin")), db: Session = Depends(get_db)):
    rows = db.query(m.PayrollStandard).all()
    pnames = {p.post_id: p.post_name for p in db.query(m.Post).all()}
    out = []
    for r in rows:
        d = ser(r)
        d["post_name"] = pnames.get(r.post_id, "")
        out.append(d)
    return out


@router.put("/standards/{std_id}")
def update_standard(std_id: str, body: dict, user: m.UserRole = Depends(require("center_admin", "sysadmin")), db: Session = Depends(get_db)):
    std = db.query(m.PayrollStandard).get(std_id)
    if not std:
        raise HTTPException(404, "薪酬标准不存在")
    if "hourly_wage" in body:
        std.hourly_wage = body["hourly_wage"]
    if "time_coefficient" in body:
        std.time_coefficient = body["time_coefficient"]
    if "effective_date" in body:
        std.effective_date = body["effective_date"]
    if "expire_date" in body:
        std.expire_date = body["expire_date"]
    _log(db, user, "维护薪酬标准", std_id)
    db.commit()
    return ser(std)


# ---------- 薪酬核算与发放 ----------
@router.get("/payroll")
def list_payroll(month: str = None, user: m.UserRole = Depends(require("center_admin", "finance", "student")), db: Session = Depends(get_db)):
    q = db.query(m.PayrollSheet)
    if user.role == "student":
        q = q.filter_by(student_id=user.ref_no)
    if month:
        q = q.filter_by(month=month)
    out = [ser(s) for s in q.all()]
    smap = _student_map(db)
    pnames = {p.post_id: p.post_name for p in db.query(m.Post).all()}
    for s in out:
        st = smap.get(s["student_id"], {"name": "", "no": ""})
        s["student_name"] = st["name"]
        s["student_no"] = st["no"]
        s["post_name"] = pnames.get(s["post_id"], "")
    return out


@router.post("/payroll/run")
def run_payroll(body: dict, user: m.UserRole = Depends(require("center_admin")), db: Session = Depends(get_db)):
    month = body["month"]
    cap = float(_param(db, "monthly_pay_cap", 1500))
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
        if prev + amount > cap:
            amount = round(max(cap - prev, 0), 2)
        student_total[wh.student_id] = prev + amount
        sheet = m.PayrollSheet(sheet_id=_next_id(db, m.PayrollSheet, "PS"), month=month,
                               student_id=wh.student_id, post_id=wh.post_id,
                               valid_hours=wh.valid_hours, wage=wage, amount=amount, status="待复核")
        db.add(sheet)
        sheets.append(sheet)
    _log(db, user, "月度核算", month, detail=f"{len(sheets)} 单")
    db.commit()
    return {"month": month, "count": len(sheets), "monthly_cap": cap}


@router.put("/payroll/{sheet_id}/review")
def review_sheet(sheet_id: str, body: dict, user: m.UserRole = Depends(require("center_admin")), db: Session = Depends(get_db)):
    sheet = db.query(m.PayrollSheet).get(sheet_id)
    if not sheet:
        raise HTTPException(404, "薪酬单不存在")
    sheet.status = body.get("status", "已锁定")
    _log(db, user, "薪酬复核", sheet_id, detail=sheet.status)
    db.commit()
    return ser(sheet)


@router.post("/payments/{sheet_id}/pay")
def pay(sheet_id: str, body: dict, user: m.UserRole = Depends(require("finance")), db: Session = Depends(get_db)):
    sheet = db.query(m.PayrollSheet).get(sheet_id)
    if not sheet:
        raise HTTPException(404, "薪酬单不存在")
    if sheet.status != "已锁定":
        raise HTTPException(400, "薪酬单未复核锁定，不能发放")
    pay = m.Payment(pay_id=_next_id(db, m.Payment, "PAY"), sheet_id=sheet_id,
                    pay_method=body.get("pay_method", "银行代发"),
                    pay_date=datetime.now().strftime("%Y-%m-%d"), amount=sheet.amount,
                    operator=user.login_name)
    db.add(pay)
    _log(db, user, "登记发放", sheet_id, detail=str(sheet.amount))
    db.commit()
    return ser(pay)


@router.get("/payments")
def list_payments(user: m.UserRole = Depends(require("center_admin", "finance")), db: Session = Depends(get_db)):
    return [ser(p) for p in db.query(m.Payment).all()]


# ---------- 补卡申请 ----------
@router.get("/makeup-requests")
def list_makeup(user: m.UserRole = Depends(require("student", "manager", "center_admin")), db: Session = Depends(get_db)):
    q = db.query(m.MakeUpRequest)
    if user.role == "student":
        q = q.filter_by(student_id=user.ref_no)
    elif user.role == "manager":
        post_ids = _dept_post_ids(db, user.ref_no)
        smap = _shift_post_map(db)
        atts = [a.att_id for a in db.query(m.Attendance).all() if smap.get(a.shift_id) in post_ids]
        q = q.filter(m.MakeUpRequest.att_id.in_(atts))
    out = [ser(x) for x in q.all()]
    smap = _student_map(db)
    for x in out:
        st = smap.get(x["student_id"], {"name": "", "no": ""})
        x["student_name"] = st["name"]
        x["student_no"] = st["no"]
    return out


@router.post("/makeup-requests")
def apply_makeup(body: dict, user: m.UserRole = Depends(require("student")), db: Session = Depends(get_db)):
    att = db.query(m.Attendance).get(body["att_id"])
    if not att:
        raise HTTPException(404, "考勤记录不存在")
    if att.student_id != user.ref_no:
        raise HTTPException(403, "只能为本人考勤申请补卡")
    exist = db.query(m.MakeUpRequest).filter_by(att_id=att.att_id, status="待审批").first()
    if exist:
        raise HTTPException(409, "该记录已有待审批补卡申请")
    req = m.MakeUpRequest(req_id=_next_id(db, m.MakeUpRequest, "MK"), att_id=att.att_id,
                          student_id=user.ref_no, reason=body.get("reason", ""))
    db.add(req)
    _log(db, user, "补卡申请", att.att_id)
    db.commit()
    return ser(req)


@router.put("/makeup-requests/{req_id}/audit")
def audit_makeup(req_id: str, body: dict, user: m.UserRole = Depends(require("manager", "center_admin")), db: Session = Depends(get_db)):
    req = db.query(m.MakeUpRequest).get(req_id)
    if not req:
        raise HTTPException(404, "补卡申请不存在")
    status = body.get("status", "通过")
    req.status = status
    req.reviewer = user.login_name
    req.review_time = datetime.now()
    if status == "通过":
        att = db.query(m.Attendance).get(req.att_id)
        if att:
            att.abnormal_type = "正常"
    _log(db, user, "补卡审批", req_id, detail=status)
    db.commit()
    return ser(req)


# ---------- 请假 / 调班 / 代班 ----------
@router.get("/leave-requests")
def list_leave(user: m.UserRole = Depends(require("student", "manager", "center_admin")), db: Session = Depends(get_db)):
    q = db.query(m.LeaveRequest)
    if user.role == "student":
        q = q.filter_by(student_id=user.ref_no)
    elif user.role == "manager":
        post_ids = _dept_post_ids(db, user.ref_no)
        smap = _shift_post_map(db)
        shifts = [s.shift_id for s in db.query(m.Shift).all() if smap.get(s.shift_id) in post_ids]
        q = q.filter(m.LeaveRequest.shift_id.in_(shifts))
    out = [ser(x) for x in q.all()]
    smap = _student_map(db)
    for x in out:
        st = smap.get(x["student_id"], {"name": "", "no": ""})
        x["student_name"] = st["name"]
        x["student_no"] = st["no"]
        tgt = smap.get(x.get("target_student_id", ""), {"name": "", "no": ""})
        x["target_name"] = tgt["name"]
        x["target_no"] = tgt["no"]
    return out


@router.post("/leave-requests")
def apply_leave(body: dict, user: m.UserRole = Depends(require("student")), db: Session = Depends(get_db)):
    shift = db.query(m.Shift).get(body["shift_id"])
    if not shift:
        raise HTTPException(404, "班次不存在")
    if shift.student_id != user.ref_no:
        raise HTTPException(403, "只能对本人班次申请")
    category = body.get("category", "请假")
    if category == "代班" and not body.get("target_student_id"):
        raise HTTPException(400, "代班需指定代班人")
    req = m.LeaveRequest(req_id=_next_id(db, m.LeaveRequest, "LV"), student_id=user.ref_no,
                         shift_id=shift.shift_id, category=category, reason=body.get("reason", ""),
                         target_student_id=body.get("target_student_id"))
    db.add(req)
    _log(db, user, f"{category}申请", shift.shift_id)
    db.commit()
    return ser(req)


@router.put("/leave-requests/{req_id}/audit")
def audit_leave(req_id: str, body: dict, user: m.UserRole = Depends(require("manager", "center_admin")), db: Session = Depends(get_db)):
    req = db.query(m.LeaveRequest).get(req_id)
    if not req:
        raise HTTPException(404, "申请不存在")
    status = body.get("status", "通过")
    req.status = status
    req.reviewer = user.login_name
    req.review_time = datetime.now()
    _log(db, user, f"{req.category}审批", req_id, detail=status)
    db.commit()
    return ser(req)


# ---------- 参数配置 ----------
@router.get("/params")
def list_params(user: m.UserRole = Depends(auth_user), db: Session = Depends(get_db)):
    return [ser(p) for p in db.query(m.SystemParam).all()]


@router.put("/params")
def update_params(body: dict, user: m.UserRole = Depends(require("center_admin", "sysadmin")), db: Session = Depends(get_db)):
    for k, v in body.items():
        row = db.query(m.SystemParam).filter_by(param_key=k).first()
        if row:
            row.param_value = str(v)
        else:
            db.add(m.SystemParam(param_key=k, param_value=str(v)))
    _log(db, user, "参数配置", "system_param")
    db.commit()
    return {"ok": True}


# ---------- 用户与日志（系统管理） ----------
@router.get("/users")
def list_users(user: m.UserRole = Depends(require("sysadmin")), db: Session = Depends(get_db)):
    out = [ser(u) for u in db.query(m.UserRole).all()]
    smap = _student_map(db)
    depts = {d.dept_id: d.dept_name for d in db.query(m.Department).all()}
    for u in out:
        st = smap.get(u["ref_no"], {"name": "", "no": ""})
        u["ref_name"] = st["name"] or depts.get(u["ref_no"], "")
        u["ref_no_extra"] = st["no"]
    return out


@router.post("/users")
def create_user(body: dict, user: m.UserRole = Depends(require("sysadmin")), db: Session = Depends(get_db)):
    if db.query(m.UserRole).filter_by(login_name=body["login_name"]).first():
        raise HTTPException(409, "登录名已存在")
    u = m.UserRole(user_id=_next_id(db, m.UserRole, "U"), login_name=body["login_name"],
                   password=body.get("password", "123456"), role=body["role"],
                   ref_no=body.get("ref_no", ""))
    db.add(u)
    _log(db, user, "新增账号", body["login_name"])
    db.commit()
    return ser(u)


@router.put("/users/{user_id}")
def update_user(user_id: str, body: dict, operator: m.UserRole = Depends(require("sysadmin")), db: Session = Depends(get_db)):
    u = db.query(m.UserRole).get(user_id)
    if not u:
        raise HTTPException(404, "用户不存在")
    for k in ("role", "ref_no", "status", "password"):
        if k in body:
            setattr(u, k, body[k])
    _log(db, operator, "维护账号", user_id)
    db.commit()
    return ser(u)


@router.get("/logs")
def list_logs(user: m.UserRole = Depends(require("center_admin", "sysadmin")), db: Session = Depends(get_db)):
    rows = db.query(m.OperationLog).order_by(m.OperationLog.op_time.desc()).limit(200).all()
    return [ser(x) for x in rows]


# ---------- 看板（按角色聚合） ----------
@router.get("/dashboard")
def dashboard(user: m.UserRole = Depends(auth_user), db: Session = Depends(get_db)):
    onboard = db.query(m.Recruitment).filter_by(status="在岗").count()
    post_count = db.query(m.Post).count()
    pending_app = db.query(m.Application).filter_by(audit_status="待审核").count()
    abnormal = db.query(m.Attendance).filter(m.Attendance.abnormal_type != "正常").count()
    pending_hour = db.query(m.WorkHour).filter_by(status="待审核").count()
    sheets = db.query(m.PayrollSheet).all()
    unpaid = [s for s in sheets if s.status == "已锁定"]
    unpaid_amount = round(sum(s.amount for s in unpaid), 2)

    data = {"onboard_students": onboard, "post_count": post_count,
            "pending_application": pending_app, "abnormal_attendance": abnormal,
            "pending_workhour": pending_hour, "unpaid_sheets": len(unpaid),
            "unpaid_amount": unpaid_amount}

    # BR8：连续两个月工时为零的在岗学生
    zero_students = []
    if user.role in ("center_admin", "manager", "sysadmin"):
        months = [r.date[:7] for r in db.query(m.Shift).all()]
        last_two = sorted(set(months))[-2:]
        recruits = db.query(m.Recruitment).filter_by(status="在岗").all()
        for r in recruits:
            hours = db.query(m.WorkHour).filter_by(student_id=r.student_id).all()
            recent = [h for h in hours if h.month in last_two]
            if not recent:
                s = db.query(m.Student).get(r.student_id)
                zero_students.append({"student_id": r.student_id,
                                      "student_name": s.name if s else "",
                                      "student_no": s.student_no if s else "",
                                      "post_id": r.post_id})
    data["zero_hour_students"] = zero_students

    # 学生本人视角
    if user.role == "student":
        wh = db.query(m.WorkHour).filter_by(student_id=user.ref_no).all()
        data["my_hours"] = round(sum(h.valid_hours for h in wh), 2)
        my_sheets = [s for s in sheets if s.student_id == user.ref_no]
        data["my_payable"] = round(sum(s.amount for s in my_sheets if s.status == "已锁定"), 2)
        data["my_applications"] = db.query(m.Application).filter_by(student_id=user.ref_no).count()
        data["my_shifts"] = db.query(m.Shift).filter_by(student_id=user.ref_no).count()
    return data
