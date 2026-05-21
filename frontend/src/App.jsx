import { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { Mic, Send, AlertTriangle, Key, Activity, MessageSquare } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const API_URL = 'http://localhost:8001';

function App() {
  const [activeTab, setActiveTab] = useState('chat');
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [nvidiaToken, setNvidiaToken] = useState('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');
  const [isRecording, setIsRecording] = useState(false);
  const [loading, setLoading] = useState(false);
  
  const [hitlModal, setHitlModal] = useState({ open: false, threadId: '', message: '' });
  const [costStats, setCostStats] = useState({ total_cost: 0, warning: false, threshold: 0.01 });
  
  const mediaRecorder = useRef(null);
  const audioChunks = useRef([]);

  useEffect(() => {
    if (activeTab === 'dashboard') {
      fetchCost();
    }
  }, [activeTab]);

  const fetchCost = async () => {
    try {
      const res = await axios.get(`${API_URL}/api/cost`);
      setCostStats(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSendText = async () => {
    if (!input.trim()) return;
    const userMsg = input;
    setInput('');
    setMessages(prev => [...prev, { role: 'user', text: userMsg }]);
    setLoading(true);

    const formData = new FormData();
    formData.append('text', userMsg);
    formData.append('nvidia_token', nvidiaToken);

    try {
      const res = await axios.post(`${API_URL}/api/chat`, formData);
      handleResponse(res.data);
    } catch (err) {
      setMessages(prev => [...prev, { role: 'system', text: `Error: ${err.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  const handleResponse = (data) => {
    if (data.status === 'interrupted') {
      setHitlModal({ open: true, threadId: data.thread_id, message: data.message });
    } else {
      setMessages(prev => [...prev, { role: 'assistant', text: data.response, transcription: data.transcription }]);
    }
  };

  const handleResume = async () => {
    setHitlModal({ open: false, threadId: '', message: '' });
    setLoading(true);
    try {
      const res = await axios.post(`${API_URL}/api/resume`, {
        thread_id: hitlModal.threadId,
        nvidia_token: nvidiaToken
      });
      handleResponse(res.data);
    } catch (err) {
      setMessages(prev => [...prev, { role: 'system', text: `Error: ${err.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorder.current = new MediaRecorder(stream);
      audioChunks.current = [];

      mediaRecorder.current.ondataavailable = (e) => {
        if (e.data.size > 0) audioChunks.current.push(e.data);
      };

      mediaRecorder.current.onstop = async () => {
        const audioBlob = new Blob(audioChunks.current, { type: 'audio/webm' });
        
        setMessages(prev => [...prev, { role: 'user', text: '(Audio Message)' }]);
        setLoading(true);

        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.webm');
        formData.append('nvidia_token', nvidiaToken);
        if (input.trim()) formData.append('text', input);

        try {
          const res = await axios.post(`${API_URL}/api/chat`, formData);
          handleResponse(res.data);
        } catch (err) {
          setMessages(prev => [...prev, { role: 'system', text: `Error: ${err.message}` }]);
        } finally {
          setLoading(false);
        }
      };

      mediaRecorder.current.start();
      setIsRecording(true);
    } catch (err) {
      console.error('Error accessing microphone', err);
    }
  };

  const stopRecording = () => {
    if (mediaRecorder.current) {
      mediaRecorder.current.stop();
      mediaRecorder.current.stream.getTracks().forEach(track => track.stop());
      setIsRecording(false);
    }
  };

  return (
    <div className="min-h-screen p-6">
      <div className="max-w-4xl mx-auto space-y-6">
        {/* Header */}
        <header className="glass p-6 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gradient">Multilingual AI</h1>
            <p className="text-textMuted mt-1">LangGraph orchestration with HITL</p>
          </div>
          <div className="flex gap-4">
            <button 
              onClick={() => setActiveTab('chat')} 
              className={`flex items-center gap-2 px-4 py-2 rounded-xl transition-all ${activeTab === 'chat' ? 'bg-primary text-white shadow-lg shadow-primary/20' : 'glass-button'}`}
            >
              <MessageSquare size={18} /> Chat
            </button>
            <button 
              onClick={() => setActiveTab('dashboard')} 
              className={`flex items-center gap-2 px-4 py-2 rounded-xl transition-all ${activeTab === 'dashboard' ? 'bg-primary text-white shadow-lg shadow-primary/20' : 'glass-button'}`}
            >
              <Activity size={18} /> Dashboard
            </button>
          </div>
        </header>

        {/* Configuration Bar */}
        <div className="glass-panel p-4 flex gap-4 items-center animate-fade-in">
          <Key className="text-primary" size={20} />
          <input 
            type="password"
            value={nvidiaToken}
            onChange={(e) => setNvidiaToken(e.target.value)}
            className="flex-1 bg-black/20 border border-white/10 rounded-lg px-4 py-2 text-sm focus:outline-none focus:border-primary/50"
            placeholder="NVIDIA NIM API Key"
          />
        </div>

        {/* Content Area */}
        <AnimatePresence mode="wait">
          {activeTab === 'chat' && (
            <motion.div 
              key="chat"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="glass p-6 min-h-[500px] flex flex-col"
            >
              <div className="flex-1 overflow-y-auto space-y-4 mb-4 pr-2">
                {messages.length === 0 && (
                  <div className="h-full flex items-center justify-center text-textMuted">
                    Start a conversation by typing a greeting (e.g. hello, hola, नमस्ते)
                  </div>
                )}
                {messages.map((m, i) => (
                  <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-[80%] rounded-2xl px-5 py-3 ${m.role === 'user' ? 'bg-primary text-white' : m.role === 'system' ? 'bg-error/20 border border-error/50 text-red-200' : 'bg-surface border border-white/5'}`}>
                      {m.transcription && <div className="text-xs text-white/50 mb-1 border-b border-white/10 pb-1 flex justify-between">
                        <span>Audio Detected</span>
                        <span>"{m.transcription}"</span>
                      </div>}
                      <p>{m.text}</p>
                    </div>
                  </div>
                ))}
                {loading && (
                  <div className="flex justify-start">
                    <div className="bg-surface border border-white/5 rounded-2xl px-5 py-3 flex gap-2">
                      <div className="w-2 h-2 rounded-full bg-primary animate-bounce" />
                      <div className="w-2 h-2 rounded-full bg-primary animate-bounce delay-100" />
                      <div className="w-2 h-2 rounded-full bg-primary animate-bounce delay-200" />
                    </div>
                  </div>
                )}
              </div>

              <div className="flex gap-2">
                <input 
                  type="text" 
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={e => e.key === 'Enter' && handleSendText()}
                  placeholder="Type a message..."
                  className="flex-1 bg-black/20 border border-white/10 rounded-xl px-5 py-3 focus:outline-none focus:border-primary/50 transition-colors"
                />
                <button 
                  onClick={isRecording ? stopRecording : startRecording}
                  className={`p-3 rounded-xl transition-all ${isRecording ? 'bg-error text-white animate-pulse' : 'glass-button text-primary hover:text-white'}`}
                >
                  <Mic size={24} />
                </button>
                <button 
                  onClick={handleSendText}
                  className="p-3 bg-primary hover:bg-indigo-500 text-white rounded-xl transition-colors shadow-lg shadow-primary/20"
                >
                  <Send size={24} />
                </button>
              </div>
            </motion.div>
          )}

          {activeTab === 'dashboard' && (
            <motion.div 
              key="dashboard"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="glass p-6"
            >
              <h2 className="text-2xl font-bold mb-6">Token & Cost Dashboard</h2>
              <div className="grid grid-cols-2 gap-6">
                <div className="bg-surface/50 border border-white/5 rounded-2xl p-6 relative overflow-hidden">
                  <div className="absolute top-0 right-0 p-4 opacity-10"><Activity size={100} /></div>
                  <h3 className="text-textMuted text-sm font-medium">Total Estimated Cost</h3>
                  <p className="text-5xl font-bold mt-2 text-white">${costStats.total_cost?.toFixed(6) || "0.00"}</p>
                </div>
                
                <div className="bg-surface/50 border border-white/5 rounded-2xl p-6">
                  <h3 className="text-textMuted text-sm font-medium">Total Tokens Used</h3>
                  <p className="text-3xl font-bold mt-2 text-white">{costStats.total_tokens || 0}</p>
                </div>

                <div className="bg-surface/50 border border-white/5 rounded-2xl p-6">
                  <h3 className="text-textMuted text-sm font-medium">Total Requests</h3>
                  <p className="text-3xl font-bold mt-2 text-white">{costStats.total_requests || 0}</p>
                </div>

                <div className="bg-surface/50 border border-white/5 rounded-2xl p-6">
                  <h3 className="text-textMuted text-sm font-medium">Average Latency</h3>
                  <p className="text-3xl font-bold mt-2 text-white">{costStats.avg_latency_ms?.toFixed(0) || 0} ms</p>
                </div>
                
                {costStats.warning && (
                  <div className="col-span-2 bg-error/20 border border-error/50 rounded-2xl p-6 flex items-center gap-4 text-red-200">
                    <AlertTriangle size={32} className="text-error" />
                    <div>
                      <h3 className="font-bold text-lg text-error">Cost Warning Limit Exceeded</h3>
                      <p>The total cost has exceeded the threshold of ${costStats.threshold.toFixed(2)}</p>
                    </div>
                  </div>
                )}
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* HITL Modal */}
        <AnimatePresence>
          {hitlModal.open && (
            <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
              <motion.div 
                initial={{ scale: 0.9, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0.9, opacity: 0 }}
                className="bg-surface border border-white/10 p-6 rounded-2xl max-w-md w-full shadow-2xl"
              >
                <div className="flex items-center gap-3 mb-4 text-error">
                  <AlertTriangle size={28} />
                  <h2 className="text-xl font-bold">Action Required</h2>
                </div>
                <p className="text-textMuted mb-4">{hitlModal.message}</p>
                
                <div className="mb-6">
                  <label className="block text-sm text-textMuted mb-2">Update API Key to retry:</label>
                  <input 
                    type="password"
                    value={nvidiaToken}
                    onChange={(e) => setNvidiaToken(e.target.value)}
                    className="w-full bg-black/20 border border-white/10 rounded-lg px-4 py-2 text-sm focus:outline-none focus:border-primary/50"
                  />
                </div>

                <div className="flex justify-end gap-3">
                  <button onClick={() => setHitlModal({ open: false, threadId: '', message: '' })} className="px-4 py-2 glass-button rounded-xl">Cancel</button>
                  <button onClick={handleResume} className="px-4 py-2 bg-primary hover:bg-indigo-500 text-white rounded-xl shadow-lg shadow-primary/20">Resume Graph</button>
                </div>
              </motion.div>
            </div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}

export default App;
