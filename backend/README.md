# Backend - Task Management API

A Flask-based REST API for task management with user authentication.

## Setup

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

2. **Activate virtual environment:**
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python run.py
   ```

The API will be available at `http://localhost:5000`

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
- `GET /api/tasks/` - Get user's tasks
- `GET /api/tasks/<id>` - Get task by ID
- `POST /api/tasks/` - Create new task
- `PUT /api/tasks/<id>` - Update task
- `DELETE /api/tasks/<id>` - Delete task

## Environment Variables

Create a `.env` file with:
```
FLASK_ENV=development
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///app.db
```

## Testing

Run tests with:
```bash
pytest
```

## Project Structure

```
backend/
├── app/
│   ├── models/          # Database models
│   ├── routes/          # API endpoints
│   ├── schemas/         # Request/response schemas
│   ├── services/        # Business logic
│   ├── middleware/      # Custom middleware
│   └── __init__.py
├── tests/               # Test files
├── run.py              # Application entry point
├── requirements.txt    # Python dependencies
├── .env               # Environment variables
└── README.md          # This file
```
