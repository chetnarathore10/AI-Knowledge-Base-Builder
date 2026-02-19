import { useState } from 'react'
import UploadPanel from './components/UploadPanel'
import DocumentList from './components/DocumentList'
import ChatPanel from './components/ChatPanel'
import { Toast, useToast } from './components/Toast'

export default function App() {
    const { toasts, addToast } = useToast()
    const [refreshTrigger, setRefreshTrigger] = useState(0)

    const handleUploadSuccess = () => {
        setRefreshTrigger(t => t + 1)
    }

    return (
        <div className="app-layout">
            {/* Sidebar */}
            <aside className="sidebar">
                <div className="sidebar-header">
                    <div className="sidebar-logo">
                        <div className="logo-icon">✨</div>
                        <div>
                            <div className="logo-text">AI Knowledge Base</div>
                            <div className="logo-subtitle">RAG · Gemini · Qdrant</div>
                        </div>
                    </div>
                </div>

                <UploadPanel
                    onUploadSuccess={handleUploadSuccess}
                    addToast={addToast}
                />

                <DocumentList
                    refreshTrigger={refreshTrigger}
                    addToast={addToast}
                />
            </aside>

            {/* Main Chat */}
            <main className="chat-panel-wrapper" style={{ flex: 1, overflow: 'hidden', display: 'flex' }}>
                <ChatPanel addToast={addToast} />
            </main>

            {/* Toast notifications */}
            <Toast toasts={toasts} />
        </div>
    )
}
