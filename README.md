# ERUDPEAK

**A Smarter Way to Prepare for Examinations.**

ERUDPEAK is a Nigerian educational technology platform being developed to help students prepare for major examinations through structured learning, syllabus-based practice, mock examinations and computer-based testing (CBT).

Our goal is to provide students with a reliable and accessible digital learning environment that supports effective examination preparation.

## 🎯 Supported Examinations

ERUDPEAK is being developed to support:

- Joint Admissions and Matriculation Board (JAMB)
- West African Examinations Council (WAEC)
- National Examinations Council (NECO)
- National Business and Technical Examinations Board (NABTEB)

JAMB is the first examination system under development.

## 🚀 Planned Features

- Student registration and authentication
- Personalised student dashboard
- Examination selection
- Subject, topic and subtopic organisation
- Syllabus-based learning
- Past-question practice
- Model-question practice
- Normal examination mode
- Full CBT examination mode
- Mock examinations
- Automatic examination scoring
- Performance tracking and analytics
- Weak-topic identification
- Bookmarked questions
- ERUDPEAK AI learning assistant

## 🛠️ Technology Stack

The platform is currently being developed with:

- **Python** – Backend programming language
- **Django** – Web application framework
- **SQLite** – Development database
- **HTML5** – Web structure
- **CSS3** – Interface styling
- **JavaScript** – Interactive functionality

## 📂 Project Structure

```text
recursiveplanning/
│
├── core/
│   ├── migrations/
│   ├── templates/
│   ├── services/
│   ├── forms.py
│   ├── models.py
│   ├── views.py
│   └── urls.py
│
├── recursiveplanning/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Local Development Setup

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd recursiveplanning
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

### 3. Activate the virtual environment

Linux:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open your browser and visit:

```text
http://127.0.0.1:8000/
``` 

## 📈 Development Status

**Status: Active Development**

ERUDPEAK is currently in its foundational development stage.

The initial focus is building a reliable JAMB preparation system, including student authentication, examination management, question delivery, practice sessions and performance tracking.

Additional examination systems and advanced learning features will be introduced progressively.

## 🔮 Future Direction

ERUDPEAK aims to grow into a comprehensive digital examination-preparation ecosystem, combining structured learning, intelligent performance analysis and accessible computer-based examinations.

## 📄 License

Copyright © 2026 ERUDPEAK.

All rights reserved. This project is currently proprietary. No permission is granted to redistribute or commercially use this software without authorisation.
