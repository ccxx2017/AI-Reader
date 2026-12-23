import api from './api';

export const chatService = {
  sendMessage(payload) {
    return api.post('/chat', payload, {
      headers: {
        'Content-Type': 'application/json'
      }
    });
  },

  getHealth() {
    return api.get('/health');
  }
};

export default chatService;
