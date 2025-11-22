import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:4001/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

export const healthCheck = async () => {
  const response = await api.get('/health');
  return response.data;
};

export const predictTransaction = async (transactionData) => {
  const response = await api.post('/predict', transactionData);
  return response.data;
};

export const predictBatch = async (transactions) => {
  const response = await api.post('/predict/batch', { transactions });
  return response.data;
};

export const submitFeedback = async (feedbackData) => {
  const payload = {
    transaction_id: feedbackData.transaction_id,
    user_id: feedbackData.user_id,
    corrected_category: feedbackData.corrected_category,
    note: feedbackData.note
  };
  
  const response = await api.post('/feedback', payload);
  return response.data;
};

export const getInsights = async (params = {}) => {
  const response = await api.get('/insights', { params });
  return response.data;
};

export const getCategoryDistribution = async (params = {}) => {
  const response = await api.get('/insights/category-distribution', { params });
  return response.data;
};

export const getSpendingTrends = async (params = {}) => {
  const response = await api.get('/insights/spending-trends', { params });
  return response.data;
};

export const retrainModel = async () => {
  const response = await api.post('/retrain');
  return response.data;
};

export const getTransactions = async (params = {}) => {
  const response = await api.get('/transactions', { params });
  return response.data;
};

export const getTransaction = async (transactionId) => {
  const response = await api.get(`/transactions/${transactionId}`);
  return response.data;
};

export default api;
