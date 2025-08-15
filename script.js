// Global variables
let currentUser = null;
let currentTab = 'dashboard';

// API base URL
const API_BASE = 'http://localhost:5000/api';

// Utility function to make API calls
async function apiCall(endpoint, method = 'GET', data = null) {
    const options = {
        method: method,
        credentials: 'include',
        headers: {
            'Content-Type': 'application/json',
        }
    };

    if (data) {
        options.body = JSON.stringify(data);
    }

    try {
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        const result = await response.json();
        
        if (!response.ok) {
            throw new Error(result.error || 'API call failed');
        }
        
        return result;
    } catch (error) {
        console.error('API call error:', error);
        throw error;
    }
}

// Login function
async function login(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    try {
        const result = await apiCall('/login', 'POST', { username, password });
        
        currentUser = result.user;
        showApp();
        showAlert('login-alert', 'Login successful!', 'success');
        
        // Load dashboard data
        loadDashboard();
        
    } catch (error) {
        showAlert('login-alert', error.message, 'error');
    }
}

// Logout function
async function logout() {
    try {
        await apiCall('/logout', 'POST');
        currentUser = null;
        hideApp();
    } catch (error) {
        console.error('Logout error:', error);
        // Force logout anyway
        currentUser = null;
        hideApp();
    }
}

// Show/hide app
function showApp() {
    document.getElementById('login-form').classList.add('hidden');
    document.getElementById('main-app').classList.remove('hidden');
    document.getElementById('user-info').classList.remove('hidden');
    document.getElementById('user-name').textContent = `Welcome, ${currentUser.full_name}`;
}

function hideApp() {
    document.getElementById('login-form').classList.remove('hidden');
    document.getElementById('main-app').classList.add('hidden');
    document.getElementById('user-info').classList.add('hidden');
    
    // Reset form
    document.getElementById('username').value = '';
    document.getElementById('password').value = '';
}

// Tab management
function showTab(tabName) {
    // Update tab buttons
    document.querySelectorAll('.nav-tab').forEach(tab => {
        tab.classList.remove('active');
    });
    event.target.classList.add('active');
    
    // Update tab content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(tabName + '-tab').classList.add('active');
    
    currentTab = tabName;
    
    // Load data for the tab
    switch(tabName) {
        case 'dashboard':
            loadDashboard();
            break;
        case 'patients':
            loadPatients();
            break;
        case 'theatres':
            loadTheatres();
            break;
        case 'schedules':
            loadSchedules();
            break;
        case 'staff':
            loadStaff();
            break;
    }
}

// Alert function
function showAlert(elementId, message, type) {
    const alertElement = document.getElementById(elementId);
    alertElement.innerHTML = `<div class="alert alert-${type}">${message}</div>`;
    
    // Clear alert after 5 seconds
    setTimeout(() => {
        alertElement.innerHTML = '';
    }, 5000);
}

