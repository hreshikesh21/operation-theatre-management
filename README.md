# Operation Theatre Management System

A simple web-based Operation Theatre Management System built with Flask (Python) backend and HTML/CSS/JavaScript frontend. This system provides basic functionality for managing patients, operation theatres, staff, and surgery schedules.

## Features

- **User Authentication**: Simple login system with different user roles (admin, doctor, nurse, staff)
- **Patient Management**: Add and view patient records with medical history
- **Theatre Management**: View operation theatre status and availability
- **Staff Management**: View staff information and availability
- **Surgery Scheduling**: Schedule surgeries with automatic time calculations
- **Dashboard**: Overview of system statistics and today's schedules
- **Responsive Design**: Mobile-friendly interface

## System Requirements

- Python 3.7 or higher
- Web browser (Chrome, Firefox, Safari, Edge)
- No database server required (uses SQLite)

## Installation & Setup

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

The server will start on `http://localhost:5000`

### 3. Access the System

Open your web browser and navigate to:
```
http://localhost:5000
```

Or open the `index.html` file directly in your browser, but make sure the Flask server is running first.

## Default Login Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Doctor | dr.smith | dr.smith123 |
| Nurse | nurse.jane | nurse.jane123 |

## Database Schema

The system uses SQLite database with the following main tables:

- **users**: System users with authentication
- **patients**: Patient information and medical records
- **operation_theatres**: Theatre details and availability
- **staff**: Staff information and specializations
- **surgery_types**: Available surgery types and durations
- **surgery_schedules**: Surgery scheduling and tracking
- **surgery_team**: Team assignments for surgeries
- **equipment**: Theatre equipment management
- **audit_log**: System activity tracking

## API Endpoints

### Authentication
- `POST /api/login` - User login
- `POST /api/logout` - User logout

### Patients
- `GET /api/patients` - Get all patients
- `POST /api/patients` - Create new patient

### Theatres
- `GET /api/theatres` - Get all operation theatres
- `POST /api/theatres` - Create new theatre

### Schedules
- `GET /api/schedules` - Get all surgery schedules
- `POST /api/schedules` - Create new surgery schedule

### Staff
- `GET /api/staff` - Get all staff members

### Surgery Types
- `GET /api/surgery-types` - Get all surgery types

### Dashboard
- `GET /api/dashboard` - Get dashboard statistics

## File Structure

```
operation-theatre-system/
├── app.py                 # Flask backend application
├── index.html             # Main frontend interface
├── script.js              # Frontend JavaScript functionality
├── database_schema.sql    # SQL Server database schema
├── requirements.txt       # Python dependencies
├── README.md             # This documentation
└── ot_management.db      # SQLite database (created automatically)
```

## Usage Guide

### Adding a Patient
1. Login to the system
2. Go to "Patients" tab
3. Click "Add New Patient"
4. Fill in patient details
5. Submit the form

### Scheduling a Surgery
1. Go to "Schedules" tab
2. Click "Schedule New Surgery"
3. Select patient, theatre, surgery type, and surgeon
4. Choose date and time
5. Set priority level and add notes
6. Submit to schedule

### Viewing Dashboard
The dashboard shows:
- Total patients in the system
- Total and available operation theatres
- Today's scheduled surgeries
- Quick overview of system status

## Configuration

### Database
- The system uses SQLite by default for simplicity
- Database file: `ot_management.db` (created automatically)
- For production, consider migrating to PostgreSQL or SQL Server

### Security
- Change default passwords in production
- Update the Flask secret key in `app.py`
- Consider implementing HTTPS for production deployment

### Customization
- Modify CSS in `index.html` for styling changes
- Add new API endpoints in `app.py`
- Extend frontend functionality in `script.js`

## Development Notes

### Adding New Features
1. **Backend**: Add new routes in `app.py`
2. **Database**: Update schema if needed
3. **Frontend**: Add UI components in `index.html`
4. **JavaScript**: Add API calls and handlers in `script.js`

### Database Migration
To use SQL Server instead of SQLite:
1. Install `pyodbc` or `sqlalchemy`
2. Update connection string in `app.py`
3. Run `database_schema.sql` on your SQL Server

## Troubleshooting

### Common Issues

**1. "Module not found" error**
```bash
pip install flask flask-cors
```

**2. "Database locked" error**
- Close any database browsers
- Restart the Flask application

**3. "CORS error" in browser**
- Make sure Flask-CORS is installed
- Check that the Flask server is running

**4. Login not working**
- Clear browser cookies/session
- Check console for JavaScript errors
- Verify Flask server is running

### Development Tips

1. **Enable Debug Mode**: Set `debug=True` in `app.run()` for development
2. **Database Browser**: Use DB Browser for SQLite to view/edit database
3. **API Testing**: Use Postman or curl to test API endpoints
4. **Browser DevTools**: Use F12 to debug frontend issues

## Future Enhancements

- **Reporting**: Add surgery reports and analytics
- **Equipment Tracking**: Real-time equipment status
- **Mobile App**: Native mobile application
- **Email Notifications**: Surgery reminders and alerts
- **Advanced Scheduling**: Conflict detection and optimization
- **File Upload**: Patient documents and medical images
- **Backup/Restore**: Automated database backups

## Support

For issues or questions:
1. Check this README for common solutions
2. Review the code comments in `app.py` and `script.js`
3. Check browser console for JavaScript errors
4. Verify all dependencies are installed correctly

## License

This project is provided as-is for educational and demonstration purposes.

---

**Note**: This is a simplified system for demonstration purposes. For production use, additional security measures, error handling, and scalability considerations should be implemented.
