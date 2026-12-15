//Файл для работы с fastapi, чтобы вся связь с frontend была здесь

import axios from 'axios';

const apiClient = axios.create({
  baseURL: 'http://127.0.0',
  headers: {
    'Content-Type': 'application/json'
  }
});

export default {
  getUsers() {
    return apiClient.get('/users');
  },
  getUserInvites(userId) {
    return apiClient.get(`/users/${userId}/invites`);
  },
  respondToInvite(inviteId, accept) {
    return apiClient.post(`/invites/${inviteId}/respond`, { accept });
  },

  getTemplates(templateType = null) {
    return apiClient.get('/templates', { params: { template_type: templateType } });
  },
  createTemplate(templateData) {
    return apiClient.post('/templates', templateData);
  },

  getEvents(params = {}) {
    return apiClient.get('/events', { params });
  },
  getEventById(eventId) {
    return apiClient.get(`/events/${eventId}`);
  },
  createEvent(eventData) {
    return apiClient.post('/events', eventData);
  },

  getUserRegistrations(userId) {
    return apiClient.get(`/users/${userId}/registrations`);
  },
  getEventParticipants(eventId) {
    return apiClient.get(`/events/${eventId}/participants`);
  },
  registerToEvent(payload) {
    return apiClient.post('/registrations', payload);
  },
  updateSubmissions(regId, submissionsJson) {
    return apiClient.patch(`/registrations/${regId}/submissions`, {
      submissions_json: submissionsJson
    });
  },
  updateStage(regId, stageData) {
    return apiClient.patch(`/registrations/${regId}/stage`, stageData);
  },
  getExportCsvUrl(eventId) {
    return `http://127.0.0{eventId}/export-csv`;
  },

  getActiveBanners(userId, userGroup = null) {
    return apiClient.get('/banners', { params: { user_id: userId, user_group: userGroup } });
  },
  dismissBanner(userId, eventId) {
    return apiClient.post('/banners/dismiss', { user_id: userId, event_id: eventId });
  },

  parseExternalUrl(url) {
    return apiClient.post('/ai/parse-url', { url });
  },
  generateEventBlock(keywords) {
    return apiClient.post('/ai/generate-template', { keywords });
  }
};
