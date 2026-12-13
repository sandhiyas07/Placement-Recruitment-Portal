
# 🎓 Placement & Recruitment Management Portal

A web-based **Placement & Recruitment Management Portal** developed using HTML, CSS, JavaScript, Python, Flask, and SQLite. This application helps students find job opportunities, companies recruit candidates, and administrators manage placement activities through a single platform.

## 🚀 Features

### 👨‍🎓 Student Module
- Student Registration and Login
- Create and manage student profiles
- Search and view available job opportunities
- Apply for jobs
- Track application status
- View application history

### 🏢 Company Module
- Company Registration and Login
- Post new job opportunities
- View student applications
- Review applicant details
- Update application status
- Shortlist or reject candidates

### 🛠️ Admin Module
- Admin Login
- View dashboard statistics
- Monitor students and companies
- View all job applications
- Manage placement activities

## 💻 Technologies Used

| Technology | Purpose |
|---|---|
| HTML5 | Web page structure |
| CSS3 | Styling and responsive design |
| JavaScript | Frontend interactions |
| Python | Backend development |
| Flask | Web framework |
| SQLite | Database management |
| Werkzeug | Password hashing |

## 📂 Project Structure

```text
Placement-Recruitment-Portal/
│
├── app.py
├── requirements.txt
├── placement.db
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── jobs.html
│   ├── post_job.html
│   └── applications.html
│
└── static/
    ├── style.css
    └── script.js
```

<img width="1920" height="1080" alt="Screenshot (31)" src="https://github.com/user-attachments/assets/74833fa5-1b27-4d97-969a-43ee4d30ac0d" />


## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_LINK
```

### Step 2: Open the Project Folder

```bash
cd Placement-Recruitment-Portal
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Required Packages

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
python app.py
```

### Step 7: Open in Browser

```text
http://127.0.0.1:5000
```

The SQLite database will be created automatically when the application starts.

## 🔐 Default Admin Login

For the initial local demo:

- **Email:** `admin@portal.com`
- **Password:** `Admin@123`

Change the default credentials and secret key before deploying the application publicly.

## 📊 Application Status

Students can track their applications through these statuses:

- Applied
- Shortlisted
- Interview
- Selected
- Rejected

## 🎯 Project Objective

The main objective of this project is to simplify and digitize the college placement process by connecting students, recruiters, and administrators on one platform.

## 🔮 Future Enhancements

- Resume PDF Upload
- Email Notifications
- Advanced Job Search and Filters
- Interview Scheduling
- Student Performance Analytics
- Company Verification
- Online Placement Reports

## 👩‍💻 Author

*"sandhiya"*

## ⭐ Support

If you find this project useful, consider giving this repository a ⭐ on GitHub!

---

**Developed as a College Final Year Project.**

