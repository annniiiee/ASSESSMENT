import React from 'react';
import TaskCard from './TaskCard';
import '../styles/TaskList.css';

function TaskList({ tasks, currentUser, onTaskDeleted }) {
  if (tasks.length === 0) {
    return <div className="no-tasks">No tasks found. Create one to get started! 🚀</div>;
  }

  const handleTaskUpdated = () => {
    onTaskDeleted(); // Refresh task list
  };

  return (
    <div className="task-list">
      {tasks.map((task) => (
        <TaskCard 
          key={task.id} 
          task={task} 
          currentUser={currentUser}
          onTaskDeleted={onTaskDeleted}
          onTaskUpdated={handleTaskUpdated}
        />
      ))}
    </div>
  );
}

export default TaskList;
