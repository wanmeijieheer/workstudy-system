-- 校园勤工助学岗位排班与薪酬管理系统 MySQL 8.0 建库脚本
-- 包含：17 张表、3 个视图、关键触发器（冲突拒绝 / 超工时告警 / 薪酬封顶）

CREATE DATABASE IF NOT EXISTS workstudy DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE workstudy;

-- ---------- 基础数据 ----------
CREATE TABLE department (
  dept_id        VARCHAR(20) PRIMARY KEY,
  dept_name      VARCHAR(50) NOT NULL,
  office_location VARCHAR(100),
  leader_emp_no  VARCHAR(20)
) ENGINE=InnoDB;

CREATE TABLE student (
  student_id     VARCHAR(20) PRIMARY KEY,
  name           VARCHAR(30) NOT NULL,
  college        VARCHAR(50),
  major          VARCHAR(50),
  grade          VARCHAR(10),
  phone          VARCHAR(20),
  available_time VARCHAR(200),
  status         VARCHAR(10) DEFAULT '在岗'
) ENGINE=InnoDB;

CREATE TABLE post (
  post_id           VARCHAR(20) PRIMARY KEY,
  post_name         VARCHAR(50) NOT NULL,
  dept_id           VARCHAR(20) NOT NULL,
  work_content      VARCHAR(200),
  headcount         INT DEFAULT 1,
  hourly_wage       DECIMAL(8,2) DEFAULT 15.00,
  weekly_slots      VARCHAR(200),
  monthly_hour_limit DECIMAL(6,1) DEFAULT 40,
  status            VARCHAR(10) DEFAULT '待审核',
  FOREIGN KEY (dept_id) REFERENCES department(dept_id)
) ENGINE=InnoDB;

-- ---------- 过程数据 ----------
CREATE TABLE application (
  app_id          VARCHAR(20) PRIMARY KEY,
  student_id      VARCHAR(20) NOT NULL,
  post_id         VARCHAR(20) NOT NULL,
  preference_order INT DEFAULT 1,
  apply_time      DATETIME DEFAULT CURRENT_TIMESTAMP,
  audit_status    VARCHAR(10) DEFAULT '待审核',
  UNIQUE KEY uk_student_post (student_id, post_id),
  FOREIGN KEY (student_id) REFERENCES student(student_id),
  FOREIGN KEY (post_id) REFERENCES post(post_id)
) ENGINE=InnoDB;

CREATE TABLE recruitment (
  recruit_id    VARCHAR(20) PRIMARY KEY,
  student_id    VARCHAR(20) NOT NULL,
  post_id       VARCHAR(20) NOT NULL,
  recruit_time  DATETIME DEFAULT CURRENT_TIMESTAMP,
  onboard_date  VARCHAR(20),
  offboard_date VARCHAR(20),
  status        VARCHAR(10) DEFAULT '在岗',
  FOREIGN KEY (student_id) REFERENCES student(student_id),
  FOREIGN KEY (post_id) REFERENCES post(post_id)
) ENGINE=InnoDB;

CREATE TABLE schedule (
  schedule_id VARCHAR(20) PRIMARY KEY,
  post_id     VARCHAR(20) NOT NULL,
  student_id  VARCHAR(20) NOT NULL,
  week        VARCHAR(20),
  publisher   VARCHAR(20),
  status      VARCHAR(10) DEFAULT '草稿',
  FOREIGN KEY (post_id) REFERENCES post(post_id),
  FOREIGN KEY (student_id) REFERENCES student(student_id)
) ENGINE=InnoDB;

CREATE TABLE shift (
  shift_id    VARCHAR(20) PRIMARY KEY,
  schedule_id VARCHAR(20),
  post_id     VARCHAR(20) NOT NULL,
  student_id  VARCHAR(20) NOT NULL,
  date        VARCHAR(20) NOT NULL,
  start_time  VARCHAR(10) NOT NULL,
  end_time    VARCHAR(10) NOT NULL,
  shift_type  VARCHAR(10) DEFAULT '工作日',
  status      VARCHAR(10) DEFAULT '已发布',
  FOREIGN KEY (post_id) REFERENCES post(post_id),
  FOREIGN KEY (student_id) REFERENCES student(student_id)
) ENGINE=InnoDB;

