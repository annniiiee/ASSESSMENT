# Complete Vercel Deployment Guide (Frontend + Serverless Backend)

## Overview
This guide covers deploying both your React frontend and Flask backend on Vercel using serverless functions.

**Pros:**
- Single platform (easier management)
- Same domain for frontend and backend
- Automatic HTTPS and CDN
- Built-in CI/CD

**Cons:**
- Cold starts on serverless (0.5-2 seconds)
- 10-second timeout per request (paid plan has 60 seconds)
- Stateless environment (file uploads require external storage)
- Limited to Vercel-supported databases

---

## Step 1: Restructure Backend for Vercel Serverless

### 1.1 Install Vercel Python Runtime

```bash
cd backend
pip install vercel python-dotenv
```

### 1.2 Create `vercel.json` Configuration

Create `/backend/vercel.json`:

```json
{
  "version": 2,
  "builds": [
    {
      "src": "api/index.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "api/index.py"
    }
  ],
  "env": {
    "FLASK_ENV": "production",
    "JWT_SECRET_KEY": "@JWT_SECRET_KEY",
    "SECRET_KEY": "@SECRET_KEY",
    "DATABASE_URL": "@DATABASE_URL"
  }
}
```

### 1.3 Reorganize Backend Structure

Move your Flask app to Vercel's required structure:

```
backend/
├── api/
│   ├── index.py           (NEW - Vercel entry point)
│   └── __init__.py
├── app/
│   ├── __init__.py        (existing)
│   ├── models/
│   ├── routes/
│   └── middleware/
├── tests/
├── requirements.txt
├── vercel.json
└── .env.production
```

### 1.4 Create `api/index.py` (Vercel Entry Point)

Create `/backend/api/index.py`:

```python
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import create_app
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create Flask app
app = create_app()

# Vercel expects the app to be exported as 'app'
# It will be called as: app(environ, start_response)
```

### 1.5 Update `app/__init__.py` for Production

Ensure your Flask factory supports Vercel:

```python
from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    
    # Database configuration
    database_url = os.getenv('DATABASE_URL', 'sqlite:///tasks.db')
    
    # Convert postgres:// to postgresql:// for newer psycopg2
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-in-production')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-key-change-in-production')
    
    # CORS configuration for production
    CORS(app, 
         resources={r"/api/*": {
             "origins": os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(','),
             "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
             "allow_headers": ["Content-Type", "Authorization"]
         }})
    
    # Initialize database
    db.init_app(app)
    
    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.tasks import tasks_bp
    from app.routes.users import users_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(users_bp)
    
    # Create tables
    with app.app_context():
        db.create_all()
    
    return app
```

### 1.6 Update `requirements.txt`

```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-CORS==4.0.0
PyJWT==2.8.1
python-dotenv==1.0.0
Werkzeug==3.0.1
psycopg2-binary==2.9.9
gunicorn==21.2.0
```

### 1.7 Create `.env.production` for Backend Secrets

Create `/backend/.env.production`:

```
FLASK_ENV=production
SECRET_KEY=your-super-secret-key-change-this
JWT_SECRET_KEY=your-jwt-secret-key-change-this
DATABASE_URL=postgresql://user:password@host:5432/taskdb
CORS_ORIGINS=https://yourfrontend.vercel.app
```

---

## Step 2: Configure Frontend for Vercel Backend

### 2.1 Update Frontend `.env.production`

Create `/frontend/.env.production`:

```
REACT_APP_API_URL=https://your-backend-domain.vercel.app
```

### 2.2 Update `src/services/api.js`

Ensure API base URL uses environment variable:

```javascript
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// JWT Interceptor
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Error Interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;
```

### 2.3 Create Frontend `vercel.json`

Create `/frontend/vercel.json`:

```json
{
  "version": 2,
  "buildCommand": "npm run build",
  "outputDirectory": "build",
  "env": {
    "REACT_APP_API_URL": "@REACT_APP_API_URL"
  }
}
```

