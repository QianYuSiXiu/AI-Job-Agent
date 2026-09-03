import api from './index.js'

export function runWorkflow(payload) {
  return api.post('/api/v1/agent/run-workflow', payload)
}
