export interface Message {
  id: string;
  type: 'user' | 'ai' | 'system' | 'agent';
  content: string;
  timestamp: Date;
  agentId?: string;
  agentName?: string;
  workflowId?: string;
  metadata?: {
    clarificationQuestions?: string[];
    [key: string]: any;
  };
}

export interface ChatSession {
  id: string;
  projectId?: string;
  agentId?: string;
  mode?: 'orchestrated' | 'direct';
  title: string;
  messages: Message[];
  createdAt: Date;
  lastUpdated: Date;
}

export interface SessionData {
  id: string;
  projectId?: string;
  agentId?: string;
  mode?: 'orchestrated' | 'direct';
  messages: Message[];
  lastUpdated: string;
}

export interface ChatContext {
  projectId?: string;
  agentId?: string;
  mode: 'orchestrated' | 'direct';
}