# HostelCare – Hostel Management System

HostelCare is a web-based Hostel Management and Complaint Management System developed using Python Flask and MySQL. It helps students submit hostel-related complaints and allows administrators and staff members to manage and resolve them efficiently.

## Features

### Student Module
- Student Registration and Login
- Submit Hostel Complaints
- View My Complaints
- Track Complaint Status
- View Complaint History
- Submit Feedback and Ratings

### Admin Module
- Admin Login
- Admin Dashboard
- Manage Student Complaints
- Assign Complaints to Staff
- Create Staff Accounts
- Manage and View Feedback

### Staff Module
- Staff Login
- Staff Dashboard
- View Assigned Complaints
- Update Complaint Status

## Technologies Used

- **Frontend:** HTML, CSS
- **Backend:** Python, Flask
- **Database:** MySQL
- **Authentication:** Flask-Bcrypt
- **Environment Management:** Python-dotenv
- **Version Control:** Git and GitHub

## Database Structure

The project uses MySQL with the following tables:

1. admins
2. hostels
3. buildings
4. rooms
5. students
6. staff
7. complaint_categories
8. complaints
9. complaint_updates
10. feedback

## Project Setup

### 1. Clone the Repository

```bash
git clone https://github.com/HarshSaini1335/HostelCare.git
```

### 2. Open Project Folder

```bash
cd HostelCare
```

### 3. Create Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

For Windows:

```powershell
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the main project folder.

Add your own configuration:

```env
SECRET_KEY=your_secret_key
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=hostelcare
```

**Note:** Never upload your `.env` file or database credentials to GitHub.

### 7. Database Setup

- Make sure MySQL Server is running.
- Create a database named `hostelcare`.
- Initialize all required tables using the project's database setup.

### 8. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Project Repository

GitHub: https://github.com/HarshSaini1335/HostelCare

## Author

**Harsh Saini**

B.Tech Computer Science and Engineering Student

