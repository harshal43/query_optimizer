import axios from 'axios';

export const api = axios.create({
  baseURL: '', // Uses Vite proxy
  headers: {
    'Content-Type': 'application/json',
  },
});

export async function submitOptimization(
  query: string,
  sessionId: string,
  warehouse: string = 'SMALL',
  abTest: boolean = false,
  llmProvider: string = 'claude'
): Promise<{ query_id: string }> {
  const response = await api.post('/api/v1/queries/optimize', {
    original_sql: query,
    warehouse,
    ab_test: abTest,
  });
  return response.data;
}

export function createOptimizationStream(
  query: string,
  sessionId: string,
  warehouse: string = 'SMALL',
  abTest: boolean = false,
  llmProvider: string = 'claude'
): EventSource {
  const params = new URLSearchParams({
    query,
    session_id: sessionId,
    warehouse,
    ab_test: String(abTest),
    llm_provider: llmProvider,
  });
  return new EventSource(`/api/v1/queries/optimize/stream?${params.toString()}`);
}

export async function submitFeedback(
  optimizationId: string,
  rating: -1 | 0 | 1,
  comment?: string
) {
  const response = await api.post(`/api/v1/queries/optimizations/${optimizationId}/feedback`, {
    rating,
    comment,
  });
  return response.data;
}

export async function getOptimizationSteps(optimizationId: string) {
  const response = await api.get(`/api/v1/queries/optimizations/${optimizationId}/steps`);
  return response.data;
}

export async function getKnowledgeStats() {
  const response = await api.get('/api/v1/knowledge/stats');
  return response.data;
}

export async function searchKnowledge(query: string, topK: number = 5) {
  const response = await api.post('/api/v1/knowledge/search', {
    query,
    top_k: topK,
  });
  return response.data;
}

export async function getSnowflakeHistory() {
  const response = await api.get('/api/v1/snowflake/history');
  return response.data;
}

export async function getSnowflakeSchemas() {
  const response = await api.get('/api/v1/snowflake/schemas');
  return response.data;
}
