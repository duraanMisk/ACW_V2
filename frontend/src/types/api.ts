/**
 * API client types and error handling
 */

export interface ApiError {
  detail: string;
  status: number;
  statusText: string;
}

export class ApiException extends Error {
  status: number;
  statusText: string;
  detail: string;

  constructor(status: number, statusText: string, detail: string) {
    super(detail);
    this.name = 'ApiException';
    this.status = status;
    this.statusText = statusText;
    this.detail = detail;
  }
}

export interface ApiConfig {
  baseUrl: string;
  wsBaseUrl: string;
  timeout?: number;
}
