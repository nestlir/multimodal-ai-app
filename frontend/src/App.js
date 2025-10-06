import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import './App.css';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:3000/api';

function App() {
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [selectedImage, setSelectedImage] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [aiProvider, setAiProvider] = useState('openai');
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Initialize session
    const initSession = () => {
      const id = localStorage.getItem('sessionId') || generateSessionId();
      setSessionId(id);
      localStorage.setItem('sessionId', id);
      loadHistory(id);
    };
    initSession();
  }, []);

  const generateSessionId = () => {
    return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
  };

  const loadHistory = async (sessionId) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/text/history/${sessionId}`);
      if (response.data.messages) {
        setMessages(response.data.messages);
      }
    } catch (error) {
      console.error('Error loading history:', error);
    }
  };

  const sendTextMessage = async () => {
    if (!inputText.trim() || isLoading) return;

    const userMessage = {
      role: 'user',
      content: inputText,
      timestamp: new Date().toISOString(),
      type: 'text'
    };

    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    setIsLoading(true);

    try {
      // Send to text service
      await axios.post(`${API_BASE_URL}/text/process`, {
        text: inputText,
        user_id: 'user123',
        session_id: sessionId
      });

      // Prepare messages for AI
      const aiMessages = [...messages, userMessage].map(m => ({
        role: m.role,
        content: m.content
      }));

      // Process with AI
      const aiResponse = await axios.post(`${API_BASE_URL}/ai/process`, {
        messages: aiMessages,
        provider: aiProvider,
        modality: 'text'
      });

      const assistantMessage = {
        role: 'assistant',
        content: aiResponse.data.response,
        timestamp: new Date().toISOString(),
        type: 'text',
        provider: aiProvider
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString(),
        type: 'error'
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };

      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        await processAudio(audioBlob);
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
    } catch (error) {
      console.error('Error starting recording:', error);
      alert('Error accessing microphone. Please check permissions.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
    }
  };

  const processAudio = async (audioBlob) => {
    try {
      const reader = new FileReader();
      reader.readAsDataURL(audioBlob);
      reader.onloadend = async () => {
        const base64Audio = reader.result.split(',')[1];
        
        const response = await axios.post(`${API_BASE_URL}/voice/speech-to-text`, {
          audio: base64Audio
        });

        if (response.data.text) {
          setInputText(response.data.text);
        }
      };
    } catch (error) {
      console.error('Error processing audio:', error);
      alert('Error converting speech to text.');
    }
  };

  const handleImageUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    // Check file size (max 5MB)
    if (file.size > 5 * 1024 * 1024) {
      alert('Image size too large. Please select an image under 5MB.');
      return;
    }

    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onloadend = async () => {
      const base64Image = reader.result.split(',')[1];
      setSelectedImage(reader.result);

      try {
        const response = await axios.post(`${API_BASE_URL}/image/analyze`, {
          image: base64Image
        });

        const imageMessage = {
          role: 'user',
          content: `[Image] ${response.data.caption}`,
          image: reader.result,
          timestamp: new Date().toISOString(),
          type: 'image'
        };

        setMessages(prev => [...prev, imageMessage]);

        // Also send to AI for further processing
        const aiResponse = await axios.post(`${API_BASE_URL}/ai/process`, {
          messages: [...messages, { role: 'user', content: `Describe this image: ${response.data.caption}` }],
          provider: aiProvider,
          modality: 'multimodal'
        });

        const assistantMessage = {
          role: 'assistant',
          content: aiResponse.data.response,
          timestamp: new Date().toISOString(),
          type: 'text',
          provider: aiProvider
        };

        setMessages(prev => [...prev, assistantMessage]);

      } catch (error) {
        console.error('Error analyzing image:', error);
        alert('Error analyzing image. Please try again.');
      }
    };
  };

  const clearConversation = () => {
    setMessages([]);
    const newSessionId = generateSessionId();
    setSessionId(newSessionId);
    localStorage.setItem('sessionId', newSessionId);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Multimodal AI Assistant</h1>
        <div className="header-controls">
          <select 
            value={aiProvider} 
            onChange={(e) => setAiProvider(e.target.value)}
            className="provider-select"
          >
            <option value="openai">OpenAI</option>
            <option value="anthropic">Anthropic</option>
          </select>
          <button onClick={clearConversation} className="clear-button">
            Clear Chat
          </button>
        </div>
      </header>
      
      <div className="chat-container">
        <div className="messages-list">
          {messages.length === 0 ? (
            <div className="welcome-message">
              <h2>Welcome to Multimodal AI Assistant!</h2>
              <p>You can:</p>
              <ul>
                <li>💬 Type messages</li>
                <li>🎤 Record voice messages</li>
                <li>📷 Upload images for analysis</li>
              </ul>
            </div>
          ) : (
            messages.map((message, index) => (
              <div key={index} className={`message ${message.role}`}>
                <div className="message-header">
                  <span className="message-role">
                    {message.role === 'user' ? 'You' : 'Assistant'}
                  </span>
                  {message.provider && (
                    <span className="message-provider">({message.provider})</span>
                  )}
                  <span className="timestamp">
                    {new Date(message.timestamp).toLocaleTimeString()}
                  </span>
                </div>
                <div className="message-content">
                  {message.image && (
                    <div className="image-container">
                      <img src={message.image} alt="Uploaded" className="message-image" />
                    </div>
                  )}
                  <p>{message.content}</p>
                </div>
              </div>
            ))
          )}
          {isLoading && (
            <div className="message assistant">
              <div className="message-content">
                <div className="typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
        
        <div className="input-container">
          <input
            type="text"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && sendTextMessage()}
            placeholder="Type a message or use voice/image input..."
            className="text-input"
            disabled={isLoading}
          />
          
          <div className="input-buttons">
            <button
              onClick={isRecording ? stopRecording : startRecording}
              className={`control-button voice-button ${isRecording ? 'recording' : ''}`}
              disabled={isLoading}
              title={isRecording ? 'Stop Recording' : 'Start Recording'}
            >
              {isRecording ? '🔴' : '🎤'}
            </button>
            
            <input
              type="file"
              accept="image/*"
              onChange={handleImageUpload}
              id="image-upload"
              style={{ display: 'none' }}
              disabled={isLoading}
            />
            <label 
              htmlFor="image-upload" 
              className="control-button image-button"
              title="Upload Image"
            >
              📷
            </label>
            
            <button 
              onClick={sendTextMessage} 
              className="control-button send-button"
              disabled={isLoading || !inputText.trim()}
              title="Send Message"
            >
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;