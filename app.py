from flask import Flask, request, jsonify, session
from flask_cors import CORS
import sqlite3
import hashlib
import datetime
import json
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'
CORS(app, supports_credentials=True)

# Database initialization
def init_db():
    conn = sqlite3.connect('ot_management.db')
    cursor = conn.cursor()
    
    # Create tables (SQLite version of the schema)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('admin', 'doctor', 'nurse', 'staff')),
            full_name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_number TEXT UNIQUE NOT NULL,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            date_of_birth DATE NOT NULL,
            gender TEXT NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
            phone TEXT,
            emergency_contact TEXT,
            address TEXT,
            medical_history TEXT,
            allergies TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operation_theatres (
            theatre_id INTEGER PRIMARY KEY AUTOINCREMENT,
            theatre_name TEXT NOT NULL,
            theatre_number TEXT UNIQUE NOT NULL,
            location TEXT,
            capacity INTEGER DEFAULT 10,
            equipment_list TEXT,
            is_available INTEGER DEFAULT 1,
            maintenance_status TEXT DEFAULT 'operational' CHECK (maintenance_status IN ('operational', 'maintenance', 'cleaning')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS staff (
            staff_id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_number TEXT UNIQUE NOT NULL,
            user_id INTEGER,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            specialization TEXT,
            department TEXT,
            qualification TEXT,
            experience_years INTEGER DEFAULT 0,
            is_available INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS surgery_types (
            surgery_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
            surgery_name TEXT NOT NULL,
            estimated_duration_minutes INTEGER NOT NULL,
            required_equipment TEXT,
            category TEXT,
            complexity_level TEXT CHECK (complexity_level IN ('Low', 'Medium', 'High', 'Critical')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS surgery_schedules (
            schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            theatre_id INTEGER NOT NULL,
            surgery_type_id INTEGER NOT NULL,
            primary_surgeon_id INTEGER NOT NULL,
            scheduled_date DATE NOT NULL,
            scheduled_start_time TIME NOT NULL,
            estimated_end_time TIME NOT NULL,
            actual_start_time TIME,
            actual_end_time TIME,
            status TEXT DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'in_progress', 'completed', 'cancelled', 'postponed')),
            pre_op_notes TEXT,
            post_op_notes TEXT,
            complications TEXT,
            priority_level TEXT DEFAULT 'normal' CHECK (priority_level IN ('low', 'normal', 'high', 'emergency')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients (patient_id),
            FOREIGN KEY (theatre_id) REFERENCES operation_theatres (theatre_id),
            FOREIGN KEY (surgery_type_id) REFERENCES surgery_types (surgery_type_id),
            FOREIGN KEY (primary_surgeon_id) REFERENCES staff (staff_id)
        )
    ''')
    
    # Insert sample data
    cursor.execute('''
        INSERT OR IGNORE INTO users (username, password_hash, role, full_name, email, phone) VALUES
        ('admin', ?, 'admin', 'System Administrator', 'admin@hospital.com', '1234567890'),
        ('dr.smith', ?, 'doctor', 'Dr. John Smith', 'j.smith@hospital.com', '1234567891'),
        ('nurse.jane', ?, 'nurse', 'Jane Doe', 'j.doe@hospital.com', '1234567892')
    ''', (hashlib.sha256('admin123'.encode()).hexdigest(),
          hashlib.sha256('dr.smith123'.encode()).hexdigest(),
          hashlib.sha256('nurse.jane123'.encode()).hexdigest()))
    
    cursor.execute('''
        INSERT OR IGNORE INTO operation_theatres (theatre_name, theatre_number, location, capacity) VALUES
        ('Main Operation Theatre 1', 'OT-01', 'Ground Floor, Block A', 12),
        ('Main Operation Theatre 2', 'OT-02', 'Ground Floor, Block A', 10),
        ('Emergency Operation Theatre', 'OT-03', 'First Floor, Block B', 8)
    ''')
    
    cursor.execute('''
        INSERT OR IGNORE INTO surgery_types (surgery_name, estimated_duration_minutes, category, complexity_level) VALUES
        ('Appendectomy', 60, 'General Surgery', 'Low'),
        ('Coronary Bypass', 240, 'Cardiac Surgery', 'High'),
        ('Knee Replacement', 120, 'Orthopedic Surgery', 'Medium'),
        ('Brain Tumor Removal', 360, 'Neurosurgery', 'Critical')
    ''')
    
    # Add sample staff
    cursor.execute('''
        INSERT OR IGNORE INTO staff (staff_number, user_id, first_name, last_name, specialization, department) VALUES
        ('STF-001', 2, 'John', 'Smith', 'Cardiac Surgery', 'Surgery'),
        ('STF-002', 3, 'Jane', 'Doe', 'General Nursing', 'Nursing')
    ''')
    
    conn.commit()
    conn.close()

# Authentication decorator
def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

# Database helper function
def get_db_connection():
    conn = sqlite3.connect('ot_management.db')
    conn.row_factory = sqlite3.Row
    return conn

# Authentication endpoints
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ? AND password_hash = ?', 
                       (username, password_hash)).fetchone()
    conn.close()
    
    if user:
        session['user_id'] = user['user_id']
        session['username'] = user['username']
        session['role'] = user['role']
        return jsonify({
            'message': 'Login successful',
            'user': {
                'user_id': user['user_id'],
                'username': user['username'],
                'role': user['role'],
                'full_name': user['full_name']
            }
        })
    else:
        return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out successfully'})

# Patients CRUD
@app.route('/api/patients', methods=['GET'])
@require_auth
def get_patients():
    conn = get_db_connection()
    patients = conn.execute('SELECT * FROM patients ORDER BY created_at DESC').fetchall()
    conn.close()
    return jsonify([dict(patient) for patient in patients])

@app.route('/api/patients', methods=['POST'])
@require_auth
def create_patient():
    data = request.json
    required_fields = ['patient_number', 'first_name', 'last_name', 'date_of_birth', 'gender']
    
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400
    
    conn = get_db_connection()
    try:
        conn.execute('''
            INSERT INTO patients (patient_number, first_name, last_name, date_of_birth, gender, phone, emergency_contact, address, medical_history, allergies)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (data['patient_number'], data['first_name'], data['last_name'], data['date_of_birth'], data['gender'],
              data.get('phone'), data.get('emergency_contact'), data.get('address'), data.get('medical_history'), data.get('allergies')))
        conn.commit()
        patient_id = conn.lastrowid
        conn.close()
        return jsonify({'message': 'Patient created successfully', 'patient_id': patient_id}), 201
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'error': 'Patient number already exists'}), 400

# Operation Theatres CRUD
@app.route('/api/theatres', methods=['GET'])
@require_auth
def get_theatres():
    conn = get_db_connection()
    theatres = conn.execute('SELECT * FROM operation_theatres ORDER BY theatre_number').fetchall()
    conn.close()
    return jsonify([dict(theatre) for theatre in theatres])

@app.route('/api/theatres', methods=['POST'])
@require_auth
def create_theatre():
    data = request.json
    required_fields = ['theatre_name', 'theatre_number']
    
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400
    
    conn = get_db_connection()
    try:
        conn.execute('''
            INSERT INTO operation_theatres (theatre_name, theatre_number, location, capacity, equipment_list, maintenance_status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (data['theatre_name'], data['theatre_number'], data.get('location'), data.get('capacity', 10),
              data.get('equipment_list'), data.get('maintenance_status', 'operational')))
        conn.commit()
        theatre_id = conn.lastrowid
        conn.close()
        return jsonify({'message': 'Theatre created successfully', 'theatre_id': theatre_id}), 201
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'error': 'Theatre number already exists'}), 400

# Surgery Schedules CRUD
@app.route('/api/schedules', methods=['GET'])
@require_auth
def get_schedules():
    conn = get_db_connection()
    schedules = conn.execute('''
        SELECT s.*, p.first_name || ' ' || p.last_name as patient_name, 
               ot.theatre_name, st.surgery_name, staff.first_name || ' ' || staff.last_name as surgeon_name
        FROM surgery_schedules s
        JOIN patients p ON s.patient_id = p.patient_id
        JOIN operation_theatres ot ON s.theatre_id = ot.theatre_id
        JOIN surgery_types st ON s.surgery_type_id = st.surgery_type_id
        JOIN staff ON s.primary_surgeon_id = staff.staff_id
        ORDER BY s.scheduled_date DESC, s.scheduled_start_time
    ''').fetchall()
    conn.close()
    return jsonify([dict(schedule) for schedule in schedules])

@app.route('/api/schedules', methods=['POST'])
@require_auth
def create_schedule():
    data = request.json
    required_fields = ['patient_id', 'theatre_id', 'surgery_type_id', 'primary_surgeon_id', 'scheduled_date', 'scheduled_start_time']
    
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400
    
    # Calculate estimated end time based on surgery type
    conn = get_db_connection()
    surgery_type = conn.execute('SELECT * FROM surgery_types WHERE surgery_type_id = ?', (data['surgery_type_id'],)).fetchone()
    
    if not surgery_type:
        conn.close()
        return jsonify({'error': 'Invalid surgery type'}), 400
    
    # Simple time calculation (you might want to use proper datetime handling)
    start_time = datetime.datetime.strptime(data['scheduled_start_time'], '%H:%M')
    end_time = start_time + datetime.timedelta(minutes=surgery_type['estimated_duration_minutes'])
    estimated_end_time = end_time.strftime('%H:%M')
    
    try:
        conn.execute('''
            INSERT INTO surgery_schedules (patient_id, theatre_id, surgery_type_id, primary_surgeon_id, scheduled_date, scheduled_start_time, estimated_end_time, priority_level, pre_op_notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (data['patient_id'], data['theatre_id'], data['surgery_type_id'], data['primary_surgeon_id'],
              data['scheduled_date'], data['scheduled_start_time'], estimated_end_time, 
              data.get('priority_level', 'normal'), data.get('pre_op_notes')))
        conn.commit()
        schedule_id = conn.lastrowid
        conn.close()
        return jsonify({'message': 'Surgery scheduled successfully', 'schedule_id': schedule_id}), 201
    except sqlite3.IntegrityError as e:
        conn.close()
        return jsonify({'error': 'Error creating schedule: ' + str(e)}), 400

# Staff CRUD
@app.route('/api/staff', methods=['GET'])
@require_auth
def get_staff():
    conn = get_db_connection()
    staff = conn.execute('SELECT * FROM staff ORDER BY first_name, last_name').fetchall()
    conn.close()
    return jsonify([dict(s) for s in staff])

# Surgery Types
@app.route('/api/surgery-types', methods=['GET'])
@require_auth
def get_surgery_types():
    conn = get_db_connection()
    surgery_types = conn.execute('SELECT * FROM surgery_types ORDER BY surgery_name').fetchall()
    conn.close()
    return jsonify([dict(st) for st in surgery_types])

# Dashboard data
@app.route('/api/dashboard', methods=['GET'])
@require_auth
def get_dashboard():
    conn = get_db_connection()
    
    # Get counts
    total_patients = conn.execute('SELECT COUNT(*) as count FROM patients').fetchone()['count']
    total_theatres = conn.execute('SELECT COUNT(*) as count FROM operation_theatres').fetchone()['count']
    available_theatres = conn.execute('SELECT COUNT(*) as count FROM operation_theatres WHERE is_available = 1').fetchone()['count']
    
    # Get today's schedules
    today = datetime.date.today().isoformat()
    today_schedules = conn.execute('''
        SELECT s.*, p.first_name || ' ' || p.last_name as patient_name, 
               ot.theatre_name, st.surgery_name
        FROM surgery_schedules s
        JOIN patients p ON s.patient_id = p.patient_id
        JOIN operation_theatres ot ON s.theatre_id = ot.theatre_id
        JOIN surgery_types st ON s.surgery_type_id = st.surgery_type_id
        WHERE s.scheduled_date = ?
        ORDER BY s.scheduled_start_time
    ''', (today,)).fetchall()
    
    conn.close()
    
    return jsonify({
        'total_patients': total_patients,
        'total_theatres': total_theatres,
        'available_theatres': available_theatres,
        'today_schedules': [dict(schedule) for schedule in today_schedules]
    })

# Serve the main HTML page
@app.route('/')
def index():
    return app.send_static_file('index.html')

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