// Dashboard functions
async function loadDashboard() {
    try {
        const dashboard = await apiCall('/dashboard');
        
        // Update stats
        const statsHtml = `
            <div class="stat-card">
                <div class="stat-number">${dashboard.total_patients}</div>
                <div class="stat-label">Total Patients</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">${dashboard.total_theatres}</div>
                <div class="stat-label">Total Theatres</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">${dashboard.available_theatres}</div>
                <div class="stat-label">Available Theatres</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">${dashboard.today_schedules.length}</div>
                <div class="stat-label">Today's Surgeries</div>
            </div>
        `;
        document.getElementById('dashboard-stats').innerHTML = statsHtml;
        
        // Update today's schedules
        if (dashboard.today_schedules.length > 0) {
            const schedulesHtml = `
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Time</th>
                            <th>Patient</th>
                            <th>Surgery</th>
                            <th>Theatre</th>
                            <th>Status</th>
                            <th>Priority</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${dashboard.today_schedules.map(schedule => `
                            <tr>
                                <td>${schedule.scheduled_start_time}</td>
                                <td>${schedule.patient_name}</td>
                                <td>${schedule.surgery_name}</td>
                                <td>${schedule.theatre_name}</td>
                                <td><span class="status-badge status-${schedule.status}">${schedule.status}</span></td>
                                <td><span class="${schedule.priority_level === 'emergency' ? 'priority-emergency' : schedule.priority_level === 'high' ? 'priority-high' : ''}">${schedule.priority_level}</span></td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            `;
            document.getElementById('today-schedules-table').innerHTML = schedulesHtml;
        } else {
            document.getElementById('today-schedules-table').innerHTML = '<p>No surgeries scheduled for today.</p>';
        }
        
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// Patient management functions
async function loadPatients() {
    try {
        const patients = await apiCall('/patients');
        
        if (patients.length > 0) {
            const patientsHtml = `
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Patient Number</th>
                            <th>Name</th>
                            <th>DOB</th>
                            <th>Gender</th>
                            <th>Phone</th>
                            <th>Emergency Contact</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${patients.map(patient => `
                            <tr>
                                <td>${patient.patient_number}</td>
                                <td>${patient.first_name} ${patient.last_name}</td>
                                <td>${patient.date_of_birth}</td>
                                <td>${patient.gender}</td>
                                <td>${patient.phone || '-'}</td>
                                <td>${patient.emergency_contact || '-'}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            `;
            document.getElementById('patients-list').innerHTML = patientsHtml;
        } else {
            document.getElementById('patients-list').innerHTML = '<p>No patients found.</p>';
        }
        
    } catch (error) {
        console.error('Error loading patients:', error);
    }
}

function showAddPatientForm() {
    document.getElementById('add-patient-form').classList.remove('hidden');
}

function hideAddPatientForm() {
    document.getElementById('add-patient-form').classList.add('hidden');
    document.querySelector('#add-patient-form form').reset();
    document.getElementById('patient-alert').innerHTML = '';
}

async function addPatient(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const patientData = Object.fromEntries(formData.entries());
    
    try {
        await apiCall('/patients', 'POST', patientData);
        showAlert('patient-alert', 'Patient added successfully!', 'success');
        hideAddPatientForm();
        loadPatients();
    } catch (error) {
        showAlert('patient-alert', error.message, 'error');
    }
}

// Theatre management functions
async function loadTheatres() {
    try {
        const theatres = await apiCall('/theatres');
        
        if (theatres.length > 0) {
            const theatresHtml = `
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Theatre Number</th>
                            <th>Theatre Name</th>
                            <th>Location</th>
                            <th>Capacity</th>
                            <th>Status</th>
                            <th>Maintenance Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${theatres.map(theatre => `
                            <tr>
                                <td>${theatre.theatre_number}</td>
                                <td>${theatre.theatre_name}</td>
                                <td>${theatre.location || '-'}</td>
                                <td>${theatre.capacity}</td>
                                <td><span class="status-badge ${theatre.is_available ? 'status-completed' : 'status-in-progress'}">${theatre.is_available ? 'Available' : 'Occupied'}</span></td>
                                <td><span class="status-badge status-${theatre.maintenance_status === 'operational' ? 'completed' : 'scheduled'}">${theatre.maintenance_status}</span></td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            `;
            document.getElementById('theatres-list').innerHTML = theatresHtml;
        } else {
            document.getElementById('theatres-list').innerHTML = '<p>No theatres found.</p>';
        }
        
    } catch (error) {
        console.error('Error loading theatres:', error);
    }
}

// Schedule management functions
async function loadSchedules() {
    try {
        const schedules = await apiCall('/schedules');
        
        if (schedules.length > 0) {
            const schedulesHtml = `
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Date</th>
                            <th>Time</th>
                            <th>Patient</th>
                            <th>Surgery</th>
                            <th>Surgeon</th>
                            <th>Theatre</th>
                            <th>Status</th>
                            <th>Priority</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${schedules.map(schedule => `
                            <tr>
                                <td>${schedule.scheduled_date}</td>
                                <td>${schedule.scheduled_start_time} - ${schedule.estimated_end_time}</td>
                                <td>${schedule.patient_name}</td>
                                <td>${schedule.surgery_name}</td>
                                <td>${schedule.surgeon_name}</td>
                                <td>${schedule.theatre_name}</td>
                                <td><span class="status-badge status-${schedule.status}">${schedule.status}</span></td>
                                <td><span class="${schedule.priority_level === 'emergency' ? 'priority-emergency' : schedule.priority_level === 'high' ? 'priority-high' : ''}">${schedule.priority_level}</span></td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            `;
            document.getElementById('schedules-list').innerHTML = schedulesHtml;
        } else {
            document.getElementById('schedules-list').innerHTML = '<p>No schedules found.</p>';
        }
        
    } catch (error) {
        console.error('Error loading schedules:', error);
    }
}

async function showAddScheduleForm() {
    document.getElementById('add-schedule-form').classList.remove('hidden');
    
    try {
        // Load dropdowns
        const [patients, theatres, surgeryTypes, staff] = await Promise.all([
            apiCall('/patients'),
            apiCall('/theatres'),
            apiCall('/surgery-types'),
            apiCall('/staff')
        ]);
        
        // Populate patients dropdown
        const patientSelect = document.getElementById('schedule_patient_id');
        patientSelect.innerHTML = '<option value="">Select Patient</option>' + 
            patients.map(patient => `<option value="${patient.patient_id}">${patient.first_name} ${patient.last_name} (${patient.patient_number})</option>`).join('');
        
        // Populate theatres dropdown
        const theatreSelect = document.getElementById('schedule_theatre_id');
        theatreSelect.innerHTML = '<option value="">Select Theatre</option>' + 
            theatres.filter(theatre => theatre.is_available).map(theatre => `<option value="${theatre.theatre_id}">${theatre.theatre_name} (${theatre.theatre_number})</option>`).join('');
        
        // Populate surgery types dropdown
        const surgerySelect = document.getElementById('schedule_surgery_type_id');
        surgerySelect.innerHTML = '<option value="">Select Surgery Type</option>' + 
            surgeryTypes.map(surgery => `<option value="${surgery.surgery_type_id}">${surgery.surgery_name} (${surgery.estimated_duration_minutes} min)</option>`).join('');
        
        // Populate surgeons dropdown (filter for doctors)
        const surgeonSelect = document.getElementById('schedule_surgeon_id');
        surgeonSelect.innerHTML = '<option value="">Select Surgeon</option>' + 
            staff.filter(s => s.is_available).map(surgeon => `<option value="${surgeon.staff_id}">${surgeon.first_name} ${surgeon.last_name} - ${surgeon.specialization || 'General'}</option>`).join('');
        
    } catch (error) {
        console.error('Error loading schedule form data:', error);
        showAlert('schedule-alert', 'Error loading form data: ' + error.message, 'error');
    }
}

function hideAddScheduleForm() {
    document.getElementById('add-schedule-form').classList.add('hidden');
    document.querySelector('#add-schedule-form form').reset();
    document.getElementById('schedule-alert').innerHTML = '';
}

async function addSchedule(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const scheduleData = Object.fromEntries(formData.entries());
    
    try {
        await apiCall('/schedules', 'POST', scheduleData);
        showAlert('schedule-alert', 'Surgery scheduled successfully!', 'success');
        hideAddScheduleForm();
        loadSchedules();
        // Refresh dashboard if it's the current tab
        if (currentTab === 'dashboard') {
            loadDashboard();
        }
    } catch (error) {
        showAlert('schedule-alert', error.message, 'error');
    }
}

// Staff management functions
async function loadStaff() {
    try {
        const staff = await apiCall('/staff');
        
        if (staff.length > 0) {
            const staffHtml = `
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Staff Number</th>
                            <th>Name</th>
                            <th>Specialization</th>
                            <th>Department</th>
                            <th>Experience</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${staff.map(s => `
                            <tr>
                                <td>${s.staff_number}</td>
                                <td>${s.first_name} ${s.last_name}</td>
                                <td>${s.specialization || '-'}</td>
                                <td>${s.department || '-'}</td>
                                <td>${s.experience_years} years</td>
                                <td><span class="status-badge ${s.is_available ? 'status-completed' : 'status-in-progress'}">${s.is_available ? 'Available' : 'Busy'}</span></td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            `;
            document.getElementById('staff-list').innerHTML = staffHtml;
        } else {
            document.getElementById('staff-list').innerHTML = '<p>No staff found.</p>';
        }
        
    } catch (error) {
        console.error('Error loading staff:', error);
    }
}

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    // Set today's date as default for date inputs
    const today = new Date().toISOString().split('T')[0];
    const dateInputs = document.querySelectorAll('input[type="date"]');
    dateInputs.forEach(input => {
        if (input.id === 'scheduled_date') {
            input.value = today;
        }
    });
    
    // Generate default patient number
    const patientNumberInput = document.getElementById('patient_number');
    if (patientNumberInput) {
        patientNumberInput.value = 'P' + Date.now().toString().slice(-6);
    }
});
