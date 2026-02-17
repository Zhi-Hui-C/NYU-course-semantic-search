import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
});

// Attach JWT token to every request if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth
export const register = (data) => api.post('/auth/register', data);
export const login = (username, password) => {
  const form = new URLSearchParams();
  form.append('username', username);
  form.append('password', password);
  return api.post('/auth/login', form, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  });
};
export const getMe = () => api.get('/auth/me');

// Scrape & Embed
export const triggerScrape = () => api.post('/scrape');
export const getScrapeStatus = () => api.get('/scrape/status');
export const triggerEmbed = () => api.post('/embed');
export const getEmbedStatus = () => api.get('/embed/status');

// Courses
export const getCourseCount = () => api.get('/courses/count');
export const getCourse = (id) => api.get(`/courses/${id}`);
export const getCourseDetails = (id) => api.get(`/courses/${id}/details`);

// Search
export const searchCourses = (query, n_results = 100) =>
  api.post('/search', { query, n_results });

// Saved courses
export const getSavedCourses = () => api.get('/saved');
export const saveCourse = (course_id, notes = '') =>
  api.post('/saved', { course_id, notes });
export const unsaveCourse = (course_id) => api.delete(`/saved/${course_id}`);

// Votes
export const voteCourse = (course_id, query) =>
  api.post('/vote', { course_id, query });

export default api;
