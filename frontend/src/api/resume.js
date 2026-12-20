import { apiRequest } from './client.js'

export function analyzeResume(resumeFile, jobDescription) {
  const form = new FormData()
  form.append('resume', resumeFile)
  form.append('job_description', jobDescription)
  return apiRequest('/api/analyze', { method: 'POST', body: form })
}
