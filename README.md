# Student Management System

A simple Flask + MySQL + JavaScript student management application.

## Requirements

- Python 3.8+
- MySQL Server
- pip

## 1. Install Python dependencies

Open a terminal in the project folder and run:

```bash
pip install flask flask-cors mysql-connector-python
```

## 2. Install and start MySQL

If MySQL is not installed yet, install it first and start the MySQL service.

## 3. Create the MySQL database and table

Open MySQL Workbench or MySQL Command Line Client and run:

```sql
CREATE DATABASE student_management;

USE student_management;

CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(15) NOT NULL,
    course VARCHAR(50) NOT NULL,
    enrolled_on DATE NOT NULL DEFAULT (CURRENT_DATE)
);
```

## 4. Set environment variables

If you want to use custom database settings, set these before running the app:

### Windows PowerShell

```powershell
$env:DB_HOST="localhost"
$env:DB_USER="root"
$env:DB_PASSWORD="your_password"
$env:DB_NAME="student_management"
```

### Bash

```bash
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=your_password
export DB_NAME=student_management
```

If you do not set them, the app will use these defaults:

- DB_HOST = localhost
- DB_USER = root
- DB_PASSWORD = Vivek@12
- DB_NAME = student_management

## 5. Run the application

From the project folder, run:

```bash
python app.py
```

Then open:

```text
http://localhost:5000/
```

## 6. Notes

- Make sure MySQL is running before starting the app.
- If you get a connection error, check your MySQL username, password, and database name.
- The app uses Flask as the backend and JavaScript in the browser for the frontend.
