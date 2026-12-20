import { apiRequest } from './client.js'

export function listAnalyses() {
  return apiRequest('/api/analyses')
}

export function getAnalysis(id) {
  return apiRequest(`/api/analyses/${id}`)
}
