import React, { useState, useRef, useEffect } from 'react';
import { runQuery } from './api';
import { Send, Bot, User, Database, ChevronDown, ChevronUp } from 'lucide-react';

export default function ChatPanel({ onNodesTargeted }) {
  const [messages, setMessages] = useState([
    { role: 'assistant', text: 'Hello! I am your Supply Chain AI. Ask me anything about orders, deliveries, or invoices.' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userText = input.trim();
    const newMessages = [...messages, { role: 'user', text: userText }];
    setMessages(newMessages);
    setInput('');
    setLoading(true);

    try {
      const history = messages.filter(m => m.role !== 'system').map(m => ({ role: m.role, content: m.text }));
      const response = await runQuery(userText, history);
      
      setMessages([...newMessages, { 
        role: 'assistant', 
        text: response.answer,
        sql: response.sql,
        nodes: response.nodes
      }]);
      
      if (response.nodes && response.nodes.length > 0) {
        onNodesTargeted(response.nodes);
      } else {
        onNodesTargeted([]);
      }
      
    } catch (err) {
      setMessages([...newMessages, { role: 'assistant', text: 'System Error: Could not reach the API.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full w-full bg-slate-900/60 backdrop-blur-xl border border-slate-700/50 shadow-2xl rounded-2xl overflow-hidden">
      <div className="p-4 border-b border-slate-700/50 bg-slate-800/50 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Bot className="text-blue-400" size={20} />
          <h2 className="font-semibold text-slate-100">AI Assistant</h2>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-6">
        {messages.map((msg, idx) => (
          <ChatMessage key={idx} message={msg} />
        ))}
        {loading && (
          <div className="flex gap-3 text-slate-400">
            <div className="w-8 h-8 rounded-full bg-slate-800 flex items-center justify-center shrink-0">
              <Bot size={16} />
            </div>
            <div className="bg-slate-800 rounded-2xl rounded-tl-sm px-4 py-3 flex items-center gap-1">
              <span className="w-1.5 h-1.5 bg-slate-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
              <span className="w-1.5 h-1.5 bg-slate-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
              <span className="w-1.5 h-1.5 bg-slate-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      <div className="p-4 bg-slate-800/50 border-t border-slate-700/50">
        <form onSubmit={handleSubmit} className="relative flex items-center shadow-sm">
          <input
            type="text"
            className="w-full bg-slate-950/70 border border-slate-600 rounded-full py-3 pl-4 pr-12 text-sm text-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-slate-900 transition-all placeholder:text-slate-500"
            placeholder="Search orders, invoices..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={loading}
          />
          <button 
            type="submit" 
            disabled={loading || !input.trim()}
            className="absolute right-2 p-2 bg-blue-600 hover:bg-blue-500 text-white rounded-full transition-colors disabled:opacity-50 disabled:hover:bg-blue-600 flex items-center justify-center cursor-pointer disabled:cursor-auto"
          >
            <Send size={16} />
          </button>
        </form>
      </div>
    </div>
  );
}

function ChatMessage({ message }) {
  const isUser = message.role === 'user';
  const [showSql, setShowSql] = useState(false);

  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
      <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${isUser ? 'bg-blue-600' : 'bg-slate-800 border border-slate-700'}`}>
        {isUser ? <User size={16} className="text-white" /> : <Bot size={16} className="text-blue-400" />}
      </div>
      <div className={`flex flex-col w-full max-w-[85%] ${isUser ? 'items-end' : 'items-start'}`}>
        <div className={`px-4 py-3 rounded-2xl text-sm leading-relaxed whitespace-pre-wrap ${
          isUser 
            ? 'bg-blue-600 text-white rounded-tr-sm shadow-md' 
            : 'bg-slate-800/80 text-slate-200 rounded-tl-sm border border-slate-700/50 shadow-md'
        }`}>
          {message.text}
        </div>
        
        {message.sql && (
          <div className="mt-2 w-full">
            <button 
              onClick={() => setShowSql(!showSql)}
              className="flex items-center gap-1 text-[11px] text-slate-400 hover:text-slate-200 transition-colors mb-1 uppercase font-medium tracking-wide"
            >
              <Database size={12} />
              {showSql ? 'Hide SQL' : 'View Generated SQL'}
              {showSql ? <ChevronUp size={12}/> : <ChevronDown size={12} />}
            </button>
            {showSql && (
              <pre className="text-[11px] font-mono bg-slate-950 p-3 rounded-lg border border-slate-800 overflow-x-auto text-blue-300 shadow-inner">
                {message.sql}
              </pre>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
