
const API_BASE_URL = "http://127.0.0.1:8000";

export interface Repository {
  id: number;
  name: string;
  repo_url: string;
  description: string | null;
  created_at: string;
}

export interface RepositoryCreate {
  name: string;
  repo_url: string;
  description?: string;
}

export interface HealthResponse {
  status: string;
  database: string;
}

export interface DashboardStats {
  total_repositories: number;
  total_files: number;
  total_chunks: number;
  total_embeddings: number;
}

export interface SearchResult {
  chunk_id: number;
  file_path: string;
  language: string | null;
  start_line: number;
  end_line: number;
  content: string;
  similarity?: number;
  relevance?: number;
  rrf_score: number;
  vector_rank: number | null;
  keyword_rank: number | null;
}

export interface SearchResponse {
  query: string;
  total_results: number;
  results: SearchResult[];
}

export interface AskSource {
  file_path: string;
  language: string | null;
  start_line: number;
  end_line: number;
  chunk_id: number;
  rrf_score: number;
}

export interface AskResponse {
  query: string;
  answer: string;
  sources: AskSource[];
}

async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, options);

  if (!response.ok) {
    let message = `API error: ${response.status} ${response.statusText}`;

    try {
      const errorData = await response.json();
      message = errorData.detail || message;
    } catch {
      // Keep the default error message.
    }

    throw new Error(message);
  }

  return response.json();
}

export function getHealth(): Promise<HealthResponse> {
  return apiRequest<HealthResponse>("/health");
}

export function getRepositories(): Promise<Repository[]> {
  return apiRequest<Repository[]>("/repositories/");
}

export function createRepository(
  repository: RepositoryCreate
): Promise<Repository> {
  return apiRequest<Repository>("/repositories/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(repository),
  });
}

export function getDashboardStats(): Promise<DashboardStats> {
  return apiRequest<DashboardStats>("/dashboard/stats");
}

export function searchCode(
  query: string,
  limit = 5
): Promise<SearchResponse> {
  return apiRequest<SearchResponse>(
    `/hybrid-search/?query=${encodeURIComponent(query)}&limit=${limit}`
  );
}

export function askCodeLens(
  query: string,
  limit = 5
): Promise<AskResponse> {
  return apiRequest<AskResponse>(
    `/ask/?query=${encodeURIComponent(query)}&limit=${limit}`
  );
}
