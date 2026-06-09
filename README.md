# EduSync

EduSync is an AI-powered learning platform built with Flask, HTML/CSS/JavaScript, and MySQL.

## Features
- Role-based login for Teacher, Student, and Parent
- MySQL-backed account storage
- Dashboard greeting using the logged-in name
- AI tutor, quizzes, flashcards, streak tracking, and progress pages
- Nepali paper-inspired UI theme with motion and depth

## Setup
1. Start MySQL in XAMPP.
2. Import `database/edusync.sql` into MySQL.
3. Create a `.env` file with:

```env
OPENAI_API_KEY=your_key_here
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DATABASE=edusync
```

4. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

5. Run the app:

```powershell
python app.py
```

## Notes
- The dashboard greeting uses the login name field and role.
- If you change MySQL credentials, update `.env`.
