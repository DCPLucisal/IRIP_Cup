// Те же методы, что в src/api/client.js, но все запросы идут через плагин Moodle.
// Плагин знает, кто вошёл, проверяет права и сам обращается к серверу проекта.
import axios from 'axios'

import config from './config'

function call(method, path, { params = {}, data = undefined } = {}) {
  const isGet = method === 'GET'
  return axios({
    url: config.apiUrl,
    method: isGet ? 'get' : 'post',
    params: { ...params, path, ...(isGet ? {} : { method, sesskey: config.sesskey }) },
    data
  })
}

const fileUrl = (path) => config.apiUrl + '?path=' + encodeURIComponent(path)

export default {
  getUsers: (search = '') => call('GET', '/users', { params: search ? { search } : {} }),
  // Список групп в виде условных студентов: так его ждёт OrganizerWorkspaceLayout
  getGroups: () => call('GET', '/groups'),
  getUserInvites: (userId) => call('GET', '/users/' + userId + '/invites'),
  respondToInvite: (inviteId, accept) =>
    call('POST', '/invites/' + inviteId + '/respond', { data: { accept } }),

  getTemplates: (templateType = null) =>
    call('GET', '/templates', { params: templateType ? { template_type: templateType } : {} }),
  createTemplate: (data) => call('POST', '/templates', { data }),

  getEvents: (params = {}) => call('GET', '/events', { params }),
  getEventById: (eventId) => call('GET', '/events/' + eventId),
  createEvent: (data) => call('POST', '/events', { data }),
  updateEvent: (eventId, data) => call('PATCH', '/events/' + eventId, { data }),

  getUserRegistrations: (userId) => call('GET', '/users/' + userId + '/registrations'),
  getUserCertificates: (userId) => call('GET', '/users/' + userId + '/certificates'),
  getEventParticipants: (eventId) => call('GET', '/events/' + eventId + '/participants'),
  registerToEvent: (data) => call('POST', '/registrations', { data }),
  joinJury: (eventId) => call('POST', '/registrations', { data: { event_id: eventId, jury: true } }),
  updateSubmissions: (regId, submissionsJson) =>
    call('PATCH', '/registrations/' + regId + '/submissions', {
      data: { submissions_json: submissionsJson }
    }),
  updateStage: (regId, data) => call('PATCH', '/registrations/' + regId + '/stage', { data }),

  issueCertificates(eventId, { template_blocks, participants, bgFile = null, csvFile = null }) {
    const form = new FormData()
    form.append('blocks_json', JSON.stringify(template_blocks || []))
    form.append('participants_json', JSON.stringify(participants || []))
    if (bgFile) form.append('bg_file', bgFile)
    if (csvFile) form.append('csv_table', csvFile)
    return call('POST', '/events/' + eventId + '/issue-certificates', { data: form })
  },

  getActiveBanners: () => call('GET', '/banners'),
  dismissBanner: (userId, eventId) =>
    call('POST', '/banners/dismiss', { data: { event_id: eventId } }),

  parseExternalUrl: (url) => call('POST', '/ai/parse-url', { data: { url } }),
  scrapeEvents: (source = 'all') => call('POST', '/ai/scrape/' + source),
  generateEventBlock: (keywords) => call('POST', '/ai/generate-template', { data: { keywords } }),

  getExportCsvUrl: (eventId) => fileUrl('/events/' + eventId + '/export-csv'),
  // Плагин уже отдаёт полные адреса сертификатов
  getCertificateFullUrl: (url) => url || null
}
