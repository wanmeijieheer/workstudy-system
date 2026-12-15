import random
from datetime import datetime, date, timedelta
from .models import (
    Department, Student, Post, Application, Recruitment, Schedule, Shift, Attendance,
    WorkHour, PayrollStandard, PayrollSheet, Payment, UserRole, OperationLog,
    MakeUpRequest, LeaveRequest, SystemParam,
)

rng = random.Random(42)

DEPTS = [
    ("D01", "图书馆", "主楼一层", "E101"),
    ("D02", "学院办公室", "学院楼 201", "E102"),
    ("D03", "网络与信息中心", "实验楼 B301", "E103"),
    ("D04", "学生事务中心", "学生活动中心一层", "E104"),
    ("D05", "教务办公室", "教务楼 102", "E105"),
    ("D06", "体育场馆中心", "体育馆 205", "E106"),
]

# post: 编号, 名称, 部门, 内容, 时薪, 周需求时段, 月工时上限, 状态, 系数, 需求人数
POSTS = [
    ("P01", "图书馆上书借还", "D01", "图书上架、借还登记、书架整理", 15.0, "工作日晚间 18:00-20:00", 40, "已发布", 1.1, 4),
    ("P02", "期刊阅览管理", "D01", "期刊归架、阅览区巡场、登记借阅", 15.0, "周末上午 09:00-12:00", 30, "已发布", 1.0, 5),
    ("P03", "办公室助理", "D02", "文件整理、通知录入、资料归档", 14.0, "工作日白天", 40, "已发布", 1.0, 3),
    ("P04", "文印档案整理", "D02", "复印装订、档案分类与入库", 14.0, "工作日下午", 30, "待审核", 1.0, 1),
    ("P05", "机房值班助管", "D03", "机房开门值守、设备登记、工位整理", 17.0, "工作日下午 14:00-17:00", 40, "已发布", 1.0, 3),
    ("P06", "网络设备登记", "D03", "交换机与外设登记、故障单流转", 17.0, "工作日晚间", 30, "已发布", 1.1, 3),
    ("P07", "助学事务咨询", "D04", "资助政策咨询、表格收发、引导办理", 15.0, "工作日白天", 40, "待审核", 1.0, 2),
    ("P08", "活动场地布置", "D04", "活动场地布置、物料搬运、现场协助", 15.0, "周末白天", 30, "已发布", 1.0, 4),
    ("P09", "教务资料录入", "D05", "成绩与排课资料录入、核对归档", 16.0, "工作日下午", 40, "已发布", 1.0, 3),
    ("P10", "考务协助", "D05", "考场布置、试卷收发、签到登记", 16.0, "考试周白天", 30, "待审核", 1.0, 1),
    ("P11", "场馆秩序维护", "D06", "场馆开放值守、秩序引导、场地巡查", 15.0, "晚间 18:00-20:00", 40, "已发布", 1.1, 3),
    ("P12", "器材登记借还", "D06", "体育器材登记、借还核销、清点入库", 15.0, "周末上午", 30, "已发布", 1.0, 3),
]

FIRST = ["蒋", "李", "王", "赵", "陈", "刘", "杨", "黄", "周", "吴",
         "徐", "孙", "胡", "朱", "高", "林", "何", "郭", "马", "罗"]
LAST = ["奥喆", "明轩", "雨欣", "子涵", "浩然", "欣怡", "宇航", "梓萱", "俊杰", "思琪",
        "博文", "雅静", "志强", "晓彤", "建华", "梦琪", "国华", "丽娟", "雪松", "海燕"]
MAJORS = ["软件工程", "计算机科学", "数字媒体", "自动化", "信息安全"]
GRADES = ["2023 级", "2024 级", "2025 级"]

# 班次时段：开始, 结束, 时段标签
SLOTS = [("09:00", "12:00", "上午"), ("14:00", "17:00", "下午"),
         ("18:00", "20:00", "晚间")]
# 周末岗位：班次优先排在周六、周日
WEEKEND_POSTS = {"P02", "P08", "P12"}

PARAMS = [
    ("weekly_limit", "20", "单生周工时上限（小时）"),
    ("daily_limit", "4", "单生日工时上限（小时）"),
    ("monthly_limit", "40", "单生月工时上限（小时）"),
    ("monthly_pay_cap", "1500", "月度应发薪酬封顶（元）"),
    ("transfer_hours", "24", "调班须提前提交（小时）"),
    ("makeup_days", "3", "缺卡补卡时限（日）"),
]


