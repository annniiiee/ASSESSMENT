import React, { useState, useEffect } from 'react';
import { userAPI, taskAPI } from '../services/api';
import '../styles/CollaboratorModal.css';

function CollaboratorModal({ taskId, currentUserId, onClose, onSuccess }) {
  const [users, setUsers] = useState([]);
  const [selectedUserId, setSelectedUserId] = useState('');
  const [role, setRole] = useState('viewer');
  const [loading, setLoading] = useState(false);
  const [collaborators, setCollaborators] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchUsers();
    fetchCollaborators();
  }, [taskId]);

  const fetchUsers = async () => {
    try {
      const response = await userAPI.getUsers(1, 100);
      // Filter out current user
      const filteredUsers = response.data.users.filter(u => u.id !== currentUserId);
      setUsers(filteredUsers);
    } catch (err) {
      setError('Failed to load users');
    }
  };

  const fetchCollaborators = async () => {
    try {
      const response = await taskAPI.getCollaborators(taskId);
      setCollaborators(response.data.collaborators || []);
    } catch (err) {
      console.error('Failed to load collaborators:', err);
    }
  };

  const handleAddCollaborator = async () => {
    if (!selectedUserId) {
      setError('Please select a user');
      return;
    }

    setLoading(true);
    setError('');

    try {
      await taskAPI.addCollaborator(taskId, {
        user_id: parseInt(selectedUserId),
        role: role
      });
      setSelectedUserId('');
      setRole('viewer');
      fetchCollaborators();
      onSuccess();
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to add collaborator');
    } finally {
      setLoading(false);
    }
  };

  const handleRemoveCollaborator = async (userId) => {
    if (!window.confirm('Remove this collaborator?')) return;

    try {
      await taskAPI.removeCollaborator(taskId, userId);
      fetchCollaborators();
      onSuccess();
    } catch (err) {
      setError('Failed to remove collaborator');
    }
  };

  const handleUpdateRole = async (userId, newRole) => {
    try {
      await taskAPI.updateCollaboratorRole(taskId, userId, newRole);
      fetchCollaborators();
      onSuccess();
    } catch (err) {
      setError('Failed to update role');
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-container" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Manage Task Collaborators</h2>
          <button className="close-btn" onClick={onClose}>✕</button>
        </div>

        {error && <div className="error-message">{error}</div>}

        <div className="modal-body">
          {/* Current Collaborators */}
          <div className="section">
            <h3>Current Collaborators ({collaborators.length})</h3>
            {collaborators.length === 0 ? (
              <p className="empty-state">No collaborators yet</p>
            ) : (
              <div className="collaborators-list">
                {collaborators.map(collab => (
                  <div key={collab.id} className="collaborator-item">
                    <div className="collab-info">
                      <div className="username">{collab.username}</div>
                      <div className="role-info">
                        {collab.role === 'owner' ? (
                          <span className="badge badge-owner">👑 Owner</span>
                        ) : (
                          <select
                            value={collab.role}
                            onChange={(e) => handleUpdateRole(collab.user_id, e.target.value)}
                            className="role-select"
                          >
                            <option value="viewer">👁️ Viewer (Read-only)</option>
                            <option value="collaborator">✏️ Collaborator (Edit)</option>
                          </select>
                        )}
                      </div>
                    </div>
                    {collab.role !== 'owner' && (
                      <button
                        className="remove-btn"
                        onClick={() => handleRemoveCollaborator(collab.user_id)}
                      >
                        🗑️ Remove
                      </button>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>

          <hr className="section-divider" />

          {/* Add New Collaborator */}
          <div className="section">
            <h3>Add New Collaborator</h3>
            
            <div className="form-group">
              <label>Select User:</label>
              <select
                value={selectedUserId}
                onChange={(e) => setSelectedUserId(e.target.value)}
                className="user-select"
              >
                <option value="">-- Choose a user --</option>
                {users.map(user => (
                  <option key={user.id} value={user.id}>
                    {user.username} ({user.email})
                  </option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label>Role:</label>
              <div className="role-options">
                <label className="radio-label">
                  <input
                    type="radio"
                    value="viewer"
                    checked={role === 'viewer'}
                    onChange={(e) => setRole(e.target.value)}
                  />
                  <span className="radio-text">
                    👁️ <strong>Viewer</strong> - Can only view tasks (read-only)
                  </span>
                </label>
                <label className="radio-label">
                  <input
                    type="radio"
                    value="collaborator"
                    checked={role === 'collaborator'}
                    onChange={(e) => setRole(e.target.value)}
                  />
                  <span className="radio-text">
                    ✏️ <strong>Collaborator</strong> - Can view and edit tasks
                  </span>
                </label>
              </div>
            </div>

            <button
              className="btn-add-collaborator"
              onClick={handleAddCollaborator}
              disabled={!selectedUserId || loading}
            >
              {loading ? 'Adding...' : '➕ Add Collaborator'}
            </button>
          </div>
        </div>

        <div className="modal-footer">
          <button className="btn-close" onClick={onClose}>Close</button>
        </div>
      </div>
    </div>
  );
}

export default CollaboratorModal;
