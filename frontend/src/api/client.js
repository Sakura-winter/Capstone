import axios from 'axios';
import { sanitizeObject } from '../security/inputSanitizer';

// Direct binding to the Spring Boot REST Backend
const API_BASE_URL = 'http://localhost:8080/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000, // 10 second timeout against slow-loris & hanging requests
  headers: {
    'Content-Type': 'application/json',
    'X-Requested-With': 'XMLHttpRequest',
  },
});

// Request Interceptor: Sanitize outgoing payloads to prevent SQLi & XSS data leakage
apiClient.interceptors.request.use(
  (config) => {
    // Sanitize JSON request data if present and not FormData
    if (config.data && !(config.data instanceof FormData) && typeof config.data === 'object') {
      config.data = sanitizeObject(config.data);
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response Interceptor: Filter sensitive internal errors and handle WAF/rate-limit codes
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      const status = error.response.status;
      if (status === 429) {
        console.warn('[Security / WAF] Rate limit triggered: 429 Too Many Requests.');
      } else if (status === 403) {
        console.warn('[Security / WAF] Request blocked: 403 Forbidden.');
      }
      // Mask any internal stack traces or database info leaked in response
      if (error.response.data && typeof error.response.data === 'object') {
        delete error.response.data.stackTrace;
        delete error.response.data.exception;
        delete error.response.data.sql;
      }
    }
    return Promise.reject(error);
  }
);

export const api = {
  // Health
  checkHealth: () => apiClient.get('/health'),

  // Companies & Employees
  getCompanies: () => apiClient.get('/companies'),
  getCompanyById: (id) => apiClient.get(`/companies/${id}`),
  createCompany: (data) => apiClient.post('/companies', data),
  getEmployees: (companyId, actorId) => 
    apiClient.get(`/companies/${companyId}/employees`, {
      headers: { 'X-Actor-Employee-Id': actorId }
    }),
  addEmployee: (companyId, actorId, data) => 
    apiClient.post(`/companies/${companyId}/employees`, data, {
      headers: { 'X-Actor-Employee-Id': actorId }
    }),
  updateEmployeePermissions: (companyId, employeeId, actorId, data) => 
    apiClient.patch(`/companies/${companyId}/employees/${employeeId}`, data, {
      headers: { 'X-Actor-Employee-Id': actorId }
    }),

  // Jobs
  getCompanyJobs: (companyId, actorId, status) => 
    apiClient.get(`/companies/${companyId}/jobs`, {
      params: status ? { status } : {},
      headers: { 'X-Actor-Employee-Id': actorId }
    }),
  createJobPost: (companyId, actorId, data) => 
    apiClient.post(`/companies/${companyId}/jobs`, data, {
      headers: { 'X-Actor-Employee-Id': actorId }
    }),
  updateJobPost: (companyId, jobId, actorId, data) => 
    apiClient.patch(`/companies/${companyId}/jobs/${jobId}`, data, {
      headers: { 'X-Actor-Employee-Id': actorId }
    }),
  getPublicJobFeed: () => apiClient.get('/jobs/feed'),

  // Resumes & Candidates
  uploadResume: (formData) => 
    apiClient.post('/candidates/upload-resume', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }),
  getCandidates: () => apiClient.get('/candidates'),

  // Matching & Bias Audit
  evaluateSingle: (candId, jobId) => apiClient.post(`/matching/evaluate/${candId}/${jobId}`),
  evaluateAllAndAudit: (jobId) => apiClient.post(`/matching/evaluate-all/${jobId}`),
  getBiasReport: (jobId) => apiClient.get(`/matching/bias-audit/${jobId}`),

  // Curriculum & Analytics
  getGapAnalysis: (candId, jobId) => apiClient.get(`/curriculum/gap-analysis/${candId}/${jobId}`),
  getRegionalDeficits: (district) => apiClient.get(`/curriculum/regional-deficits`, { params: { district } }),
  getPlatformOverview: () => apiClient.get('/analytics/overview'),

  // ─────────────────────────────────────────────────────────────────────────
  // MongoDB Atlas Cloud Integration (Port 5000)
  // ─────────────────────────────────────────────────────────────────────────
  mongo: {
    checkHealth: () => axios.get('http://localhost:5000/api/health', { timeout: 4000 }),
    submitFeedback: (data) => axios.post('http://localhost:5000/api/feedback', data, { timeout: 6000 }),
    getFeedbacks: () => axios.get('http://localhost:5000/api/feedback', { timeout: 6000 }),
    submitTicket: (data) => axios.post('http://localhost:5000/api/tickets', data, { timeout: 6000 }),
    syncProfile: (data) => axios.post('http://localhost:5000/api/profiles/sync', data, { timeout: 6000 }),
  },
};

export default apiClient;
