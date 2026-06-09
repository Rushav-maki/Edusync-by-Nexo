CREATE DATABASE IF NOT EXISTS edusync;
USE edusync;

-- ===========================
-- AUTH USERS
-- ===========================

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(190) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,

    role ENUM(
        'Teacher',
        'Student',
        'Parent',
        'Admin'
    ) NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===========================
-- SCHOOL TABLE
-- ===========================

CREATE TABLE schools (
    id INT AUTO_INCREMENT PRIMARY KEY,
    school_name VARCHAR(150) NOT NULL,
    address TEXT,
    phone VARCHAR(30),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===========================
-- STUDENTS
-- ===========================

CREATE TABLE students (

    id INT AUTO_INCREMENT PRIMARY KEY,

    user_id INT UNIQUE,
    school_id INT,

    grade VARCHAR(10),
    section VARCHAR(10),

    board ENUM(
        'NEB',
        'A_LEVELS',
        'IB'
    ),

    admission_number VARCHAR(50),

    FOREIGN KEY(user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    FOREIGN KEY(school_id)
        REFERENCES schools(id)
        ON DELETE CASCADE
);

-- ===========================
-- TEACHERS
-- ===========================

CREATE TABLE teachers (

    id INT AUTO_INCREMENT PRIMARY KEY,

    user_id INT UNIQUE,
    school_id INT,

    department VARCHAR(100),

    FOREIGN KEY(user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    FOREIGN KEY(school_id)
        REFERENCES schools(id)
        ON DELETE CASCADE
);

-- ===========================
-- PARENTS
-- ===========================

CREATE TABLE parents (

    id INT AUTO_INCREMENT PRIMARY KEY,

    user_id INT UNIQUE,

    school_id INT,

    phone VARCHAR(30),

    FOREIGN KEY(user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    FOREIGN KEY(school_id)
        REFERENCES schools(id)
        ON DELETE CASCADE
);

-- ===========================
-- STUDENT_PARENT LINK
-- ===========================

CREATE TABLE parent_student (

    id INT AUTO_INCREMENT PRIMARY KEY,

    parent_id INT,
    student_id INT,

    relationship ENUM(
        'Father',
        'Mother',
        'Guardian'
    ),

    FOREIGN KEY(parent_id)
        REFERENCES parents(id)
        ON DELETE CASCADE,

    FOREIGN KEY(student_id)
        REFERENCES students(id)
        ON DELETE CASCADE
);

-- ===========================
-- ASSIGNMENTS
-- ===========================

CREATE TABLE assignments (

    id INT AUTO_INCREMENT PRIMARY KEY,

    teacher_id INT,

    title VARCHAR(150),
    description TEXT,

    subject VARCHAR(60),

    due_date DATETIME,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(teacher_id)
        REFERENCES teachers(id)
        ON DELETE CASCADE
);

-- ===========================
-- STUDENT SUBMISSIONS
-- ===========================

CREATE TABLE assignment_submissions (

    id INT AUTO_INCREMENT PRIMARY KEY,

    assignment_id INT,
    student_id INT,

    submission_text TEXT,

    score INT DEFAULT NULL,

    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(assignment_id)
        REFERENCES assignments(id)
        ON DELETE CASCADE,

    FOREIGN KEY(student_id)
        REFERENCES students(id)
        ON DELETE CASCADE
);

-- ===========================
-- QUIZ ATTEMPTS
-- ===========================

CREATE TABLE quiz_attempts (

    id INT AUTO_INCREMENT PRIMARY KEY,

    student_id INT,

    subject VARCHAR(60),

    topic VARCHAR(60),

    score INT,

    total_questions INT,

    attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(student_id)
        REFERENCES students(id)
        ON DELETE CASCADE
);

-- ===========================
-- AI CHAT HISTORY
-- ===========================

CREATE TABLE ai_chat_history (

    id INT AUTO_INCREMENT PRIMARY KEY,

    student_id INT,

    role ENUM(
        'user',
        'assistant'
    ),

    message TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(student_id)
        REFERENCES students(id)
        ON DELETE CASCADE
);

-- ===========================
-- ANNOUNCEMENTS
-- ===========================

CREATE TABLE announcements (

    id INT AUTO_INCREMENT PRIMARY KEY,

    school_id INT,

    title VARCHAR(150),

    message TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(school_id)
        REFERENCES schools(id)
        ON DELETE CASCADE
);

-- ===========================
-- STREAKS
-- ===========================

CREATE TABLE streak_logs (

    id INT AUTO_INCREMENT PRIMARY KEY,

    student_id INT,

    activity_date DATE,

    streak_count INT,

    UNIQUE(student_id, activity_date),

    FOREIGN KEY(student_id)
        REFERENCES students(id)
        ON DELETE CASCADE
);