import api from './index.js'

export function uploadResume({ user_id, file }) {
  const formData = new FormData()
  formData.append('user_id', user_id)
  formData.append('file', file)

  return api.post('/api/v1/rag/upload-resume', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
}

export function queryResume(payload) {
  return api.post('/api/v1/rag/query', payload)
}
