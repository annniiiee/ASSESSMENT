import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Handle response errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth endpoints
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
};

// User endpoints
export const userAPI = {
  getUsers: (page = 1, perPage = 100) =>
    api.get('/users/', { params: { page, per_page: perPage } }),
  getUser: (id) => api.get(`/users/${id}`),
  updateUser: (id, data) => api.put(`/users/${id}`, data),
  deleteUser: (id) => api.delete(`/users/${id}`),
  getAllUsersForCollaboration: () =>
    api.get('/users/', { params: { per_page: 100 } }),
};

// Task endpoints
export const taskAPI = {
  getTasks: (page = 1, perPage = 10, status = null, priority = null) =>
    api.get('/tasks/', {
      params: {
        page,
        per_page: perPage,
        ...(status && { status }),
        ...(priority && { priority }),
      },
    }),
  getTask: (id) => api.get(`/tasks/${id}`),
  createTask: (data) => api.post('/tasks/', data),
  updateTask: (id, data) => api.put(`/tasks/${id}`, data),
  deleteTask: (id) => api.delete(`/tasks/${id}`),
  
  // Collaborator endpoints
  getCollaborators: (taskId) => api.get(`/tasks/${taskId}/collaborators`),
  addCollaborator: (taskId, data) => api.post(`/tasks/${taskId}/collaborators`, data),
  updateCollaboratorRole: (taskId, userId, role) => api.put(`/tasks/${taskId}/collaborators/${userId}`, { role }),
  removeCollaborator: (taskId, userId) => api.delete(`/tasks/${taskId}/collaborators/${userId}`),
};

export default api;
