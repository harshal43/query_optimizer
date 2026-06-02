export interface LLMConfig {
  provider: 'claude' | 'gpt' | 'gemini';
  model: string;
  endpointUrl?: string;
}

export interface Session {
  id: string;
  llmProvider: string;
  llmModel: string;
  createdAt: string;
}

export interface QuerySubmit {
  originalSql: string;
  warehouse: string;
  abTest: boolean;
}

export interface AgentStep {
  agentName: string;
  stepOrder: number;
  inputData?: string;
  outputData?: string;
  reasoning?: string;
  timestamp: string;
}

export interface OptimizationResult {
  optimizationId: string;
  optimizedSql: string;
  originalCredits: number;
  optimizedCredits: number;
  savingsPercent: number;
  explanation: string;
  warehouseRecommendation?: string;
  isValid: boolean;
  isEquivalent: boolean;
  validationNotes: string;
  agentTrace: AgentStep[];
  variantA?: string;
  variantB?: string;
  variantACredits?: number;
  variantBCredits?: number;
  abWinner?: string;
}

export interface SSEEvent {
  type: 'start' | 'step_running' | 'step_completed' | 'ab_test' | 'completed' | 'error';
  data: any;
  timestamp: string;
}

export interface SnowflakeStatus {
  connected: boolean;
  warehouse: string;
  database: string;
  schema: string;
  mockMode: boolean;
}

export interface QueryHistoryItem {
  id: string;
  queryText: string;
  warehouse: string;
  creditsUsed: number;
  durationMs: number;
  status: string;
  executedAt: string;
}

export interface KnowledgeEntry {
  title: string;
  category: string;
  content: string;
  successRate: number;
  avgSavings: number;
  similarityScore?: number;
}

export interface FeedbackData {
  rating: -1 | 0 | 1;
  comment?: string;
}
