import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

export const login = (data) => api.post('/login', data)
export const getSubjects = () => api.get('/subjects')
export const createSubject = (data) => api.post('/subjects', data)
export const deleteSubject = (id) => api.delete(`/subjects/${id}`)
export const createChapter = (data) => api.post('/chapters', data)
export const deleteChapter = (id) => api.delete(`/chapters/${id}`)
export const getQuestions = (params) => api.get('/questions', { params })
export const getQuestion = (id) => api.get(`/questions/${id}`)
export const createQuestion = (data) => api.post('/questions', data)
export const updateQuestion = (id, data) => api.put(`/questions/${id}`, data)
export const deleteQuestion = (id) => api.delete(`/questions/${id}`)
export const getPapers = () => api.get('/papers')
export const getPaper = (id) => api.get(`/papers/${id}`)
export const createPaper = (data) => api.post('/papers', data)
export const deletePaper = (id) => api.delete(`/papers/${id}`)
export const startExam = (data) => api.post('/exams/start', data)
export const getExamQuestions = (id) => api.get(`/exams/${id}/questions`)
export const saveExamAnswers = (id, data) => api.post(`/exams/${id}/save`, data)
export const submitExam = (id) => api.post(`/exams/${id}/submit`)
export const getExamRecords = (params) => api.get('/exams', { params })
export const getExamDetail = (id) => api.get(`/exams/${id}`)
export const getRankings = (params) => api.get('/stats/rankings', { params })
export const getKnowledgeStats = (params) => api.get('/stats/knowledge', { params })
export const getWrongAnswers = (params) => api.get('/stats/wrong-answers', { params })

export default api