CREATE TABLE attendance (
  att_id       VARCHAR(20) PRIMARY KEY,
  shift_id     VARCHAR(20) NOT NULL,
  student_id   VARCHAR(20) NOT NULL,
  check_time   DATETIME DEFAULT CURRENT_TIMESTAMP,
  check_method VARCHAR(10),
  check_location VARCHAR(100),
  abnormal_type VARCHAR(20) DEFAULT '正常',
  FOREIGN KEY (shift_id) REFERENCES shift(shift_id),
  FOREIGN KEY (student_id) REFERENCES student(student_id)
) ENGINE=InnoDB;

CREATE TABLE work_hour (
  hour_id    VARCHAR(20) PRIMARY KEY,
  student_id VARCHAR(20) NOT NULL,
  post_id    VARCHAR(20) NOT NULL,
  month      VARCHAR(10) NOT NULL,
  valid_hours DECIMAL(6,1) DEFAULT 0,
  status     VARCHAR(10) DEFAULT '待审核',
  reviewer   VARCHAR(20),
  review_time DATETIME,
  FOREIGN KEY (student_id) REFERENCES student(student_id),
  FOREIGN KEY (post_id) REFERENCES post(post_id)
) ENGINE=InnoDB;

-- ---------- 补卡 / 请假调班代班 ----------
CREATE TABLE makeup_request (
  req_id      VARCHAR(20) PRIMARY KEY,
  att_id      VARCHAR(20) NOT NULL,
  student_id  VARCHAR(20) NOT NULL,
  reason      VARCHAR(200),
  apply_time  DATETIME DEFAULT CURRENT_TIMESTAMP,
  status      VARCHAR(10) DEFAULT '待审批',
  reviewer    VARCHAR(20),
  review_time DATETIME,
  FOREIGN KEY (att_id) REFERENCES attendance(att_id),
  FOREIGN KEY (student_id) REFERENCES student(student_id)
) ENGINE=InnoDB;

CREATE TABLE leave_request (
  req_id           VARCHAR(20) PRIMARY KEY,
  student_id       VARCHAR(20) NOT NULL,
  shift_id         VARCHAR(20) NOT NULL,
  category         VARCHAR(10) DEFAULT '请假',
  reason           VARCHAR(200),
  target_student_id VARCHAR(20),
  apply_time       DATETIME DEFAULT CURRENT_TIMESTAMP,
  status           VARCHAR(10) DEFAULT '待审批',
  reviewer         VARCHAR(20),
  review_time      DATETIME,
  FOREIGN KEY (student_id) REFERENCES student(student_id),
  FOREIGN KEY (shift_id) REFERENCES shift(shift_id)
) ENGINE=InnoDB;

-- ---------- 结果数据 ----------
CREATE TABLE payroll_standard (
  std_id         VARCHAR(20) PRIMARY KEY,
  post_id        VARCHAR(20) NOT NULL,
  hourly_wage    DECIMAL(8,2) DEFAULT 15.00,
  time_coefficient DECIMAL(3,2) DEFAULT 1.00,
  effective_date VARCHAR(20),
  expire_date    VARCHAR(20),
  FOREIGN KEY (post_id) REFERENCES post(post_id)
) ENGINE=InnoDB;

CREATE TABLE payroll_sheet (
  sheet_id    VARCHAR(20) PRIMARY KEY,
  month       VARCHAR(10) NOT NULL,
  student_id  VARCHAR(20) NOT NULL,
  post_id     VARCHAR(20) NOT NULL,
  valid_hours DECIMAL(6,1) DEFAULT 0,
  wage        DECIMAL(8,2) DEFAULT 15.00,
  amount      DECIMAL(10,2) DEFAULT 0,
  status      VARCHAR(10) DEFAULT '待复核',
  FOREIGN KEY (student_id) REFERENCES student(student_id),
  FOREIGN KEY (post_id) REFERENCES post(post_id)
) ENGINE=InnoDB;

