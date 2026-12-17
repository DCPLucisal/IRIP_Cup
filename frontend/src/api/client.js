import axios from 'axios';

const HOST_URL = 'http://127.0.0.1:8000';
const API_URL = HOST_URL + '/api';

const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json'
  }
});

export default {
  getUsers() {
    return apiClient.get('/users');
  },
  getUserInvites(userId) {
    return apiClient.get('/users/' + userId + '/invites');
  },
  respondToInvite(inviteId, accept) {
    return apiClient.post('/invites/' + inviteId + '/respond', { accept });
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
    return apiClient.get('/events/' + eventId);
  },
  createEvent(eventData) {
    return apiClient.post('/events', eventData);
  },
  updateEvent(eventId, eventData) {
    return apiClient.patch('/events/' + eventId, eventData);
  },


  getUserRegistrations(userId) {
    return apiClient.get('/users/' + userId + '/registrations');
  },
  getUserCertificates(userId) {
    return apiClient.get('/users/' + userId + '/certificates');
  },
  getEventParticipants(eventId) {
    return apiClient.get('/events/' + eventId + '/participants');
  },
  registerToEvent(payload) {
    return apiClient.post('/registrations', payload);
  },
  updateSubmissions(regId, submissionsJson) {
    return apiClient.patch('/registrations/' + regId + '/submissions', {
      submissions_json: submissionsJson
    });
  },
  updateStage(regId, stageData) {
    return apiClient.patch('/registrations/' + regId + '/stage', stageData);
  },

  issueCertificates(eventId, { template_blocks, participants, bgFile = null, csvFile = null }) {
    const formData = new FormData();
    formData.append('blocks_json', JSON.stringify(template_blocks || []));
    formData.append('participants_json', JSON.stringify(participants || []));
    if (bgFile) formData.append('bg_file', bgFile);
    if (csvFile) formData.append('csv_table', csvFile);

    return apiClient.post('/events/' + eventId + '/issue-certificates', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  },

  getActiveBanners(userId, userGroup = null) {
    return apiClient.get('/banners', { params: { user_id: userId, user_group: userGroup } });
  },
  dismissBanner(userId, eventId) {
    return apiClient.post('/banners/dismiss', {
      user_id: Number(userId),
      event_id: Number(eventId)
    });
  },


  parseExternalUrl(url) {
    return apiClient.post('/ai/parse-url', { url });
  },
  scrapeEvents(source = 'all') {
    return apiClient.post('/ai/scrape/' + source);
  },
  generateEventBlock(keywords) {
    return apiClient.post('/ai/generate-template', { keywords });
  },

  getExportCsvUrl(eventId) {
    return API_URL + '/events/' + eventId + '/export-csv';
  },
  getCertificateFullUrl(relativePath) {
    return relativePath ? HOST_URL + relativePath : null;
  }
};