---

## Step 3: Set Up PostgreSQL Database

### Option A: Vercel Postgres (Recommended)

1. **Enable in Vercel Dashboard:**
   - Go to Settings → Databases
   - Click "Create Database"
   - Choose "Postgres"
   - Follow setup wizard

2. **Get Connection String:**
   - Vercel will provide `DATABASE_URL`
   - Copy this value

### Option B: External PostgreSQL (Render, Railway, etc.)

1. Create PostgreSQL database on external service
2. Get connection string: `postgresql://user:password@host:5432/dbname`

---

## Step 4: Deploy to Vercel

### 4.1 Install Vercel CLI

```bash
npm install -g vercel
```

### 4.2 Deploy Backend First

```bash
cd backend
vercel --prod
```

Follow prompts:
- Link to existing project or create new
- Select root directory: `.`
- Build command: Leave blank (Vercel auto-detects Python)
- Output directory: Leave blank
- Add environment variables (when prompted):
  - `SECRET_KEY`: Your secret key
  - `JWT_SECRET_KEY`: Your JWT secret
  - `DATABASE_URL`: PostgreSQL connection string
  - `CORS_ORIGINS`: Frontend URL (add after frontend deployment)

**Get Backend URL:**
After deployment, Vercel shows: `https://your-project-name.vercel.app`
Save this URL.

### 4.3 Deploy Frontend

```bash
cd ../frontend
vercel --prod
```

Follow prompts:
- Create new project
- Select root directory: `.`
- Build command: `npm run build`
- Output directory: `build`
- Add environment variable:
  - `REACT_APP_API_URL`: Backend URL from Step 4.2

### 4.4 Update Backend CORS

Go back to **backend deployment**:
1. Go to Vercel Dashboard → Your Backend Project
2. Settings → Environment Variables
3. Add/Update `CORS_ORIGINS`:
   - Value: `https://your-frontend.vercel.app`
4. Redeploy: `vercel --prod` in backend directory

---

## Step 5: Database Initialization

### 5.1 Run Migrations on Production

Since Vercel serverless has no persistent filesystem, you need to:

1. **Create Database Tables Manually** (first time only):

Option A - Using Python Script Locally:

```python
import os
from backend.app import create_app, db

os.environ['DATABASE_URL'] = 'your-production-database-url'
app = create_app()

with app.app_context():
    db.create_all()
    print("Tables created successfully!")
```

Option B - Via Backend Endpoint:

Create a `POST /api/admin/init-db` endpoint (protected with admin token):

```python
@app.route('/api/admin/init-db', methods=['POST'])
def init_db():
    if request.headers.get('X-Admin-Token') != os.getenv('ADMIN_TOKEN'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    db.create_all()
    return jsonify({'message': 'Database initialized'})
```

Then call:
```bash
curl -X POST https://your-backend.vercel.app/api/admin/init-db \
  -H "X-Admin-Token: your-admin-token"
```

### 5.2 Add Test Users

After tables are created, add test users via login/register:

1. Visit frontend: `https://your-frontend.vercel.app`
2. Click "Register"
3. Create test accounts:
   - test@example.com / password
   - collab@example.com / password

---

## Step 6: Testing Production Deployment

### 6.1 Test Authentication Flow

```bash
# Login
curl -X POST https://your-backend.vercel.app/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password"}'

# You should get a JWT token
# Use it for subsequent requests:
# Authorization: Bearer <token>
```

### 6.2 Test Task Creation

```bash
curl -X POST https://your-backend.vercel.app/api/tasks \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Task","description":"From Vercel","priority":"high"}'
```

### 6.3 Test Frontend

Visit `https://your-frontend.vercel.app` and:
1. Register new account
2. Create a task
3. Add collaborator
4. Test role-based permissions

---

## Step 7: Production Considerations

### 7.1 Security Checklist

