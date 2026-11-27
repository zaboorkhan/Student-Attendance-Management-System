CREATE DATABASE IF NOT EXISTS attendance_db;

USE attendance_db;


-- Students Table

CREATE TABLE IF NOT EXISTS students (

    id INT AUTO_INCREMENT PRIMARY KEY,

    roll_no VARCHAR(20) UNIQUE NOT NULL,

    name VARCHAR(100) NOT NULL,

    department VARCHAR(100),

    semester INT,

    email VARCHAR(100)

);


-- Attendance Table

CREATE TABLE IF NOT EXISTS attendance (

    id INT AUTO_INCREMENT PRIMARY KEY,

    student_id INT NOT NULL,

    attendance_date DATE NOT NULL,

    status ENUM('Present', 'Absent', 'Late') NOT NULL,

    FOREIGN KEY (student_id)
        REFERENCES students(id)
        ON DELETE CASCADE,

    UNIQUE (student_id, attendance_date)

);
