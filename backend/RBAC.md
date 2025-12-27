# Role-Based Access Control (RBAC) Implementation

## Overview

Your application now has a complete Role-Based Access Control system with three distinct roles:

1. **Owner** - Full control over their tasks
2. **Collaborator** - Can view and edit shared tasks
3. **Viewer** - Read-only access to shared tasks

## Database Schema

### Users Table
```
id (Integer, Primary Key)
username (String)
email (String)
password_hash (String)
full_name (String)
is_active (Boolean)
created_at (DateTime)
updated_at (DateTime)
```

### Tasks Table
```
id (Integer, Primary Key)
title (String)
description (Text)
status (String) - pending, in_progress, completed
priority (String) - low, medium, high
owner_id (Integer, Foreign Key to users)
created_at (DateTime)
updated_at (DateTime)
due_date (DateTime)
```

### TaskCollaborators Table (NEW)
```
id (Integer, Primary Key)
task_id (Integer, Foreign Key to tasks)
user_id (Integer, Foreign Key to users)
role (String) - 'collaborator' or 'viewer'
added_at (DateTime)
```

## Role Permissions Matrix

| Action | Owner | Collaborator | Viewer |
|--------|-------|--------------|--------|
| Create task | ✅ | ❌ | ❌ |
| View own task | ✅ | - | - |
| View shared task | ✅ | ✅ | ✅ |
| Edit own task | ✅ | - | - |
| Edit shared task | ✅ | ✅ | ❌ |
| Delete task | ✅ | ❌ | ❌ |
| Add collaborators | ✅ | ❌ | ❌ |
| Remove collaborators | ✅ | ❌ | ❌ |
| Change role | ✅ | ❌ | ❌ |
| Get collaborators | ✅ | ✅ | ✅ |

## API Endpoints

### Task Management

#### Get All Tasks
```
GET /api/tasks/
Authorization: Bearer <token>
```
Returns tasks owned by user + tasks they collaborate on

#### Get Task Details
```
GET /api/tasks/<task_id>
Authorization: Bearer <token>
```
Requires: View access

#### Create Task
```
POST /api/tasks/
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Task Title",
  "description": "Task description",
  "priority": "high",
  "due_date": "2025-12-31T23:59:59"
}
```
Only owner can create

#### Update Task
```
PUT /api/tasks/<task_id>
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Updated Title",
  "status": "in_progress",
  "priority": "medium"
}
```
Requires: Edit access (Owner or Collaborator with role='collaborator')

#### Delete Task
```
DELETE /api/tasks/<task_id>
Authorization: Bearer <token>
```
Owner only

### Collaborator Management

#### Get Collaborators
```
GET /api/tasks/<task_id>/collaborators
Authorization: Bearer <token>
```
Requires: View access

Response:
```json
{
  "task_id": 1,
  "collaborators": [
    {
      "id": 1,
      "username": "owner",
      "role": "owner",
      "added_at": "2025-12-27T10:00:00"
    },
    {
      "id": 2,
      "username": "collaborator",
      "role": "collaborator",
      "added_at": "2025-12-27T10:30:00"
    }
  ]
}
```

#### Add Collaborator
```
POST /api/tasks/<task_id>/collaborators
Authorization: Bearer <token>
Content-Type: application/json

{
  "user_id": 2,
  "role": "collaborator"
}
```
Roles: `collaborator` or `viewer`
Owner only

#### Update Collaborator Role
```
PUT /api/tasks/<task_id>/collaborators/<collaborator_id>
Authorization: Bearer <token>
Content-Type: application/json

{
  "role": "viewer"
}
```
Owner only

#### Remove Collaborator
```
DELETE /api/tasks/<task_id>/collaborators/<collaborator_id>
Authorization: Bearer <token>
```
Owner only

## Usage Examples

### 1. Create a Task (Owner)
```bash
curl -X POST http://localhost:5000/api/tasks/ \
  -H "Authorization: Bearer eyJ0eXAi..." \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Project Alpha",
    "description": "Complete project requirements",
    "priority": "high"
  }'
```

### 2. Add Collaborator
```bash
curl -X POST http://localhost:5000/api/tasks/1/collaborators \
  -H "Authorization: Bearer eyJ0eXAi..." \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 2,
    "role": "collaborator"
  }'
```

### 3. Collaborator Edits Task
```bash
curl -X PUT http://localhost:5000/api/tasks/1 \
  -H "Authorization: Bearer eyJ0eXAi..." \
  -H "Content-Type: application/json" \
  -d '{
    "status": "in_progress",
    "priority": "high"
  }'
```

### 4. Viewer Tries to Edit (Will Fail)
```bash
curl -X PUT http://localhost:5000/api/tasks/1 \
  -H "Authorization: Bearer eyJ0eXAi..." \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Updated"
  }'
# Response: 403 Forbidden - "Access denied. You do not have permission to edit this task"
```

## Access Control Implementation

### Permission Methods in Task Model

```python
task.can_view(user_id)    # Check if user can view
task.can_edit(user_id)    # Check if user can edit
task.can_delete(user_id)  # Check if user can delete (owner only)
```

### Middleware Decorators

```python
@check_task_access(action='view')   # Check view permission
@check_task_access(action='edit')   # Check edit permission
@check_task_access(action='delete')  # Check delete permission
```

## Testing RBAC

Run the comprehensive RBAC tests:

```bash
cd backend
pytest tests/test_rbac.py -v
```

Test cases covered:
- ✅ Owner can create, edit, delete, and manage collaborators
- ✅ Collaborator can view and edit shared tasks
- ✅ Collaborator cannot delete tasks
- ✅ Viewer can only view tasks (read-only)
- ✅ Viewer cannot edit or delete
- ✅ Unauthorized users cannot access private tasks
- ✅ Users only see their own and shared tasks

## Error Responses

### 401 Unauthorized
Missing or invalid token
```json
{
  "error": "Missing authorization token"
}
```

### 403 Forbidden
Insufficient permissions
```json
{
  "error": "Access denied. You do not have permission to edit this task"
}
```

### 404 Not Found
Task or user not found
```json
{
  "error": "Task not found"
}
```

### 409 Conflict
Duplicate collaborator
```json
{
  "error": "User is already a collaborator"
}
```

## Database Reset

If you need to reset the database and recreate tables:

```bash
python reset_db.py
```

This will:
- Drop all existing tables
- Create new tables with RBAC schema
- Initialize the database for use

## Security Notes

1. **Password Hashing**: All passwords are hashed using werkzeug.security
2. **JWT Tokens**: 24-hour expiration, includes user_id and username
3. **Database Constraints**: Unique constraint on (task_id, user_id) in collaborators
4. **Input Validation**: All inputs validated before processing
5. **Authorization Checks**: Every endpoint checks user permissions

## Migration from Old Schema

If upgrading from the old schema (where tasks had user_id):

1. Run `python reset_db.py` to reset database
2. Existing tasks will be lost (backup first if needed)
3. All new tasks will use the owner_id/collaborator structure

## Future Enhancements

- [ ] Task groups/projects
- [ ] Sub-tasks
- [ ] Task comments and discussions
- [ ] Activity audit log
- [ ] Real-time notifications
- [ ] Calendar view with RBAC
- [ ] File attachments with access control
- [ ] Advanced filtering by collaborator
- [ ] Task templates with default collaborators
