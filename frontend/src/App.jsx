import { useEffect, useRef, useState } from 'react'
import { sendQuestion } from './services/api.js'

const starterMessage = {
    role: 'assistant',
    answer: 'مرحبًا، كيف يمكنني مساعدتك؟',
    citations: [],
}

function createSession(messages = [starterMessage]) {
    return {
        id: crypto.randomUUID ? crypto.randomUUID() : String(Date.now()),
        title: 'محادثة جديدة',
        updatedAt: Date.now(),
        messages,
    }
}

function migrateSessions() {
    try {
        const saved = localStorage.getItem('academic-assistant-sessions')
        if (saved) {
            const sessions = JSON.parse(saved)
            if (Array.isArray(sessions) && sessions.length > 0) return sessions
        }

        const legacy = JSON.parse(localStorage.getItem('academic-assistant-chat') || 'null')
        if (Array.isArray(legacy) && legacy.length > 0) {
            const migrated = legacy.map((message) => {
                if (message.role !== 'assistant') return message
                if (message.answer === 'مرحبًا بك. اسألني عن معلومات المستندات الأكاديمية المتاحة، وسأساعدك بالإجابة العربية.') {
                    return { ...message, answer: starterMessage.answer }
                }
                if (message.answer === 'أهلاً بك. كيف يمكنني مساعدتك أكاديميًا؟') {
                    return { ...message, answer: 'أهلاً، كيف يمكنني مساعدتك؟' }
                }
                if (message.answer === 'عذراً، لم أجد معلومات كافية للإجابة عن هذا السؤال في المستندات المتاحة.') {
                    return { ...message, answer: 'عذراً، لا أملك معلومات كافية للإجابة عن هذا السؤال.' }
                }
                return message
            })
            return [createSession(migrated)]
        }
    } catch {
        // The stored format may be stale or malformed.
    }
    return [createSession()]
}

export default function App() {
    const [sessions, setSessions] = useState(migrateSessions)
    const [activeId, setActiveId] = useState(() => sessions[0].id)
    const [question, setQuestion] = useState('')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')
    const [sidebarOpen, setSidebarOpen] = useState(false)
    const endRef = useRef(null)

    const activeSession = sessions.find((session) => session.id === activeId) || sessions[0]
    const messages = activeSession?.messages || [starterMessage]

    useEffect(() => {
        localStorage.setItem('academic-assistant-sessions', JSON.stringify(sessions))
        endRef.current?.scrollIntoView({ behavior: 'smooth' })
    }, [sessions, loading])

    async function submit(event) {
        event.preventDefault()
        const text = question.trim()
        if (!text || loading) return
        setQuestion('')
        setError('')
        setSessions((current) => current.map((session) => {
            if (session.id !== activeId) return session
            const title = session.messages.some((message) => message.role === 'student')
                ? session.title
                : text.slice(0, 42)
            return { ...session, title, updatedAt: Date.now(), messages: [...session.messages, { role: 'student', answer: text }] }
        }))
        setLoading(true)
        const history = activeSession.messages
            .filter((message) => message.role === 'student' || message.role === 'assistant')
            .slice(-12)
            .map((message) => ({
                role: message.role === 'student' ? 'user' : 'assistant',
                content: message.answer,
            }))

        try {
            const result = await sendQuestion(text, history)
            setSessions((current) => current.map((session) => (
                session.id === activeId
                    ? { ...session, updatedAt: Date.now(), messages: [...session.messages, { role: 'assistant', ...result }] }
                    : session
            )))
        } catch (requestError) {
            setError(requestError.message)
        } finally {
            setLoading(false)
        }
    }

    function newChat() {
        const session = createSession()
        setSessions((current) => [session, ...current])
        setActiveId(session.id)
        setQuestion('')
        setError('')
    }

    function deleteChat(sessionId) {
        setSessions((current) => {
            const remaining = current.filter((session) => session.id !== sessionId)
            if (remaining.length === 0) {
                const replacement = createSession()
                setActiveId(replacement.id)
                return [replacement]
            }
            if (sessionId === activeId) setActiveId(remaining[0].id)
            return remaining
        })
    }

    return (
        <main className="chat-shell" dir="rtl">
            <aside className={`chat-sidebar ${sidebarOpen ? 'open' : ''}`}>
                <button className="new-chat" type="button" onClick={() => { newChat(); setSidebarOpen(false) }}>محادثة جديدة</button>
                <div className="history-heading">المحادثات السابقة</div>
                <nav className="chat-history" aria-label="المحادثات السابقة">
                    {[...sessions].sort((a, b) => b.updatedAt - a.updatedAt).map((session) => (
                        <div className={`history-row ${session.id === activeId ? 'active' : ''}`} key={session.id}>
                            <button className="history-title" type="button" onClick={() => { setActiveId(session.id); setSidebarOpen(false) }}>
                                {session.title}
                            </button>
                            <button className="delete-chat" type="button" aria-label="حذف المحادثة" onClick={() => deleteChat(session.id)}>حذف</button>
                        </div>
                    ))}
                </nav>
            </aside>

            <section className="chat-main">
                <header className="chat-header">
                    <button className="sidebar-toggle" type="button" aria-label="فتح المحادثات السابقة" aria-expanded={sidebarOpen} onClick={() => setSidebarOpen((open) => !open)}>المحادثات</button>
                    <h1>المساعد الأكاديمي</h1>
                </header>

                <section className="conversation" aria-live="polite" aria-label="المحادثة">
                    {messages.map((message, index) => (
                        <article className={`message ${message.role}`} key={`${message.role}-${index}`}>
                            <div className="message-meta">{message.role === 'student' ? 'أنت' : 'المساعد'}</div>
                            <p>{message.answer}</p>
                        </article>
                    ))}
                    {loading && (
                        <article className="message assistant loading-message">
                            <div className="message-meta">المساعد</div>
                            <div className="typing" aria-label="جارٍ إعداد الإجابة"><span /><span /><span /></div>
                        </article>
                    )}
                    {error && <div className="error-message" role="alert">{error}</div>}
                    <div ref={endRef} />
                </section>

                <form className="composer" onSubmit={submit}>
                    <label htmlFor="question">سؤالك</label>
                    <div className="composer-row">
                        <input
                            id="question"
                            value={question}
                            onChange={(event) => setQuestion(event.target.value)}
                            placeholder="اكتب سؤالك هنا..."
                            maxLength={2000}
                            disabled={loading}
                        />
                        <button type="submit" disabled={loading || !question.trim()}>
                            إرسال
                        </button>
                    </div>
                </form>
            </section>
        </main>
    )
}
