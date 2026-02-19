import { useEffect, useState, useCallback } from 'react'
import { listDocuments, deleteDocument } from '../services/api'

export default function DocumentList({ refreshTrigger, addToast }) {
    const [documents, setDocuments] = useState([])
    const [loading, setLoading] = useState(true)
    const [deletingId, setDeletingId] = useState(null)

    const fetchDocuments = useCallback(async () => {
        try {
            const data = await listDocuments()
            setDocuments(data.documents || [])
        } catch (err) {
            console.error('Failed to fetch documents', err)
        } finally {
            setLoading(false)
        }
    }, [])

    useEffect(() => {
        fetchDocuments()
    }, [fetchDocuments, refreshTrigger])

    const handleDelete = async (doc) => {
        if (!window.confirm(`Delete "${doc.filename}" and all its vectors?`)) return
        setDeletingId(doc.doc_id)
        try {
            await deleteDocument(doc.doc_id)
            setDocuments(prev => prev.filter(d => d.doc_id !== doc.doc_id))
            addToast(`"${doc.filename}" deleted.`, 'info')
        } catch (err) {
            const msg = err?.response?.data?.detail || 'Delete failed'
            addToast(msg, 'error')
        } finally {
            setDeletingId(null)
        }
    }

    return (
        <div className="docs-section">
            <h3>
                Documents
                {documents.length > 0 && (
                    <span className="doc-count">{documents.length}</span>
                )}
            </h3>

            {loading ? (
                <div className="docs-empty">
                    <span>⏳</span>
                    Loading documents...
                </div>
            ) : documents.length === 0 ? (
                <div className="docs-empty">
                    <span>📭</span>
                    No documents yet.<br />
                    Upload a PDF to get started.
                </div>
            ) : (
                <ul className="doc-list">
                    {documents.map(doc => (
                        <li key={doc.doc_id} className="doc-item" id={`doc-${doc.doc_id}`}>
                            <span className="doc-icon">📄</span>
                            <span className="doc-name" title={doc.filename}>
                                {doc.filename}
                            </span>
                            <button
                                className="doc-delete-btn"
                                title="Delete document"
                                onClick={() => handleDelete(doc)}
                                disabled={deletingId === doc.doc_id}
                                id={`delete-doc-${doc.doc_id}`}
                            >
                                {deletingId === doc.doc_id ? '⏳' : '🗑️'}
                            </button>
                        </li>
                    ))}
                </ul>
            )}
        </div>
    )
}
