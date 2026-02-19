import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { uploadPdf } from '../services/api'

export default function UploadPanel({ onUploadSuccess, addToast }) {
    const [selectedFile, setSelectedFile] = useState(null)
    const [uploading, setUploading] = useState(false)
    const [progress, setProgress] = useState(0)
    const [status, setStatus] = useState(null) // { type: 'success'|'error', message }

    const onDrop = useCallback((acceptedFiles) => {
        const file = acceptedFiles[0]
        if (file) {
            setSelectedFile(file)
            setStatus(null)
        }
    }, [])

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: { 'application/pdf': ['.pdf'] },
        maxFiles: 1,
        disabled: uploading,
    })

    const handleUpload = async () => {
        if (!selectedFile) return
        setUploading(true)
        setProgress(0)
        setStatus(null)

        try {
            const result = await uploadPdf(selectedFile, (evt) => {
                if (evt.total) {
                    setProgress(Math.round((evt.loaded / evt.total) * 100))
                }
            })
            setStatus({
                type: 'success',
                message: `✓ ${result.filename} — ${result.chunks_stored} chunks stored`,
            })
            setSelectedFile(null)
            addToast(`"${result.filename}" uploaded successfully!`, 'success')
            onUploadSuccess?.()
        } catch (err) {
            const msg = err?.response?.data?.detail || err.message || 'Upload failed'
            setStatus({ type: 'error', message: msg })
            addToast(msg, 'error')
        } finally {
            setUploading(false)
            setProgress(0)
        }
    }

    const removeFile = (e) => {
        e.stopPropagation()
        setSelectedFile(null)
        setStatus(null)
    }

    return (
        <div className="upload-section">
            <h3>Upload Document</h3>

            <div
                {...getRootProps()}
                className={`dropzone ${isDragActive ? 'active' : ''}`}
                id="pdf-dropzone"
            >
                <input {...getInputProps()} id="pdf-file-input" />
                <span className="dropzone-icon">📄</span>
                <p>
                    <strong>{isDragActive ? 'Drop your PDF here' : 'Drag & drop a PDF'}</strong>
                    or click to browse
                </p>
                <p className="dropzone-hint">PDF files only, up to 50MB</p>
            </div>

            {selectedFile && (
                <div className="file-selected">
                    <span className="file-selected-icon">📎</span>
                    <span className="file-selected-name">{selectedFile.name}</span>
                    <button className="file-remove-btn" onClick={removeFile} title="Remove file">✕</button>
                </div>
            )}

            {uploading && (
                <div className="upload-progress">
                    <div className="upload-progress-bar" style={{ width: `${progress || 30}%` }} />
                </div>
            )}

            {status && (
                <div className={`upload-status ${status.type}`}>
                    {status.message}
                </div>
            )}

            <button
                className="upload-btn"
                id="upload-submit-btn"
                onClick={handleUpload}
                disabled={!selectedFile || uploading}
            >
                {uploading ? (
                    <>
                        <span>⏳</span> Processing...
                    </>
                ) : (
                    <>
                        <span>⬆️</span> Upload & Process
                    </>
                )}
            </button>
        </div>
    )
}