- [ ] Change default `SECRET_KEY` and `JWT_SECRET_KEY`
- [ ] Set `FLASK_ENV=production`
- [ ] Ensure `CORS_ORIGINS` is specific (not `*`)
- [ ] Enable rate limiting on API endpoints
- [ ] Set up HTTPS (automatic on Vercel)
- [ ] Enable logging for debugging

### 7.2 Performance Optimization

**Cold Start Issues:**
- First request may take 1-2 seconds (Vercel warm-up)
- Subsequent requests are faster

**Timeout Handling:**
- Free tier: 10-second timeout
- Paid tier: 60-second timeout
- For long operations, use async tasks (see advanced setup)

**Database Connection Pooling:**

Update `app/__init__.py`:

```python
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_size': 5,
    'pool_recycle': 3600,
    'pool_pre_ping': True,
}
```

### 7.3 Monitoring & Logging

**View Logs in Vercel:**
1. Dashboard → Your Project → Deployments
2. Click latest deployment
3. View "Functions" tab for backend logs
4. View "Output" for build logs

**Enable Backend Logging:**

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    logger.info(f"Fetching tasks for user: {current_user.id}")
    # ... rest of code
```

---

## Common Issues & Solutions

### Issue 1: 502 Bad Gateway

**Cause:** Backend not responding or crashing

**Fix:**
```bash
# Check logs
vercel logs <backend-project-id>

# Redeploy
cd backend && vercel --prod
```

### Issue 2: CORS Errors

**Error:** `Access to XMLHttpRequest blocked by CORS policy`

**Fix:**
```python
CORS(app, 
     resources={r"/api/*": {
         "origins": ["https://your-frontend.vercel.app"],
         "allow_headers": ["Content-Type", "Authorization"]
     }})
```

### Issue 3: Database Connection Timeout

**Cause:** DATABASE_URL not set or invalid

**Fix:**
1. Verify DATABASE_URL in Vercel Settings
2. Test locally:
   ```bash
   python -c "import psycopg2; psycopg2.connect('DATABASE_URL')"
   ```

### Issue 4: JWT Token Errors

**Cause:** SECRET_KEY/JWT_SECRET_KEY mismatch between deployments

**Fix:**
- Ensure both backend and frontend use same keys
- Check environment variables in Vercel Settings
- Verify .env.production files

---

## Pricing

**Vercel Free Tier:**
- Frontend: Unlimited deployments, 100GB bandwidth
- Backend: Up to 100 invocations/day (serverless)
- Postgres: 1 database, 3GB storage

**Upgrade to Pro ($20/month):**
- Unlimited invocations
- Increased bandwidth
- Priority support
- Custom domains included

---

## Rollback & Updates

### Rollback to Previous Deployment

```bash
vercel --prod --target production
# Vercel shows list of previous deployments
# Select one to rollback
```

### Update Backend Code

```bash
cd backend
# Make changes to code
git add .
git commit -m "Update: description"
vercel --prod
```

### Update Environment Variables

1. Go to Vercel Dashboard
2. Project Settings → Environment Variables
3. Edit and save
4. **Redeploy** (changes don't apply without redeployment)

---

## Summary

| Component | Platform | Process |
|-----------|----------|---------|
| Frontend | Vercel | `vercel --prod` |
| Backend | Vercel Serverless | `vercel --prod` |
| Database | Vercel Postgres | Created via dashboard |
| Domains | Vercel | Automatic `*.vercel.app` |
| SSL/HTTPS | Vercel | Automatic |

---

## Next Steps

1. ✅ Restructure backend for serverless (steps 1-3)
2. ✅ Set up PostgreSQL database (step 4)
3. ✅ Deploy backend (step 5)
4. ✅ Deploy frontend (step 6)
5. ✅ Initialize database (step 7)
6. ✅ Test production (step 8)
7. Monitor performance and logs

Your application should now be live at:
- **Frontend:** `https://your-frontend-project.vercel.app`
- **Backend:** `https://your-backend-project.vercel.app`
