import React, { useState } from 'react';
import axios from 'axios';

const ChatInterface = ({ sessionId }) => {
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState([
    { role: 'ai', content: 'Hello! I have analyzed your document. What would you like to know?' }
  ]);
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!query.trim()) return;

    // Instantly show user message
    const newMessages = [...messages, { role: 'user', content: query }];
    setMessages(newMessages);
    setQuery('');
    setLoading(true);

    try {
      const response = await axios.post('http://localhost:8000/api/chat', {
        query: query,
        session_id: sessionId || 'default_session'
      });

      // Show AI response
      setMessages([...newMessages, { role: 'ai', content: response.data.answer }]);
    } catch (err) {
      console.error(err);
      setMessages([...newMessages, { role: 'ai', content: "Error connecting to memory base." }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-card">
      <div className="report-header">
        💬 Chat with Document
      </div>
      
      <div className="chat-history">
        {messages.map((msg, index) => (
          <div key={index} className={`message-row ${msg.role}`}>
            <div className={`message-bubble ${msg.role}`}>
              {msg.content}
            </div>
          </div>
        ))}
        {loading && (
          <div className="message-row ai">
            <div className="message-bubble ai typing">Thinking...</div>
          </div>
        )}
      </div>

      <div className="chat-input-area">
        <input
          type="text"
          className="prompt-input"
          placeholder="Ask about target audience, tone, etc..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
          disabled={loading}
        />
        <button className="send-btn" onClick={handleSend} disabled={loading || !query.trim()}>
          Send
        </button>
      </div>
    </div>
  );
};

export default ChatInterface;