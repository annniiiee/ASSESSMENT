# Task Management Application

A full-stack task management application with user authentication, task CRUD operations, and filtering.

## Project Overview

This project consists of:

- **Backend:** Flask REST API with SQLAlchemy ORM
- **Frontend:** React.js single-page application

## Directory Structure

```
ASSESSMENT/
├── backend/                 # Flask backend API
│   ├── app/
│   │   ├── models/         # Database models (User, Task)
│   │   ├── routes/         # API endpoints (auth, users, tasks)
│   │   ├── schemas/        # Request/response validation
│   │   ├── services/       # Business logic layer
│   │   ├── middleware/     # Custom middleware
│   │   └── __init__.py    # Flask app factory
│   ├── tests/              # Unit and integration tests
│   ├── run.py             # Application entry point
│   ├── requirements.txt    # Python dependencies
│   ├── .env              # Environment variables
│   └── README.md         # Backend documentation
│
├── frontend/               # React frontend
│   ├── public/            # Static files
│   ├── src/
│   │   ├── components/    # Reusable React components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API service layer
│   │   ├── styles/        # CSS stylesheets
│   │   ├── App.js        # Main app component
│   │   └── index.js      # React entry point
│   ├── package.json       # NPM dependencies
│   ├── .env              # Environment variables
│   └── README.md         # Frontend documentation
│
└── README.md             # This file
```

## Quick Start

### Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On Mac/Linux
pip install -r requirements.txt
python run.py
```

Backend will run on `http://localhost:5000`

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

Frontend will run on `http://localhost:3000`

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login user

### Users
- `GET /api/users/` - Get all users (paginated)
- `GET /api/users/<id>` - Get user by ID
- `PUT /api/users/<id>` - Update user
- `DELETE /api/users/<id>` - Delete user

### Tasks
- `GET /api/tasks/` - Get user's tasks with optional filters
- `GET /api/tasks/<id>` - Get task by ID
- `POST /api/tasks/` - Create new task
- `PUT /api/tasks/<id>` - Update task
- `DELETE /api/tasks/<id>` - Delete task

## Technologies Used

### Backend
- Flask - Python web framework
- SQLAlchemy - ORM
- JWT - Authentication
- SQLite/PostgreSQL - Database

### Frontend
- React 18 - UI library
- React Router - Client-side routing
- Axios - HTTP client
- CSS3 - Styling

## Features

- User Registration & Authentication with JWT
- Create, Read, Update, Delete (CRUD) Tasks
- Filter tasks by status and priority
- User profile management
- Responsive design
- Protected routes
- Pagination

## Environment Variables

### Backend (.env)
```
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-in-production
DATABASE_URL=sqlite:///app.db
```

### Frontend (.env)
```
REACT_APP_API_URL=http://localhost:5000/api
```

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Database Models

### User
- id (Integer, Primary Key)
- username (String, Unique)
- email (String, Unique)
- password_hash (String)
- full_name (String)
- is_active (Boolean)
- created_at (DateTime)
- updated_at (DateTime)

### Task
- id (Integer, Primary Key)
- title (String)
- description (Text)
- status (String) - pending, in_progress, completed
- priority (String) - low, medium, high
- due_date (DateTime)
- user_id (Foreign Key)
- created_at (DateTime)
- updated_at (DateTime)

## Running the Application

1. Start the backend server
2. Start the frontend development server
3. Open browser and navigate to `http://localhost:3000`
4. Register a new account or login
5. Start managing your tasks!

## Development Notes

- Backend uses Flask-CORS to allow requests from frontend
- Authentication uses JWT tokens stored in localStorage
- Tokens are sent in Authorization header with "Bearer" prefix
- All endpoints except /auth/* require valid JWT token
- Database changes are applied automatically on app startup

## Future Enhancements

- Add role-based access control (admin, user)
- Add task categories/projects
- Add task comments and collaboration
- Add email notifications
- Add calendar view for tasks
- Add export to CSV/PDF
- Add dark mode
- Add real-time updates with WebSocket
