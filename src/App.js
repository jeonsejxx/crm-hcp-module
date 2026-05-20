import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchInteractions, createInteraction, sendChatMessage, addChatMessage } from './store/interactionSlice';

function App() {
  const dispatch = useDispatch();
  const { items, chatMessages, loading } = useSelector((state) => state.interactions);
  const [formData, setFormData] = useState({
    hcp_name: '',
    hcp_specialty: '',
    hcp_hospital: '',
    interaction_type: 'meeting',
    summary: '',
    key_insights: '',
    next_steps: '',
    sentiment: 'neutral',
    products_discussed: []
  });
  const [chatInput, setChatInput] = useState('');
  const [productInput, setProductInput] = useState('');
  const [showAIFillAlert, setShowAIFillAlert] = useState(false);

  // Load interactions when page loads
  useEffect(() => {
    loadInteractions();
  }, []);

  const loadInteractions = async () => {
    console.log('🔄 Loading interactions...');
    const result = await dispatch(fetchInteractions());
    console.log('✅ Loaded:', result.payload?.length || 0, 'interactions');
  };

  // Auto-fill form with AI extracted data
  const autoFillForm = (extractedData) => {
    const updatedFormData = { ...formData };
    
    if (extractedData.hcp_name) updatedFormData.hcp_name = extractedData.hcp_name;
    if (extractedData.hcp_specialty) updatedFormData.hcp_specialty = extractedData.hcp_specialty;
    if (extractedData.hcp_hospital) updatedFormData.hcp_hospital = extractedData.hcp_hospital;
    if (extractedData.interaction_type) updatedFormData.interaction_type = extractedData.interaction_type;
    if (extractedData.summary) updatedFormData.summary = extractedData.summary;
    if (extractedData.key_insights) updatedFormData.key_insights = extractedData.key_insights;
    if (extractedData.next_steps) updatedFormData.next_steps = extractedData.next_steps;
    if (extractedData.sentiment) updatedFormData.sentiment = extractedData.sentiment;
    if (extractedData.products_discussed && extractedData.products_discussed.length > 0) {
      updatedFormData.products_discussed = extractedData.products_discussed;
    }
    
    setFormData(updatedFormData);
    setShowAIFillAlert(true);
    setTimeout(() => setShowAIFillAlert(false), 3000);
  };

  const handleFormSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.hcp_name.trim()) {
      alert('❌ Please enter HCP Name');
      return;
    }
    
    try {
      console.log('💾 Saving interaction:', formData);
      const result = await dispatch(createInteraction(formData)).unwrap();
      console.log('✅ Saved successfully:', result);
      
      alert('✅ Interaction logged successfully!');
      
      // Clear form
      setFormData({
        hcp_name: '',
        hcp_specialty: '',
        hcp_hospital: '',
        interaction_type: 'meeting',
        summary: '',
        key_insights: '',
        next_steps: '',
        sentiment: 'neutral',
        products_discussed: []
      });
      
      // Reload the list
      await loadInteractions();
      
    } catch (error) {
      console.error('❌ Error saving:', error);
      alert('❌ Error saving interaction. Check if backend is running.');
    }
  };

  const addProduct = () => {
    if (productInput.trim()) {
      setFormData({
        ...formData,
        products_discussed: [...formData.products_discussed, productInput.trim()]
      });
      setProductInput('');
    }
  };

  const removeProduct = (index) => {
    const newProducts = [...formData.products_discussed];
    newProducts.splice(index, 1);
    setFormData({ ...formData, products_discussed: newProducts });
  };

  const handleChatSend = async () => {
    if (!chatInput.trim()) return;
    
    const userMessage = { role: 'user', content: chatInput, timestamp: new Date().toISOString() };
    dispatch(addChatMessage(userMessage));
    
    try {
      const response = await dispatch(sendChatMessage({ 
        message: chatInput, 
        history: chatMessages 
      })).unwrap();
      
      const aiMessage = { 
        role: 'ai', 
        content: response.reply || 'Processing completed', 
        timestamp: new Date().toISOString(),
        extractedData: response.extracted_data
      };
      dispatch(addChatMessage(aiMessage));
      
      // Auto-fill the form with extracted data
      if (response.extracted_data && Object.keys(response.extracted_data).length > 0) {
        autoFillForm(response.extracted_data);
      }
      
    } catch (error) {
      console.error('Chat error:', error);
      dispatch(addChatMessage({ 
        role: 'ai', 
        content: '❌ Error processing your request. Make sure backend is running.', 
        timestamp: new Date().toISOString() 
      }));
    }
    
    setChatInput('');
  };

  return (
    <div style={{ fontFamily: 'Inter, sans-serif', maxWidth: '1400px', margin: '0 auto', padding: '20px' }}>
      <header style={{ marginBottom: '30px' }}>
        <h1 style={{ fontSize: '32px', fontWeight: '700', color: '#1a202c' }}>
          🏥 AI-First CRM - HCP Module
        </h1>
        <p style={{ color: '#4a5568' }}>Log and manage Healthcare Professional interactions with AI assistance</p>
      </header>

      {/* AI Auto-Fill Alert */}
      {showAIFillAlert && (
        <div style={{ 
          backgroundColor: '#10b981', 
          color: 'white', 
          padding: '12px 20px', 
          borderRadius: '8px', 
          marginBottom: '20px',
          textAlign: 'center',
          fontWeight: '600'
        }}>
          🤖 AI has auto-filled the form! Review and click "Log Interaction" to save.
        </div>
      )}

      {/* SPLIT SCREEN LAYOUT - Form on Left, Chat on Right */}
      <div style={{ display: 'flex', gap: '24px', marginBottom: '32px' }}>
        
        {/* LEFT SIDE: Structured Form */}
        <div style={{ flex: 1, backgroundColor: 'white', padding: '24px', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)', border: '1px solid #e2e8f0' }}>
          <h2 style={{ fontSize: '20px', fontWeight: '600', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            📝 Structured Form <span style={{ fontSize: '12px', backgroundColor: '#dbeafe', padding: '2px 8px', borderRadius: '20px', color: '#1e40af' }}>Manual Entry</span>
          </h2>
          
          <form onSubmit={handleFormSubmit}>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', marginBottom: '16px' }}>
              <div>
                <label style={{ display: 'block', fontWeight: '600', marginBottom: '6px', fontSize: '14px' }}>HCP Name *</label>
                <input
                  type="text"
                  required
                  value={formData.hcp_name}
                  onChange={(e) => setFormData({ ...formData, hcp_name: e.target.value })}
                  style={{ width: '100%', padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: '8px', fontSize: '14px' }}
                  placeholder="Dr. John Smith"
                />
              </div>
              <div>
                <label style={{ display: 'block', fontWeight: '600', marginBottom: '6px', fontSize: '14px' }}>Specialty</label>
                <input
                  type="text"
                  value={formData.hcp_specialty}
                  onChange={(e) => setFormData({ ...formData, hcp_specialty: e.target.value })}
                  style={{ width: '100%', padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: '8px', fontSize: '14px' }}
                  placeholder="Cardiology"
                />
              </div>
              <div>
                <label style={{ display: 'block', fontWeight: '600', marginBottom: '6px', fontSize: '14px' }}>Hospital</label>
                <input
                  type="text"
                  value={formData.hcp_hospital}
                  onChange={(e) => setFormData({ ...formData, hcp_hospital: e.target.value })}
                  style={{ width: '100%', padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: '8px', fontSize: '14px' }}
                  placeholder="City Hospital"
                />
              </div>
              <div>
                <label style={{ display: 'block', fontWeight: '600', marginBottom: '6px', fontSize: '14px' }}>Interaction Type</label>
                <select
                  value={formData.interaction_type}
                  onChange={(e) => setFormData({ ...formData, interaction_type: e.target.value })}
                  style={{ width: '100%', padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: '8px', fontSize: '14px' }}
                >
                  <option value="meeting">In-person Meeting</option>
                  <option value="call">Phone Call</option>
                  <option value="email">Email</option>
                  <option value="lunch">Lunch & Learn</option>
                  <option value="conference">Conference</option>
                </select>
              </div>
            </div>

            <div style={{ marginBottom: '16px' }}>
              <label style={{ display: 'block', fontWeight: '600', marginBottom: '6px', fontSize: '14px' }}>Summary</label>
              <textarea
                rows="2"
                value={formData.summary}
                onChange={(e) => setFormData({ ...formData, summary: e.target.value })}
                style={{ width: '100%', padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: '8px', fontSize: '14px' }}
                placeholder="What was discussed?"
              />
            </div>

            <div style={{ marginBottom: '16px' }}>
              <label style={{ display: 'block', fontWeight: '600', marginBottom: '6px', fontSize: '14px' }}>Key Insights</label>
              <textarea
                rows="2"
                value={formData.key_insights}
                onChange={(e) => setFormData({ ...formData, key_insights: e.target.value })}
                style={{ width: '100%', padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: '8px', fontSize: '14px' }}
                placeholder="Key takeaways"
              />
            </div>

            <div style={{ marginBottom: '16px' }}>
              <label style={{ display: 'block', fontWeight: '600', marginBottom: '6px', fontSize: '14px' }}>Next Steps</label>
              <textarea
                rows="2"
                value={formData.next_steps}
                onChange={(e) => setFormData({ ...formData, next_steps: e.target.value })}
                style={{ width: '100%', padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: '8px', fontSize: '14px' }}
                placeholder="Follow-up actions"
              />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', marginBottom: '16px' }}>
              <div>
                <label style={{ display: 'block', fontWeight: '600', marginBottom: '6px', fontSize: '14px' }}>Sentiment</label>
                <select
                  value={formData.sentiment}
                  onChange={(e) => setFormData({ ...formData, sentiment: e.target.value })}
                  style={{ width: '100%', padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: '8px', fontSize: '14px' }}
                >
                  <option value="positive">😊 Positive</option>
                  <option value="neutral">😐 Neutral</option>
                  <option value="negative">😞 Negative</option>
                </select>
              </div>
              <div>
                <label style={{ display: 'block', fontWeight: '600', marginBottom: '6px', fontSize: '14px' }}>Products Discussed</label>
                <div style={{ display: 'flex', gap: '8px' }}>
                  <input
                    type="text"
                    value={productInput}
                    onChange={(e) => setProductInput(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && addProduct()}
                    style={{ flex: 1, padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: '8px', fontSize: '14px' }}
                    placeholder="Add product"
                  />
                  <button type="button" onClick={addProduct} style={{ padding: '8px 16px', backgroundColor: '#f1f5f9', border: 'none', borderRadius: '8px', cursor: 'pointer' }}>Add</button>
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '8px' }}>
                  {formData.products_discussed.map((p, idx) => (
                    <span key={idx} style={{ backgroundColor: '#dbeafe', padding: '2px 10px', borderRadius: '16px', fontSize: '12px' }}>
                      {p} <button type="button" onClick={() => removeProduct(idx)} style={{ marginLeft: '6px', background: 'none', border: 'none', cursor: 'pointer' }}>✕</button>
                    </span>
                  ))}
                </div>
              </div>
            </div>

            <button type="submit" style={{ width: '100%', padding: '10px', backgroundColor: '#3b82f6', color: 'white', border: 'none', borderRadius: '8px', fontSize: '14px', fontWeight: '600', cursor: 'pointer' }}>
              📝 Log Interaction
            </button>
          </form>
        </div>

        {/* RIGHT SIDE: AI Chat Assistant */}
        <div style={{ flex: 1, backgroundColor: 'white', borderRadius: '12px', border: '1px solid #e2e8f0', display: 'flex', flexDirection: 'column', height: '600px' }}>
          <div style={{ padding: '16px', backgroundColor: '#f0fdf4', borderBottom: '1px solid #e2e8f0', borderRadius: '12px 12px 0 0' }}>
            <h2 style={{ fontSize: '20px', fontWeight: '600', display: 'flex', alignItems: 'center', gap: '8px' }}>
              💬 AI Chat Assistant <span style={{ fontSize: '12px', backgroundColor: '#dcfce7', padding: '2px 8px', borderRadius: '20px', color: '#166534' }}>Auto-fills Form</span>
            </h2>
            <p style={{ color: '#166534', fontSize: '12px', marginTop: '4px' }}>
              Describe your interaction in natural language - AI will extract and auto-fill the form!
            </p>
          </div>
          
          <div style={{ flex: 1, overflowY: 'auto', padding: '16px', backgroundColor: '#f9fafb' }}>
            {chatMessages.length === 0 ? (
              <div style={{ textAlign: 'center', color: '#6b7280', padding: '40px 20px' }}>
                <p>💬 Try this example:</p>
                <code style={{ backgroundColor: '#e5e7eb', padding: '8px', borderRadius: '4px', display: 'inline-block', marginTop: '10px', fontSize: '12px' }}>
                  "Met with Dr. Sarah Johnson, a cardiologist at Heart Hospital. Discussed HeartCare Plus. She was very positive and wants samples."
                </code>
              </div>
            ) : (
              chatMessages.map((msg, idx) => (
                <div key={idx} style={{ marginBottom: '12px', display: 'flex', justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start' }}>
                  <div style={{ maxWidth: '80%', padding: '10px 14px', borderRadius: '12px', backgroundColor: msg.role === 'user' ? '#3b82f6' : '#e5e7eb', color: msg.role === 'user' ? 'white' : '#1f2937', fontSize: '13px' }}>
                    <strong>{msg.role === 'user' ? 'You' : 'AI'}:</strong> {msg.content}
                  </div>
                </div>
              ))
            )}
          </div>
          
          <div style={{ padding: '16px', borderTop: '1px solid #e2e8f0', display: 'flex', gap: '12px' }}>
            <input
              type="text"
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleChatSend()}
              placeholder="Describe your HCP interaction..."
              style={{ flex: 1, padding: '10px 12px', border: '1px solid #cbd5e1', borderRadius: '8px', fontSize: '14px' }}
            />
            <button onClick={handleChatSend} style={{ padding: '10px 20px', backgroundColor: '#3b82f6', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontSize: '14px', fontWeight: '500' }}>
              Send
            </button>
          </div>
        </div>
      </div>

      {/* Recent Interactions - Full Width */}
      <div style={{ marginTop: '24px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
          <h2 style={{ fontSize: '20px', fontWeight: '600' }}>Recent Interactions</h2>
          <button onClick={loadInteractions} style={{ padding: '6px 12px', backgroundColor: '#e2e8f0', border: 'none', borderRadius: '6px', cursor: 'pointer', fontSize: '12px' }}>
            🔄 Refresh
          </button>
        </div>
        
        {loading ? (
          <p style={{ color: '#6b7280' }}>Loading...</p>
        ) : items.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '40px', backgroundColor: '#f9fafb', borderRadius: '8px' }}>
            <p style={{ color: '#6b7280' }}>No interactions logged yet.</p>
            <p style={{ color: '#9ca3af', fontSize: '14px', marginTop: '8px' }}>💡 Try the AI Chat Assistant on the right!</p>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {items.slice(0, 5).map((item) => (
              <div key={item.id} style={{ backgroundColor: 'white', padding: '14px', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                  <div>
                    <strong>{item.hcp_name}</strong>
                    {item.hcp_specialty && <span style={{ marginLeft: '8px', fontSize: '12px', color: '#6b7280' }}>({item.hcp_specialty})</span>}
                  </div>
                  <span style={{ fontSize: '12px', color: '#6b7280' }}>{new Date(item.interaction_date).toLocaleDateString()}</span>
                </div>
                {item.summary && <p style={{ fontSize: '13px', color: '#4a5568' }}>{item.summary.substring(0, 100)}...</p>}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;