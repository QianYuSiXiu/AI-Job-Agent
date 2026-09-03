import api from './index.js'

export function getHealthStatus() {
  return api.get('/health')
}