CREATE TABLE payment (
  pay_id    VARCHAR(20) PRIMARY KEY,
  sheet_id  VARCHAR(20) NOT NULL,
  pay_method VARCHAR(10),
  pay_date  VARCHAR(20),
  amount    DECIMAL(10,2) DEFAULT 0,
  operator  VARCHAR(20),
  FOREIGN KEY (sheet_id) REFERENCES payroll_sheet(sheet_id)
) ENGINE=InnoDB;

-- ---------- 支撑数据 ----------
CREATE TABLE user_role (
  user_id    VARCHAR(20) PRIMARY KEY,
  login_name VARCHAR(30) NOT NULL UNIQUE,
  password   VARCHAR(30) DEFAULT '123456',
  role       VARCHAR(20) NOT NULL,
  ref_no     VARCHAR(20),
  status     VARCHAR(10) DEFAULT '启用'
) ENGINE=InnoDB;

CREATE TABLE operation_log (
  log_id    BIGINT PRIMARY KEY AUTO_INCREMENT,
  user_id   VARCHAR(20),
  op_type   VARCHAR(20),
  op_target VARCHAR(50),
  op_time   DATETIME DEFAULT CURRENT_TIMESTAMP,
  result    VARCHAR(20),
  detail    VARCHAR(200)
) ENGINE=InnoDB;

CREATE TABLE system_param (
  param_key   VARCHAR(30) PRIMARY KEY,
  param_value VARCHAR(50),
  remark      VARCHAR(100)
) ENGINE=InnoDB;

-- ---------- 视图 ----------
-- 月度工时汇总
CREATE OR REPLACE VIEW v_monthly_hours AS
SELECT student_id, post_id, month, SUM(valid_hours) AS total_hours
FROM work_hour
GROUP BY student_id, post_id, month;

-- 岗位在岗人数与在岗率
CREATE OR REPLACE VIEW v_post_onboard AS
SELECT p.post_id, p.post_name, p.dept_id, p.headcount,
       COUNT(r.recruit_id) AS onboard_count
FROM post p
LEFT JOIN recruitment r ON r.post_id = p.post_id AND r.status = '在岗'
GROUP BY p.post_id, p.post_name, p.dept_id, p.headcount;

-- 待审批补卡清单
CREATE OR REPLACE VIEW v_pending_makeup AS
SELECT mk.req_id, mk.att_id, mk.student_id, s.name, a.shift_id,
       mk.apply_time, mk.status, mk.reason
FROM makeup_request mk
JOIN attendance a ON a.att_id = mk.att_id
JOIN student s ON s.student_id = mk.student_id
WHERE mk.status = '待审批';

-- ---------- 触发器 ----------
-- 1. 排班冲突拒绝：同一学生同一天时段重叠则阻止插入
DELIMITER //
CREATE TRIGGER trg_shift_conflict BEFORE INSERT ON shift
FOR EACH ROW
BEGIN
  IF EXISTS (
    SELECT 1 FROM shift
    WHERE student_id = NEW.student_id AND date = NEW.date
      AND TIME_TO_SEC(NEW.start_time) < TIME_TO_SEC(end_time)
      AND TIME_TO_SEC(NEW.end_time) > TIME_TO_SEC(start_time)
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '该学生此时段已有排班，存在冲突';
  END IF;
END //
DELIMITER ;

-- 2. 超工时告警：工时单超过岗位月上限时阻止并提示
DELIMITER //
CREATE TRIGGER trg_hour_limit BEFORE INSERT ON work_hour
FOR EACH ROW
BEGIN
  DECLARE limit_hours DECIMAL(6,1);
  SELECT monthly_hour_limit INTO limit_hours FROM post WHERE post_id = NEW.post_id;
  IF NEW.valid_hours > limit_hours THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '工时超过岗位月度上限，请进入异常清单处理';
  END IF;
END //
DELIMITER ;

-- 3. 薪酬封顶：月度应发超过封顶值时按封顶值写入
DELIMITER //
CREATE TRIGGER trg_payroll_cap BEFORE INSERT ON payroll_sheet
FOR EACH ROW
BEGIN
  IF NEW.amount > 1500.00 THEN
    SET NEW.amount = 1500.00;
  END IF;
END //
DELIMITER ;
