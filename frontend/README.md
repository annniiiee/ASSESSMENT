# Frontend - Task Management React App

A React-based frontend for the task management application.

## Setup

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Configure API URL (optional):**
   Create a `.env` file:
   ```
   REACT_APP_API_URL=http://localhost:5000/api
   ```

3. **Start development server:**
   ```bash
   npm start
   ```

The application will be available at `http://localhost:3000`

## Features

- User registration and authentication
- Create, read, update, and delete tasks
- Filter tasks by status and priority
- User profile management
- Responsive design

## Project Structure

```
frontend/
├── public/              # Static files
│   └── index.html
├── src/
│   ├── components/      # Reusable components
│   │   ├── Navbar.js
│   │   ├── TaskForm.js
│   │   ├── TaskList.js
│   │   └── TaskCard.js
│   ├── pages/          # Page components
│   │   ├── LoginPage.js
│   │   ├── RegisterPage.js
│   │   ├── TasksPage.js
│   │   └── UserProfile.js
│   ├── services/       # API services
│   │   └── api.js
│   ├── styles/         # CSS files
│   ├── App.js          # Main app component
│   └── index.js        # Entry point
├── package.json        # Dependencies
├── .env               # Environment variables
└── README.md          # This file
```

## Available Scripts

- `npm start` - Runs the app in development mode
- `npm build` - Builds the app for production
- `npm test` - Launches the test runner
- `npm eject` - Ejects from create-react-app (irreversible)

## Environment Variables

Create a `.env` file:
```
REACT_APP_API_URL=http://localhost:5000/api
```

## Build for Production

```bash
npm run build
```

This builds the app for production to the `build` folder.
