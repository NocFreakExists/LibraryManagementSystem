CREATE DATABASE IF NOT EXISTS school_lms CHARACTER SET utf8mb4;
USE school_lms;
CREATE TABLE IF NOT EXISTS students (
 student_id VARCHAR(20) PRIMARY KEY,
 roll_no INT NOT NULL,
 name VARCHAR(100) NOT NULL,
 class_no INT NOT NULL,
 section VARCHAR(5) NOT NULL,
 contact_no VARCHAR(20),
 status ENUM('Active','Blocked','Passed Out') NOT NULL DEFAULT 'Active',
 INDEX class_section (class_no,section)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS books (
 book_id VARCHAR(20) PRIMARY KEY,
 title VARCHAR(150) NOT NULL,
 author VARCHAR(100) NOT NULL,
 publisher VARCHAR(100),
 isbn VARCHAR(20),
 subject VARCHAR(50),
 rack_no VARCHAR(20),
 total_copies INT NOT NULL,
 damaged_copies INT NOT NULL DEFAULT 0,
 lost_copies INT NOT NULL DEFAULT 0,
 available_copies INT NOT NULL,
 CHECK (total_copies >= 0 AND available_copies >= 0 AND damaged_copies >= 0 AND lost_copies >= 0
 AND available_copies + damaged_copies + lost_copies <= total_copies)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS loans (
 loan_id INT AUTO_INCREMENT PRIMARY KEY,
 student_id VARCHAR(20) NOT NULL,
 book_id VARCHAR(20) NOT NULL,
 issue_date DATE NOT NULL,
 due_date DATE NOT NULL,
 return_date DATE,
 renewals INT NOT NULL DEFAULT 0,
 status ENUM('Issued','Returned','Lost','Damaged') NOT NULL DEFAULT 'Issued',
 FOREIGN KEY (student_id) REFERENCES students(student_id),
 FOREIGN KEY (book_id) REFERENCES books(book_id),
 INDEX loan_status_due (status,due_date),
 INDEX student_status (student_id,status)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS fines (
 fine_id INT AUTO_INCREMENT PRIMARY KEY,
 loan_id INT NOT NULL,
 amount DECIMAL(10,2) NOT NULL,
 kind ENUM('Overdue','Replacement','Damage') NOT NULL,
 status ENUM('Unpaid','Paid','Waived') NOT NULL DEFAULT 'Unpaid',
 settled_date DATE,
 remarks VARCHAR(255),
 FOREIGN KEY (loan_id) REFERENCES loans(loan_id),
 INDEX fine_status (status)
) ENGINE=InnoDB;
