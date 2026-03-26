import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
});

export const getGraph = async () => {
  const response = await api.get('/graph');
  return response.data;
};

export const runQuery = async (message, history = []) => {
  const response = await api.post('/query', { message, history });
  return response.data;
};

export const getNodeDetails = async (nodeId) => {
  const response = await api.get(`/node/${nodeId}`);
  return response.data;
};
