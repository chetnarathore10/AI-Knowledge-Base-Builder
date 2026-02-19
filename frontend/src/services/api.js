import axios from 'axios'

const api = axios.create({
    baseURL: 'http://localhost:8000',
    timeout: 120000, // 2-min timeout for large PDFs
})

export async function uploadPdf(file, onUploadProgress) {
    const formData = new FormData()
    formData.append('file', file)
    const res = await api.post('/upload-pdf', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress,
    })
    return res.data
}

export async function askQuestion(question, top_k = 5) {
    const res = await api.post('/ask', { question, top_k })
    return res.data
}

export async function listDocuments() {
    const res = await api.get('/documents')
    return res.data
}

export async function deleteDocument(docId) {
    const res = await api.delete(`/document/${docId}`)
    return res.data
}
