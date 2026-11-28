# 🎓 Cloud-Based Student Result Management System

![Project Type](https://img.shields.io/badge/Project-Cloud%20Computing%20Mini%20Project-blue)
![Tech Stack](https://img.shields.io/badge/Stack-Flask%20%7C%20Firebase%20%7C%20HTML%2FCSS%2FJS-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📌 Introduction

**EduCloud** is a centralized, cloud-based web application designed to manage student academic records and examination results. Built as a Cloud Computing Mini Project, it demonstrates key cloud concepts: remote data storage, real-time retrieval, centralized management, and secure access control.

---

## ❗ Problem Statement

Traditional result management systems rely on manual spreadsheets and paper records, leading to:
- Data loss and duplication errors
- Students requiring physical visits to view results
- No centralized access for administrators
- Inability to scale across departments and semesters

---

## 🎯 Objectives

- Provide a centralized cloud-based platform for student result storage
- Enable administrators to manage records securely via authenticated login
- Allow students to retrieve results instantly using their USN (anywhere, any device)
- Automate grade and percentage calculations to eliminate errors
- Demonstrate cloud computing concepts: scalability, availability, remote access

---

## 🛠️ Technologies Used

| Technology       | Purpose                                |
|-----------------|----------------------------------------|
| Python Flask     | Backend web framework (REST API)       |
| Firebase Firestore | Cloud NoSQL database                 |
| Firebase Admin SDK | Server-side Firebase access          |
| HTML5 / CSS3     | Frontend structure and styling         |
| Vanilla JavaScript | Dynamic UI, API calls, live preview  |
| Google Fonts (Inter) | Professional typography            |
| Font Awesome 6   | Icons                                  |
| Gunicorn         | Production WSGI server                 |

---

## 🏗️ System Architecture

```
┌─────────────┐     HTTP      ┌─────────────────┐    Admin SDK   ┌──────────────────┐
│  Admin /    │ ───────────▶  │  Flask Backend  │ ─────────────▶ │ Firebase         │
│  Student    │               │  (Python)       │                │ Firestore        │
│  Browser    │ ◀───────────  │  REST API       │ ◀───────────── │ (Cloud Database) │
└─────────────┘   JSON/HTML   └─────────────────┘   Query Result └──────────────────┘
```

**Flow:**
1. Admin logs in → Flask validates credentials → Session created
2. Admin adds student/result → Flask stores in Firestore
3. Student enters USN on portal → Flask queries Firestore → Result displayed

---

## 📦 Modules & Features

### A. Admin Authentication
- Email/password login with Flask session management
- Protected routes using `@login_required` decorator
- Secure logout

### B. Admin Dashboard
- Live stats: Total Students, Total Results, Average Percentage, Students Passed
- Recent students and results tables
- Quick action buttons

### C. Student Management (Full CRUD)
- Add, view, edit, delete students
- Fields: USN, Name, Department, Semester, Academic Year, Email
- Live search/filter by USN or name

### D. Result Management (Full CRUD)
- Add results with dynamic subject rows
- **Live calculation preview** (Total, Percentage, Grade, Status updates as you type)
- Auto grade assignment: A+ / A / B+ / B / C / Fail
- FAIL if any subject < 40 marks
- Filter by semester

### E. Student Result Portal (Public)
- Students enter USN → see full result card
- Subject-wise marks table
- Print or Download as PDF

### F. About Page
- Project info, architecture diagram, tech stack, setup guide

---

## 🗄️ Firebase Firestore Collections

### `students` collection
```json
{
  "usn": "CS21001",
  "name": "Arjun Sharma",
  "department": "Computer Science",
  "semester": "5",
  "academic_year": "2023-24",
  "email": "arjun.sharma@example.com",
  "created_at": "2024-01-15T10:00:00"
}
```

### `results` collection
```json
{
  "result_id": "RES-CS21001-ABCD1234",
  "usn": "CS21001",
  "semester": "5",
  "subjects": [
    {"name": "Mathematics", "marks": 88},
    {"name": "Operating Systems", "marks": 76}
  ],
  "total_marks": 432,
  "maximum_marks": 500,
  "percentage": 86.4,
  "grade": "A",
  "status": "PASS",
  "created_at": "2024-02-01T10:00:00"
}
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or above
- pip (Python package manager)
- A web browser

### Step 1 — Clone / Download the Project
```bash
cd "d:\ML Project\student-result-system"
```

### Step 2 — Create a Virtual Environment (Recommended)
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 3 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Configure Environment Variables
```bash
copy .env.example .env
# Edit .env with your values (or leave defaults for local demo mode)
```

### Step 5 — Run the Application
```bash
python app.py
```

### Step 6 — Open in Browser
```
http://localhost:5000
```

---

## 🔥 Firebase Configuration (Optional)

The app works in **Local Demo Mode** without Firebase. To enable cloud storage:

### Step 1 — Create a Firebase Project
1. Go to [https://console.firebase.google.com](https://console.firebase.google.com)
2. Click **"Add project"** → Enter project name → Continue

### Step 2 — Enable Firestore
1. In Firebase Console → **Firestore Database** → **Create database**
2. Choose **Start in test mode** (for development)
3. Select a region → Done

### Step 3 — Get Service Account Key
1. Firebase Console → **Project Settings** (⚙️ icon)
2. **Service Accounts** tab → **Generate new private key**
3. Download the JSON file
4. Rename it to `serviceAccountKey.json`
5. Place it in the project root (`d:\ML Project\student-result-system\`)

### Step 4 — Restart the App
```bash
python app.py
```
You should see: `✓  Firebase Firestore connected.`

> ⚠️ **Never commit `serviceAccountKey.json` to Git!** It is already in `.gitignore`.

---

## 👤 Sample Credentials & Data

### Admin Login
| Field    | Value              |
|----------|--------------------|
| Email    | admin@school.edu   |
| Password | Admin@123          |

### Sample Students (pre-loaded in demo mode)
| USN      | Name         | Department           | Semester | Result  |
|----------|--------------|----------------------|----------|---------|
| CS21001  | Arjun Sharma | Computer Science     | 5        | PASS (A)   |
| CS21002  | Priya Patel  | Computer Science     | 5        | PASS (B+)  |
| EC21001  | Rahul Verma  | Electronics & Comm.  | 3        | PASS (B)   |
| ME21001  | Sneha Reddy  | Mechanical Engg.     | 4        | PASS (A)   |
| CS21003  | Amit Kumar   | Computer Science     | 5        | **FAIL** (Math < 40) |

---

## 📊 Grading System

| Percentage | Grade |
|------------|-------|
| 90–100%    | A+    |
| 80–89%     | A     |
| 70–79%     | B+    |
| 60–69%     | B     |
| 50–59%     | C     |
| Below 50%  | Fail  |

> Any subject with marks **below 40** results in overall **FAIL**, regardless of percentage.

---

## ☁️ Cloud Deployment

### Option 1 — Google Cloud Run (Recommended)
```bash
# Build and deploy
gcloud run deploy educloud --source . --region=asia-south1 --allow-unauthenticated
```

### Option 2 — Render.com (Free Tier)
1. Push code to GitHub
2. Connect repo on [render.com](https://render.com)
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Add environment variables from `.env`

### Option 3 — PythonAnywhere (Free Tier)
1. Upload project files
2. Create a new web app → Flask → Python 3.10
3. Set working directory and WSGI file path

---

## ✅ Advantages

- Accessible from anywhere with internet
- No manual calculation errors
- Scales to thousands of students
- Real-time data updates
- No heavy installation for end users
- Free-tier Firebase handles small to medium institutions

## ⚠️ Limitations

- Local demo mode data resets on server restart
- No email notifications (yet)
- Single admin account
- No bulk import feature

## 🔮 Future Enhancements

- 📧 Email notifications when results are published
- 📊 Department/batch analytics charts
- 📥 Bulk CSV/Excel import for students and results
- 🔑 OTP-based student login for personalized history
- 📱 Mobile app (Flutter/React Native)
- 🏫 Multi-college/institution support

---

## 📁 Project Structure

```
student-result-system/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── .gitignore
├── firestore.rules         # Firebase security rules
├── README.md
├── serviceAccountKey.json  # (NOT committed — add your own)
├── static/
│   ├── css/
│   │   └── style.css       # Main stylesheet
│   └── js/
│       └── main.js         # Main JavaScript
└── templates/
    ├── base.html           # Base layout (sidebar, top bar)
    ├── home.html           # Landing page
    ├── login.html          # Admin login
    ├── dashboard.html      # Admin dashboard
    ├── students.html       # Student management
    ├── results.html        # Result management
    ├── portal.html         # Public student result portal
    └── about.html          # About / project info
```

---

## 📄 License

MIT License — Free to use for academic and educational purposes.

---

*Cloud Computing Mini Project | Built with ❤️ using Python Flask & Firebase*
