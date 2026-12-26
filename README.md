# 🎓 Campus SkillTrack
### Centralised Skill Development Monitoring & Management System

**FACEPrep Campus | SDNB Vaishnav College for Women, Chennai**

Campus SkillTrack is a centralised skill development monitoring application designed to simplify academic skill tracking, student performance monitoring, mentor evaluation and departmental reporting.

It replaces multiple Excel-based trackers with a unified application, helping campus management monitor skill development activities across departments.

---

## 🎯 Project Objectives

- Centralise skill development tracking across all departments.
- Maintain department, batch, shift and student information.
- Record and monitor student assessment marks.
- Track skill completion and session progress.
- Monitor mentor activities and performance.
- Record classroom observations.
- Generate weekly reports and departmental summaries.
- Support Excel-based student and marks data imports.

## 🏫 Departments Covered

1. B.Sc Computer Science with AI
2. B.Sc Data Science and AI
3. B.Com Fintech and AI
4. BBA Digital Marketing and Business Analytics
5. BBA Fashion Management
6. BBA Airport and Airline Management
7. B.Sc Cloud Computing
8. B.Com Banking and Fintech

## ✨ Key Features

| Module | Functionality |
|---|---|
| Dashboard | Overall campus monitoring |
| Department Management | Add and manage departments |
| Student Management | Manual entry and Excel upload |
| Skills Management | Create and monitor skills |
| Marks Entry | Enter marks manually or through Excel |
| Mentor Tracking | Monitor mentor activities |
| Classroom Observation | Record classroom observations |
| Weekly Reports | Generate weekly progress reports |
| Excel Import | Import and validate spreadsheet data |

## 🛠️ Technology Stack

- **Frontend:** Streamlit
- **Programming Language:** Python
- **Database:** SQLite (current local implementation)
- **Data Processing:** Pandas
- **Excel Processing:** OpenPyXL
- **Visualisation:** Plotly
- **Version Control:** Git and GitHub

## 📁 Project Structure

```text
SDNB_Campus_Tracker/
│
├── app.py
├── database.py
├── requirements.txt
├── README.md
│
├── .streamlit/
│   └── config.toml
│
├── styles/
│   └── style.css
│
├── pages/
│   ├── dashboard.py
│   ├── department_management.py
│   ├── student_management.py
│   ├── skills.py
│   ├── marks_entry.py
│   ├── mentor_tracking.py
│   ├── classroom_observation.py
│   ├── weekly_reports.py
│   └── excel_import.py
│
└── data/
    └── campus_tracker.db
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/geethaGit27/SDNB_Campu_SkillTracker.git
```

### 2. Navigate to the project folder

```bash
cd SDNB_Campu_SkillTracker
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the application

```bash
python -m streamlit run app.py
```

### 5. Access the application

Open the local URL displayed in your terminal, usually:

```text
http://localhost:8501
```

## 📊 Expected Outcomes

- Reduced dependency on multiple Excel trackers.
- Centralised student skill development records.
- Improved visibility into departmental performance.
- Easier monitoring of mentor contributions.
- Faster identification of pending assessments.
- Better coordination between academic teams and campus management.

## 🚀 Future Enhancements

- Role-based authentication for Admin, Management and Mentors.
- Cloud database integration using Supabase.
- Advanced placement readiness dashboard.
- Automated alerts for pending activities.
- Student performance analytics.
- PDF and Excel report generation.
- Deployment through Streamlit Community Cloud.

## 👩‍💻 Developed For

**FACEPrep Campus**  
SDNB Vaishnav College for Women  
Chromepet, Chennai, Tamil Nadu, India

---

*Campus SkillTrack – Bringing every department, student, mentor and skill development activity onto one platform.*