def _hours(start, end):
    sh, sm = map(int, start.split(":"))
    eh, em = map(int, end.split(":"))
    return round((eh * 60 + em - sh * 60 - sm) / 60, 2)


def init_seed(db):
    if db.query(Department).count() > 0:
        return

    # 业务参数
    for key, val, remark in PARAMS:
        db.add(SystemParam(param_key=key, param_value=val, remark=remark))

    # 部门
    for did, name, loc, leader in DEPTS:
        db.add(Department(dept_id=did, dept_name=name, office_location=loc, leader_emp_no=leader))

    # 学生 80 人
    students = []
    for i in range(1, 81):
        sid = f"S{i:03d}"
        sno = f"2024{i:06d}"
        name = FIRST[i % 20] + LAST[(i * 3) % 20]
        phone = f"138{i:08d}"[-11:]
        students.append((sid, name))
        db.add(Student(student_id=sid, student_no=sno, name=name, major=rng.choice(MAJORS),
                       grade=rng.choice(GRADES), phone=phone,
                       available_time="工作日晚间、周末", status="在岗"))

    # 岗位 + 薪酬标准
    for pid, pname, did, content, wage, slots, limit, status, coef, headcount in POSTS:
        db.add(Post(post_id=pid, post_name=pname, dept_id=did, work_content=content,
                    headcount=headcount, hourly_wage=wage, weekly_slots=slots,
                    monthly_hour_limit=limit, status=status))
        db.add(PayrollStandard(std_id=f"STD{pid[1:]}", post_id=pid, hourly_wage=wage,
                               time_coefficient=coef, effective_date="2026-01-01",
                               expire_date="2026-12-31"))

    # 录用 44 人，按岗位轮排
    recruits = []
    for i in range(44):
        sid, sname = students[i]
        pid = POSTS[i % len(POSTS)][0]
        onboard = "2026-09-01" if i % 2 == 0 else "2026-09-15"
        db.add(Recruitment(recruit_id=f"R{i+1:03d}", student_id=sid, post_id=pid,
                           recruit_time=datetime(2026, 9, 1 if i % 2 == 0 else 15, 9, 30 + i % 9),
                           onboard_date=onboard, status="在岗"))
        recruits.append((sid, pid))
        db.add(Application(app_id=f"A{i+1:03d}", student_id=sid, post_id=pid,
                           preference_order=1,
                           apply_time=datetime(2026, 9, 1 + i % 20, 10, i % 50),
                           audit_status="已录用"))

    # 额外两名在岗学生暂未排班次，用于演示 BR8 零工时提醒
    db.add(Recruitment(recruit_id="R045", student_id="S045", post_id="P02",
                       recruit_time=datetime(2026, 9, 20, 10, 0), onboard_date="2026-09-20", status="在岗"))
    db.add(Recruitment(recruit_id="R046", student_id="S046", post_id="P08",
                       recruit_time=datetime(2026, 9, 20, 10, 0), onboard_date="2026-09-20", status="在岗"))

    # 额外申请：待审核 / 通过 / 驳回
    extra_status = ["待审核"] * 10 + ["通过"] * 8 + ["驳回"] * 6
    rng.shuffle(extra_status)
    used = set(recruits)
    app_no = len(recruits) + 1
    for st in extra_status:
        sid, _ = rng.choice(students)
        pid = rng.choice(POSTS)[0]
        if (sid, pid) in used:
            continue
        used.add((sid, pid))
        db.add(Application(app_id=f"A{app_no:03d}", student_id=sid, post_id=pid,
                           preference_order=rng.randint(1, 3),
                           apply_time=datetime(2026, 12, rng.randint(1, 12), rng.randint(9, 18)),
                           audit_status=st))
        app_no += 1

    # 排班 + 班次 + 考勤：覆盖过去三周、本周、下周共 5 周，周一到周日
    today = date.today()
    monday0 = today - timedelta(days=today.weekday())
    week_mondays = [monday0 + timedelta(days=7 * k) for k in range(-3, 2)]
    weekday_pool, weekend_pool = [], []
    cur_weekday, cur_weekend = [], []
    for mon in week_mondays:
        for wd in range(7):
            d = mon + timedelta(days=wd)
            if wd >= 5:
                weekend_pool.append(d)
                if mon == monday0:
                    cur_weekend.append(d)
            else:
                weekday_pool.append(d)
                if mon == monday0:
                    cur_weekday.append(d)

    shift_no = 1
    att_no = 1
    shift_records = []
    att_records = []
    conflict = {}
    for sid, pid in recruits:
        weekend_post = pid in WEEKEND_POSTS
        pool = weekend_pool if weekend_post else weekday_pool
        cur_pool = cur_weekend if weekend_post else cur_weekday
        for j in range(rng.randint(4, 6)):
            day = rng.choice(cur_pool if j == 0 else pool)
            slot = rng.choice(SLOTS)
            shift_date = day.isoformat()
            weekend_day = day.weekday() >= 5
            if slot[2] == "晚间":
                shift_type = "夜间"
            elif weekend_day:
                shift_type = "节假日"
            else:
                shift_type = "工作日"
            key = (sid, shift_date)
            busy = conflict.get(key, [])
            if any(slot[0] < b[1] and slot[1] > b[0] for b in busy):
                continue
            busy.append((slot[0], slot[1]))
            conflict[key] = busy
            shift_id = f"SH{shift_no:03d}"
            week_monday = (day - timedelta(days=day.weekday())).isoformat()
            db.add(Schedule(schedule_id=f"SC{shift_no:03d}", post_id=pid, student_id=sid,
                            week=week_monday, publisher="admin1", status="已发布"))
            db.add(Shift(shift_id=shift_id, schedule_id=f"SC{shift_no:03d}", post_id=pid, student_id=sid, date=shift_date,
                         start_time=slot[0], end_time=slot[1], shift_type=shift_type, status="已发布"))
            abnormal = rng.choices(["正常", "缺卡", "迟到"], [0.78, 0.11, 0.11])[0]
            att_id = f"A{att_no:03d}"
            db.add(Attendance(att_id=att_id, shift_id=shift_id, student_id=sid,
                              check_time=datetime(day.year, day.month, day.day,
                                                  int(slot[0][:2]), rng.randint(0, 59)),
                              check_method=rng.choice(["扫码", "定位"]),
                              check_location="岗位现场", abnormal_type=abnormal))
            shift_records.append((shift_id, sid, pid, shift_date, shift_type))
            att_records.append((att_id, sid, shift_id, abnormal))
            shift_no += 1
            att_no += 1

    # 补卡申请：部分缺卡记录提交补卡
    mk_no = 1
    for att_id, sid, shift_id, abnormal in att_records:
        if abnormal == "缺卡" and mk_no <= 8:
            status = "通过" if mk_no <= 3 else "待审批"
            db.add(MakeUpRequest(req_id=f"MK{mk_no:03d}", att_id=att_id, student_id=sid,
                                 reason="现场漏打卡，申请补卡", apply_time=datetime(2026, 12, 10, 12, 0),
                                 status=status, reviewer="admin1" if status == "通过" else None,
                                 review_time=datetime(2026, 12, 11, 9, 0) if status == "通过" else None))
            if status == "通过":
                att = db.query(Attendance).get(att_id)
                if att:
                    att.abnormal_type = "正常"
            mk_no += 1

    # 请假 / 调班 / 代班申请
    lv_no = 1
    cats = ["请假", "调班", "代班"]
    for shift_id, sid, pid, shift_date, stype in shift_records[:12]:
        cat = cats[lv_no % 3]
        target = students[(int(sid[1:]) % 80)][0] if cat == "代班" else None
        db.add(LeaveRequest(req_id=f"LV{lv_no:03d}", student_id=sid, shift_id=shift_id,
                           category=cat, reason="个人事务，申请" + cat, target_student_id=target,
                           apply_time=datetime(2026, 12, 9, 18, 0),
                           status="待审批" if lv_no > 4 else "通过",
                           reviewer="admin1" if lv_no <= 4 else None,
                           review_time=datetime(2026, 12, 10, 10, 0) if lv_no <= 4 else None))
        lv_no += 1

    # 工时汇总：按 学生+岗位+月份 统计正常班次
    db.flush()
    shift_map = {s.shift_id: s for s in db.query(Shift).all()}
    atts = db.query(Attendance).all()
    grouped = {}
    for a in atts:
        if a.abnormal_type != "正常":
            continue
        sh = shift_map[a.shift_id]
        month = sh.date[:7]
        key = (a.student_id, sh.post_id, month)
        grouped[key] = grouped.get(key, 0) + _hours(sh.start_time, sh.end_time)

    hour_no = 1
    hour_rows = []
    for (sid, pid, month), hours in sorted(grouped.items()):
        if month == "2026-11":
            status = "已审核" if rng.random() < 0.8 else "待审核"
            reviewer = "admin1" if status == "已审核" else ""
        else:
            status = "已审核" if rng.random() < 0.25 else "待审核"
            reviewer = "admin1" if status == "已审核" else ""
        db.add(WorkHour(hour_id=f"W{hour_no:03d}", student_id=sid, post_id=pid, month=month,
                         valid_hours=round(hours, 2), status=status, reviewer=reviewer,
                         review_time=datetime(2026, 12, 6, 10, 20) if status == "已审核" else None))
        hour_rows.append((sid, pid, month, hours, status))
        hour_no += 1

    # 保证演示账号 S001 在 2026-11 有一条已审核工时
    if not any(h[0] == "S001" and h[2] == "2026-11" for h in hour_rows):
        pid = recruits[0][1]
        hours = 6.0
        db.add(WorkHour(hour_id=f"W{hour_no:03d}", student_id="S001", post_id=pid, month="2026-11",
                         valid_hours=hours, status="已审核", reviewer="admin1",
                         review_time=datetime(2026, 12, 6, 10, 20)))
        hour_rows.append(("S001", pid, "2026-11", hours, "已审核"))
        hour_no += 1

    # 薪酬核算：已审核工时生成薪酬单
    std_map = {p.post_id: p for p in db.query(PayrollStandard).all()}
    sheet_no = 1
    locked = []
    for sid, pid, month, hours, status in hour_rows:
        if status != "已审核":
            continue
        std = std_map[pid]
        amount = round(hours * std.hourly_wage * std.time_coefficient, 2)
        if month == "2026-11":
            sheet_status = "已锁定" if rng.random() < 0.75 else "待复核"
        else:
            sheet_status = "待复核"
        sheet_id = f"PS{sheet_no:03d}"
        db.add(PayrollSheet(sheet_id=sheet_id, month=month, student_id=sid, post_id=pid,
                            valid_hours=round(hours, 2), wage=std.hourly_wage,
                            amount=amount, status=sheet_status))
        if sheet_status == "已锁定":
            locked.append((sheet_id, amount))
        sheet_no += 1

    # 发放记录
    for i, (sheet_id, amount) in enumerate(locked):
        db.add(Payment(pay_id=f"PAY{i+1:03d}", sheet_id=sheet_id, pay_method="银行代发",
                       pay_date="2026-12-05", amount=amount, operator="finance1"))

    # 操作日志
    op_detail = {
        "登录": "登录系统",
        "审核申请": "审核岗位申请",
        "排班": "发布或调整排班",
        "工时审核": "审核工时单",
        "薪酬核算": "核算月度薪酬",
        "发放": "登记薪酬发放",
    }
    op_types = list(op_detail.keys())
    for i in range(30):
        ot = rng.choice(op_types)
        db.add(OperationLog(user_id=rng.choice(["admin1", "manager1", "finance1", "student1"]),
                            op_type=ot, op_target="勤工助学业务",
                            op_time=datetime(2026, 12, rng.randint(1, 13), rng.randint(8, 20)),
                            result="成功", detail=op_detail[ot]))

    # 演示账号
    db.add_all([
        UserRole(user_id="U01", login_name="student1", password="123456", role="student", ref_no="S001"),
        UserRole(user_id="U02", login_name="manager1", password="123456", role="manager", ref_no="D01"),
        UserRole(user_id="U03", login_name="admin1", password="123456", role="center_admin", ref_no="D01"),
        UserRole(user_id="U04", login_name="finance1", password="123456", role="finance", ref_no="D01"),
        UserRole(user_id="U05", login_name="sys1", password="123456", role="sysadmin", ref_no=""),
    ])

    db.commit()
