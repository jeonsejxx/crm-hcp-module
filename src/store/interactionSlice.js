import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axios from 'axios';

const API_URL = 'http://localhost:8000/api';

// Fetch all interactions
export const fetchInteractions = createAsyncThunk(
  'interactions/fetch',
  async () => {
    const response = await axios.get(`${API_URL}/interactions`);
    return response.data;
  }
);

// Create new interaction
export const createInteraction = createAsyncThunk(
  'interactions/create',
  async (interactionData) => {
    const response = await axios.post(`${API_URL}/interactions`, interactionData);
    return response.data;
  }
);

// Update existing interaction
export const updateInteraction = createAsyncThunk(
  'interactions/update',
  async ({ id, data }) => {
    const response = await axios.put(`${API_URL}/interactions/${id}`, data);
    return response.data;
  }
);

// Delete interaction
export const deleteInteraction = createAsyncThunk(
  'interactions/delete',
  async (id) => {
    await axios.delete(`${API_URL}/interactions/${id}`);
    return id;
  }
);

// Send chat message to AI
export const sendChatMessage = createAsyncThunk(
  'chat/send',
  async ({ message, history }) => {
    const response = await axios.post(`${API_URL}/chat`, {
      message,
      conversation_history: history
    });
    return response.data;
  }
);

const interactionSlice = createSlice({
  name: 'interactions',
  initialState: {
    items: [],
    chatMessages: [],
    loading: false,
    selectedInteraction: null
  },
  reducers: {
    addChatMessage: (state, action) => {
      state.chatMessages.push(action.payload);
    },
    clearChat: (state) => {
      state.chatMessages = [];
    },
    selectInteraction: (state, action) => {
      state.selectedInteraction = action.payload;
    }
  },
  extraReducers: (builder) => {
    builder
      // Fetch interactions
      .addCase(fetchInteractions.pending, (state) => {
        state.loading = true;
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload;
      })
      .addCase(fetchInteractions.rejected, (state) => {
        state.loading = false;
      })
      
      // Create interaction
      .addCase(createInteraction.fulfilled, (state, action) => {
        // Add new item to the BEGINNING of the array
        state.items = [action.payload, ...state.items];
      })
      
      // Update interaction
      .addCase(updateInteraction.fulfilled, (state, action) => {
        const index = state.items.findIndex(i => i.id === action.payload.id);
        if (index !== -1) {
          state.items[index] = action.payload;
        }
      })
      
      // Delete interaction
      .addCase(deleteInteraction.fulfilled, (state, action) => {
        state.items = state.items.filter(item => item.id !== action.payload);
      });
  }
});

export const { addChatMessage, clearChat, selectInteraction } = interactionSlice.actions;
export default interactionSlice.reducer;