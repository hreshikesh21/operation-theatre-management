-- Operation Theatre Management System Database Schema

-- Users table for authentication
CREATE TABLE users (
    user_id INT PRIMARY KEY IDENTITY(1,1),
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('admin', 'doctor', 'nurse', 'staff')),
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(15),
    is_active BIT DEFAULT 1,
    created_at DATETIME2 DEFAULT GETDATE()
);

-- Patients table
CREATE TABLE patients (
    patient_id INT PRIMARY KEY IDENTITY(1,1),
    patient_number VARCHAR(20) UNIQUE NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(10) NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    phone VARCHAR(15),
    emergency_contact VARCHAR(100),
    address TEXT,
    medical_history TEXT,
    allergies TEXT,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE()
);

-- Operation Theatres table
CREATE TABLE operation_theatres (
    theatre_id INT PRIMARY KEY IDENTITY(1,1),
    theatre_name VARCHAR(50) NOT NULL,
    theatre_number VARCHAR(10) UNIQUE NOT NULL,
    location VARCHAR(100),
    capacity INT DEFAULT 10,
    equipment_list TEXT,
    is_available BIT DEFAULT 1,
    maintenance_status VARCHAR(20) DEFAULT 'operational' CHECK (maintenance_status IN ('operational', 'maintenance', 'cleaning')),
    created_at DATETIME2 DEFAULT GETDATE()
);

-- Staff table
CREATE TABLE staff (
    staff_id INT PRIMARY KEY IDENTITY(1,1),
    staff_number VARCHAR(20) UNIQUE NOT NULL,
    user_id INT FOREIGN KEY REFERENCES users(user_id),
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    specialization VARCHAR(100),
    department VARCHAR(50),
    qualification VARCHAR(200),
    experience_years INT DEFAULT 0,
    is_available BIT DEFAULT 1,
    created_at DATETIME2 DEFAULT GETDATE()
);

-- Surgery Types table
CREATE TABLE surgery_types (
    surgery_type_id INT PRIMARY KEY IDENTITY(1,1),
    surgery_name VARCHAR(100) NOT NULL,
    estimated_duration_minutes INT NOT NULL,
    required_equipment TEXT,
    category VARCHAR(50),
    complexity_level VARCHAR(20) CHECK (complexity_level IN ('Low', 'Medium', 'High', 'Critical')),
    created_at DATETIME2 DEFAULT GETDATE()
);

-- Surgery Schedules table
CREATE TABLE surgery_schedules (
    schedule_id INT PRIMARY KEY IDENTITY(1,1),
    patient_id INT NOT NULL FOREIGN KEY REFERENCES patients(patient_id),
    theatre_id INT NOT NULL FOREIGN KEY REFERENCES operation_theatres(theatre_id),
    surgery_type_id INT NOT NULL FOREIGN KEY REFERENCES surgery_types(surgery_type_id),
    primary_surgeon_id INT NOT NULL FOREIGN KEY REFERENCES staff(staff_id),
    scheduled_date DATE NOT NULL,
    scheduled_start_time TIME NOT NULL,
    estimated_end_time TIME NOT NULL,
    actual_start_time TIME,
    actual_end_time TIME,
    status VARCHAR(20) DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'in_progress', 'completed', 'cancelled', 'postponed')),
    pre_op_notes TEXT,
    post_op_notes TEXT,
    complications TEXT,
    priority_level VARCHAR(20) DEFAULT 'normal' CHECK (priority_level IN ('low', 'normal', 'high', 'emergency')),
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE()
);

-- Surgery Team table (for assigning multiple staff to a surgery)
CREATE TABLE surgery_team (
    team_id INT PRIMARY KEY IDENTITY(1,1),
    schedule_id INT NOT NULL FOREIGN KEY REFERENCES surgery_schedules(schedule_id),
    staff_id INT NOT NULL FOREIGN KEY REFERENCES staff(staff_id),
    role_in_surgery VARCHAR(50) NOT NULL, -- e.g., 'Primary Surgeon', 'Assistant', 'Anesthesiologist', 'Nurse'
    created_at DATETIME2 DEFAULT GETDATE()
);

-- Equipment table
CREATE TABLE equipment (
    equipment_id INT PRIMARY KEY IDENTITY(1,1),
    equipment_name VARCHAR(100) NOT NULL,
    equipment_code VARCHAR(20) UNIQUE NOT NULL,
    category VARCHAR(50),
    theatre_id INT FOREIGN KEY REFERENCES operation_theatres(theatre_id),
    status VARCHAR(20) DEFAULT 'available' CHECK (status IN ('available', 'in_use', 'maintenance', 'damaged')),
    last_maintenance_date DATE,
    next_maintenance_date DATE,
    purchase_date DATE,
    warranty_expiry DATE,
    created_at DATETIME2 DEFAULT GETDATE()
);

-- Audit Log table
CREATE TABLE audit_log (
    log_id INT PRIMARY KEY IDENTITY(1,1),
    table_name VARCHAR(50) NOT NULL,
    operation_type VARCHAR(10) NOT NULL CHECK (operation_type IN ('INSERT', 'UPDATE', 'DELETE')),
    record_id INT NOT NULL,
    old_values TEXT,
    new_values TEXT,
    user_id INT FOREIGN KEY REFERENCES users(user_id),
    timestamp DATETIME2 DEFAULT GETDATE()
);

-- Insert some sample data
INSERT INTO users (username, password_hash, role, full_name, email, phone) VALUES
('admin', 'admin123hash', 'admin', 'System Administrator', 'admin@hospital.com', '1234567890'),
('dr.smith', 'dr.smith123hash', 'doctor', 'Dr. John Smith', 'j.smith@hospital.com', '1234567891'),
('nurse.jane', 'nurse.jane123hash', 'nurse', 'Jane Doe', 'j.doe@hospital.com', '1234567892');

INSERT INTO operation_theatres (theatre_name, theatre_number, location, capacity) VALUES
('Main Operation Theatre 1', 'OT-01', 'Ground Floor, Block A', 12),
('Main Operation Theatre 2', 'OT-02', 'Ground Floor, Block A', 10),
('Emergency Operation Theatre', 'OT-03', 'First Floor, Block B', 8);

INSERT INTO surgery_types (surgery_name, estimated_duration_minutes, category, complexity_level) VALUES
('Appendectomy', 60, 'General Surgery', 'Low'),
('Coronary Bypass', 240, 'Cardiac Surgery', 'High'),
('Knee Replacement', 120, 'Orthopedic Surgery', 'Medium'),
('Brain Tumor Removal', 360, 'Neurosurgery', 'Critical');
