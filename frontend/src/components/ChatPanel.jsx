import { useState, useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import { askQuestion } from '../services/api'

function formatTime(date) {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

function SourcesPanel({ sources }) {
    const [open, setOpen] = useState(false)
    if (!sources || sources.length === 0) return null
    return (
        <div style={{ marginTop: '6px' }}>
            <button
                className="sources-toggle"
                onClick={() => setOpen(o => !o)}
                id="sources-toggle-btn"
            >
                {open ? '▾' : '▸'} {sources.length} source{sources.length !== 1 ? 's' : ''}
            </button>
            {open && (
                <div className="sources-list">
                    {sources.map((s, i) => (
                        <div key={i} className="source-card">
                            <div className="source-card-header">
                                <span className="source-filename">📄 {s.filename}</span>
                                <div className="source-meta">
                                    <span>Page {s.page}</span>
                                    <span>Score: {s.score}</span>
                                </div>
                            </div>
                            <div className="source-excerpt">"{s.excerpt}"</div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    )
}

function ThinkingBubble() {
    return (
        <div className="message assistant">
            <div className="message-avatar">🤖</div>
            <div className="message-content">
                <div className="message-bubble">
                    <div className="thinking-bubble">
                        <div className="dot" />
                        <div className="dot" />
                        <div className="dot" />
                    </div>
                </div>
            </div>
        </div>
    )
}

function WelcomeScreen() {
    return (
        <div className="chat-welcome">
            <div className="welcome-orb">🧠</div>
            <h1 className="welcome-title">AI Knowledge Base</h1>
            <p className="welcome-subtitle">
                Upload your PDF documents on the left, then ask me anything about their content.
                I'll find the most relevant information and answer your questions.
            </p>
            <div className="welcome-steps">
                {[
                    { n: 1, text: 'Upload a PDF document' },
                    { n: 2, text: 'Ask a question about it' },
                    { n: 3, text: 'Get AI-grounded answers' },
                ].map(s => (
                    <div key={s.n} className="welcome-step">
                        <div className="welcome-step-num">{s.n}</div>
                        <p>{s.text}</p>
                    </div>
                ))}
            </div>
        </div>
    )
}

export default function ChatPanel({ addToast }) {
    const [messages, setMessages] = useState([])
    const [input, setInput] = useState('')
    const [loading, setLoading] = useState(false)
    const messagesEndRef = useRef(null)
    const textareaRef = useRef(null)

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }, [messages, loading])

    const handleSend = async () => {
        const question = input.trim()
        if (!question || loading) return

        const userMsg = {
            id: Date.now(),
            role: 'user',
            content: question,
            time: new Date(),
        }
        setMessages(prev => [...prev, userMsg])
        setInput('')
        setLoading(true)

        // Reset textarea height
        if (textareaRef.current) {
            textareaRef.current.style.height = 'auto'
        }

        try {
            const result = await askQuestion(question)
            const assistantMsg = {
                id: Date.now() + 1,
                role: 'assistant',
                content: result.answer,
                sources: result.sources || [],
                time: new Date(),
            }
            setMessages(prev => [...prev, assistantMsg])
        } catch (err) {
            const msg = err?.response?.data?.detail || 'Failed to get answer. Is the backend running?'
            addToast(msg, 'error')
            const errorMsg = {
                id: Date.now() + 1,
                role: 'assistant',
                content: '⚠️ ' + msg,
                sources: [],
                time: new Date(),
            }
            setMessages(prev => [...prev, errorMsg])
        } finally {
            setLoading(false)
        }
    }

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            handleSend()
        }
    }

    const handleInput = (e) => {
        setInput(e.target.value)
        // Auto-resize textarea
        const ta = e.target
        ta.style.height = 'auto'
        ta.style.height = Math.min(ta.scrollHeight, 120) + 'px'
    }

    return (
        <div className="chat-panel">
            <div className="chat-header">
                <div>
                    <div className="chat-header-title">💬 Chat</div>
                    <div className="chat-header-subtitle">Powered by Google Gemini & RAG</div>
                </div>
                {messages.length > 0 && (
                    <button
                        className="chat-clear-btn"
                        onClick={() => setMessages([])}
                        id="clear-chat-btn"
                    >
                        Clear chat
                    </button>
                )}
            </div>

            <div className="chat-messages" id="chat-messages">
                {messages.length === 0 ? (
                    <WelcomeScreen />
                ) : (
                    messages.map(msg => (
                        <div key={msg.id} className={`message ${msg.role}`} id={`msg-${msg.id}`}>
                            <div className="message-avatar">
                                {msg.role === 'user' ? '👤' : '🤖'}
                            </div>
                            <div className="message-content">
                                <div className="message-bubble">
                                    {msg.role === 'assistant' ? (
                                        <ReactMarkdown>{msg.content}</ReactMarkdown>
                                    ) : (
                                        msg.content
                                    )}
                                </div>
                                {msg.role === 'assistant' && (
                                    <SourcesPanel sources={msg.sources} />
                                )}
                                <span className="message-time">{formatTime(msg.time)}</span>
                            </div>
                        </div>
                    ))
                )}
                {loading && <ThinkingBubble />}
                <div ref={messagesEndRef} />
            </div>

            <div className="chat-input-area">
                <div className="chat-input-wrapper">
                    <textarea
                        ref={textareaRef}
                        className="chat-input"
                        id="chat-input"
                        placeholder="Ask anything about your documents…"
                        value={input}
                        onChange={handleInput}
                        onKeyDown={handleKeyDown}
                        rows={1}
                        disabled={loading}
                    />
                    <button
                        className="send-btn"
                        id="send-btn"
                        onClick={handleSend}
                        disabled={!input.trim() || loading}
                        title="Send (Enter)"
                    >
                        ➤
                    </button>
                </div>
                <p className="chat-input-hint">Enter to send · Shift+Enter for new line</p>
            </div>
        </div>
    )
}
