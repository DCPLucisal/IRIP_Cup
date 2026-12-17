<!-- Шаблон для организаторов -->

<script setup>
import api from '../api/client'
import EventConstructor from '../templates/EventConstructor.vue'
import CertificatesIssuer from '../templates/CertificatesIssuer.vue'
import EventCard from '../templates/EventCard.vue'
import { ref, computed, watch, onMounted } from 'vue'

const props = defineProps({
  currentUser: {
    type: Object,
    required: true
  },
  allUsers: {
    type: Array,
    default: () => new Array()
  },
  initialEvent: {
    type: Object,
    default: null
  },
  readOnly: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['back'])


// Режимы: 'list' (список мероприятий) | 'create' (конструктор) | 'detail' (управление выбранным)
const mode = ref('list')
const detailTab = ref('participants') // 'participants' | 'certificates' | 'preview'

const events = ref([])
const loading = ref(false)
const selectedEvent = ref(null)
const participants = ref([])


// Дополнительные метаданные при публикации из конструктора
const eventMeta = ref({
  category: 'hackathon',
  deadline: '2026-12-30',
  stages_list: 'Регистрация,Отбор,Финал',
  target_groups: '',
  is_banner: true
})



const selectedGroups = ref([]) 
const groupSearch = ref('')
const showGroupDropdown = ref(false)

const availableGroups = computed(() => {
  const set = new Set()
  props.allUsers.forEach((u) => {
    if (u.role === 'student' && u.group_or_dept) {
      set.add(u.group_or_dept.trim())
    }
  })
  return Array.from(set).sort()
})

const filteredGroups = computed(() => {
  const q = groupSearch.value.trim().toLowerCase()
  if (!q) return availableGroups.value
  return availableGroups.value.filter((g) => g.toLowerCase().includes(q))
})

function toggleGroup(group) {
  const idx = selectedGroups.value.indexOf(group)
  if (idx >= 0) selectedGroups.value.splice(idx, 1)
  else selectedGroups.value.push(group)
}


async function loadEvents() {
  loading.value = true
  try {
    const res = await api.getEvents({ source_type: 'university', include_drafts: true })
    const all = res.data || []
    events.value = all.filter((e) => (e.source_type || 'university') === 'university')
  } catch (err) {
    console.error('Ошибка загрузки мероприятий:', err)
  } finally {
    loading.value = false
  }
}


const isEditing = ref(false)


function openEditConstructor() {
  if (!selectedEvent.value) return
  isEditing.value = true
  eventMeta.value.category = selectedEvent.value.category || 'hackathon'
  eventMeta.value.deadline = selectedEvent.value.deadline || ''
  eventMeta.value.is_banner = Boolean(selectedEvent.value.is_banner)
    ? selectedEvent.value.target_groups.filter((g) => g !== 'ALL')
    : []
  mode.value = 'create'
}


async function openEventDetail(ev) {
  selectedEvent.value = ev
  detailTab.value = 'participants'
  mode.value = 'detail'
  try {
    const [evRes, partRes] = await Promise.all([
      api.getEventById(ev.id),
      api.getEventParticipants(ev.id)
    ])
    if (evRes.data) selectedEvent.value = evRes.data
    participants.value = partRes.data || []
  } catch (err) {
    console.error('Ошибка загрузки деталей мероприятия:', err)
    participants.value = []
  }
}

watch(
  () => props.initialEvent,
  (ev) => {
    if (ev) {
      openEventDetail(ev)
    }
  },
  { immediate: true }
)

async function handlePublishEvent({ title, structure_json, status }) {
  try {
    const payload = {
      title: title || 'Новое мероприятие СДО',
      description: 'Мероприятие создано в визуальном конструкторе СДО Университета.',
      category: eventMeta.value.category,
      deadline: eventMeta.value.deadline || null,
      stages_list: eventMeta.value.stages_list,
      current_stage: eventMeta.value.stages_list.split(',')[0]?.trim() || 'Регистрация',
      target_groups: selectedGroups.value.length ? [...selectedGroups.value] : ['ALL'],
      organizer_id: props.currentUser.id,
      structure_json,
      status: status || 'published',
      is_banner: Boolean(eventMeta.value.is_banner),
    }
    if (isEditing.value && selectedEvent.value) {
      const res = await api.updateEvent(selectedEvent.value.id, payload)
      const updated = { ...selectedEvent.value, ...payload, ...(res.data || {}) }
      selectedEvent.value = updated
      const idx = events.value.findIndex((e) => e.id === updated.id)
      if (idx !== -1) events.value[idx] = updated
      isEditing.value = false
      mode.value = 'detail'
    } else {
      const res = await api.createEvent(payload)
      if (res.data) {
        events.value = [res.data, ...events.value]
      }
      mode.value = 'list'
    }
  } catch (err) {
    alert('Не удалось сохранить мероприятие: ' + JSON.stringify(err.response?.data?.detail || err.message))
  }
}


async function handleAiImport() {
  if (!parseUrl.value.trim()) return
  isParsing.value = true
  try {
    const res = await api.parseExternalUrl(parseUrl.value.trim())
    const parsed = res.data
    await api.createEvent({
      title: parsed.title || 'Импортированное мероприятие',
      description: parsed.description || 'Загружено ИИ-агентом по внешней ссылке.',
      category: parsed.category || 'hackathon',
      deadline: parsed.deadline || null,
      stages_list: 'Регистрация,Участие,Подведение итогов',
      current_stage: 'Регистрация',
      organizer_id: props.currentUser.id,
      external_url: parseUrl.value.trim()
    })
    parseUrl.value = ''
    await loadEvents()
  } catch (err) {
    alert('Ошибка ИИ-парсинга: ' + JSON.stringify(err.response?.data?.detail || err.message))
  } finally {
    isParsing.value = false
  }
}

async function handleUpdateParticipantStage(reg) {
  try {
    await api.updateStage(reg.id, {
      status: reg.status || 'registered',
      progress_percent: Number(reg.progress_percent) || 0,
      result_detail: reg.result_detail?.trim() || 'Статус обновлён'
    })
  } catch (err) {
    alert('Ошибка обновления статуса: ' + JSON.stringify(err.response?.data?.detail || err.message))
  }
}


async function handleIssueCertificates(payload) {
  if (!selectedEvent.value) return
  try {
    await api.issueCertificates(selectedEvent.value.id, payload)
    alert('PDF-сертификаты успешно сформированы и отправлены в ЛКС участников!')
    await openEventDetail(selectedEvent.value)
  } catch (err) {
    alert('Ошибка выдачи сертификатов: ' + JSON.stringify(err.response?.data?.detail || err.message))
  }
}




function formatJsonFields(jsonObj) {
  if (!jsonObj || typeof jsonObj !== 'object') return []
  return Object.entries(jsonObj).filter(([_, v]) => v !== null && v !== '')
}

onMounted(loadEvents)
</script>

<template>
  <div class="org-workspace">
    <!-- РЕЖИМ 1: ГЛАВНАЯ ВКЛАДКА ОРГАНИЗАТОРА (КНОПКА СОЗДАТЬ + СПИСОК) -->
    <template v-if="mode === 'list'">
      <div class="org-hero-bar">
        <div>
          <h1 class="org-h1">Кабинет организатора мероприятий</h1>
          <p class="org-sub">Создавайте страницы хакатонов и олимпиад, управляйте заявками команд и формируйте PDF-дипломы</p>
        </div>
        <button type="button" class="btn-mirea-primary btn-lg" @click="mode = 'create'">
          + Создать мероприятие
        </button>
      </div>

      <!-- Список созданных мероприятий -->
      <div class="events-section">
        <div class="section-head">
          <h2>Созданные мероприятия ({{ events.length }})</h2>
          <button type="button" class="btn-link" @click="loadEvents">Обновить список</button>
        </div>

        <div v-if="loading" class="state-box">Загрузка мероприятий...</div>
        <div v-else-if="!events.length" class="state-box">
          Мероприятий пока нет. Нажмите «+ Создать мероприятие», чтобы собрать первое в конструкторе.
        </div>

        <div v-else class="events-grid">
          <div
            v-for="ev in events"
            :key="ev.id"
            class="org-event-card"
            @click="openEventDetail(ev)"
          >
            <div class="card-top">
              <span v-if="ev.status === 'draft'" class="draft-badge">Черновик</span>
              <span class="cat-badge">{{ ev.category || 'Мероприятие' }}</span>
              <span class="stage-badge">{{ ev.current_stage || 'Регистрация' }}</span>
            </div>
            <h3 class="ev-title">{{ ev.title }}</h3>
            <p class="ev-desc">{{ ev.description }}</p>
            <div class="card-bottom">
              <span v-if="ev.deadline">Дедлайн: {{ ev.deadline }}</span>
              <span v-else>Без дедлайна</span>
              <span class="open-link">Управление и участники →</span>
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- РЕЖИМ 2: КОНСТРУКТОР МЕРОПРИЯТИЯ -->
    <template v-else-if="mode === 'create'">
      <div class="sub-topbar">
        <button type="button" class="btn-mirea-outline" @click="mode = 'list'">
          ← Назад к списку мероприятий
        </button>

        <div class="meta-inline">
          <select v-model="eventMeta.category" class="sdo-input-sm">
            <option value="hackathon">Хакатон</option>
            <option value="olympiad">Олимпиада</option>
            <option value="conference">Конференция</option>
          </select>
          <label style="display: inline-flex; align-items: center; gap: 6px; font-size: 13px; cursor: pointer;">
            <input type="checkbox" v-model="eventMeta.is_banner" />
            <span>Вывести в баннер СДО</span>
          </label>
          <input
            v-model="eventMeta.deadline"
            type="date"
            class="sdo-input-sm"
            title="Дедлайн регистрации"
          />
          <div class="group-picker">
            <button
                type="button"
                class="sdo-input-sm group-picker-btn"
                @click="showGroupDropdown = !showGroupDropdown"
            >
                {{ selectedGroups.length ? `Группы (${selectedGroups.length}): ${selectedGroups.join(', ')}` : 'Группы: Все из БД' }} ▾
            </button>

            <div v-if="showGroupDropdown" class="group-dropdown">
                <input
                v-model="groupSearch"
                type="text"
                class="sdo-input-sm w-full"
                placeholder="Поиск группы из БД..."
                />
                <div class="group-actions-row">
                <button type="button" class="btn-mini" @click="selectedGroups = []">Все группы</button>
                <button type="button" class="btn-mini" @click="showGroupDropdown = false">Готово</button>
                </div>
                <label v-for="g in filteredGroups" :key="g" class="group-option">
                <input type="checkbox" :checked="selectedGroups.includes(g)" @change="toggleGroup(g)" />
                <span>{{ g }}</span>
                </label>
                <div v-if="!filteredGroups.length" class="muted-sm">Группы не найдены</div>
            </div>
          </div>
        </div>
      </div>

      <EventConstructor
        :initial-event="isEditing ? selectedEvent : null"
        @publish="handlePublishEvent"
        />
    </template>

    <!-- РЕЖИМ 3: ПРОСМОТР ИНФОРМАЦИИ О МЕРОПРИЯТИИ И УЧАСТНИКАХ -->
    <template v-else-if="mode === 'detail' && selectedEvent">
      <div class="detail-header">
        <button
          type="button"
          class="btn-mirea-outline"
          @click="readOnly ? emit('back') : (mode = 'list')"
        >
          {{ readOnly ? 'Назад в СДО' : 'Ко всем мероприятиям' }}
        </button>

        <button type="button" class="btn-mirea-primary" @click="openEditConstructor">
          Редактировать страницу / форму
        </button>

        <div class="detail-title-wrap">
          <h2>{{ selectedEvent.title }}</h2>
          <span class="stage-badge">Этап: {{ selectedEvent.current_stage }}</span>
        </div>
        <a
          :href="api.getExportCsvUrl(selectedEvent.id)"
          target="_blank"
          class="btn-mirea-outline"
        >
          Скачать ведомость (CSV)
        </a>
      </div>

      <!-- Вкладки управления -->
      <div class="detail-tabs">
        <button
          type="button"
          :class="['tab-btn', { active: detailTab === 'participants' }]"
          @click="detailTab = 'participants'"
        >
          Участники и команды ({{ participants.length }})
        </button>
        <button
          type="button"
          :class="['tab-btn', { active: detailTab === 'certificates' }]"
          @click="detailTab = 'certificates'"
        >
          Конструктор и выдача сертификатов
        </button>
        <button
          type="button"
          :class="['tab-btn', { active: detailTab === 'preview' }]"
          @click="detailTab = 'preview'"
        >
          Как видят студенты
        </button>
      </div>

      <!-- Вкладка 3.1: Таблица участников, команд и их заполненных полей -->
      <div v-if="detailTab === 'participants'" class="participants-panel">
        <div v-if="!participants.length" class="state-box">
          На это мероприятие пока никто не зарегистрировался.
        </div>

        <div v-else class="reg-cards">
                    <div v-for="reg in participants" :key="reg.id" class="reg-detail-card">
            <div class="reg-main-row">
              <div class="reg-user-info">
                <div class="reg-user-line">
                  <strong>{{ reg.user?.full_name || 'Студент #' + reg.user_id }}</strong>
                  <span class="group-pill">{{ reg.user?.group_or_dept || 'Без группы' }}</span>
                  <span v-if="reg.team_name" class="team-pill">Команда: «{{ reg.team_name }}»</span>
                </div>

                <div class="reg-contacts">
                  <span v-if="reg.phone">Тел: {{ reg.phone }}</span>
                  <span v-if="reg.email">Email: {{ reg.email }}</span>
                  <span v-if="reg.external_team_info">Внешние участники: {{ reg.external_team_info }}</span>
                </div>

                <div v-if="reg.members && reg.members.length" class="team-members-row">
                  <span>Состав команды:</span>
                  <span v-for="m in reg.members" :key="m.id" class="member-tag">
                    {{ m.user?.full_name }} ({{ m.invite_status === 'accepted' ? 'в команде' : 'ожидает' }})
                  </span>
                </div>
              </div>

              <div class="reg-actions-box">
                <select v-model="reg.status" class="sdo-input-sm" @change="handleUpdateParticipantStage(reg)">
                  <option value="registered">Заявка подана</option>
                  <option value="participant">Участник</option>
                  <option value="finalist">Финалист</option>
                  <option value="winner">Победитель</option>
                </select>
                <input
                  v-model.number="reg.progress_percent"
                  type="number"
                  min="0"
                  max="100"
                  class="sdo-input-sm w-70"
                  title="Прогресс %"
                  @change="handleUpdateParticipantStage(reg)"
                />
                <input
                  v-model="reg.result_detail"
                  type="text"
                  class="sdo-input-sm"
                  placeholder="Результат / баллы"
                  @blur="handleUpdateParticipantStage(reg)"
                />
              </div>
            </div>

            <!-- Заполненные дополнительные поля из конструктора (submissions_json) -->
            <div v-if="formatJsonFields(reg.submissions_json).length" class="submissions-box">
              <div class="sub-box-title">Заполненные поля формы (JSON):</div>
              <div class="sub-fields-grid">
                <div v-for="[k, v] in formatJsonFields(reg.submissions_json)" :key="k" class="sub-field-item">
                  <span class="sub-key">{{ k }}:</span>
                  <span class="sub-val">{{ v }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Вкладка 3.2: Конструктор и выдача PDF-сертификатов -->
      <CertificatesIssuer
        v-else-if="detailTab === 'certificates'"
        :participants="participants"
        :event-title="selectedEvent.title"
        @issue-certificates="handleIssueCertificates"
      />

      <!-- Вкладка 3.3: Предпросмотр страницы глазами студента -->
      <EventCard
        v-else-if="detailTab === 'preview'"
        :event="selectedEvent"
        :current-user="currentUser"
        :all-users="allUsers"
        @back="detailTab = 'participants'"
      />
    </template>
  </div>
</template>

<style scoped>
.org-workspace {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.org-hero-bar {
  background: #ffffff;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  padding: 20px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.org-h1 {
  margin: 0 0 4px 0;
  font-size: 22px;
  font-weight: 700;
  color: #111827;
}

.org-sub {
  margin: 0;
  font-size: 13.5px;
  color: #64748b;
}

.btn-mirea-primary {
  background: #1f559e;
  color: #ffffff;
  border: 1px solid #1f559e;
  border-radius: 6px;
  padding: 10px 18px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}

.btn-mirea-primary:hover {
  background: #17427c;
}

.btn-mirea-outline {
  background: #ffffff;
  color: #1f559e;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 8px 14px;
  font-size: 13.5px;
  font-weight: 500;
  text-decoration: none;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
}

.btn-mirea-outline:hover {
  background: #eef3fa;
  border-color: #1f559e;
}

.ai-import-card {
  background: #ffffff;
  border: 1px solid #dee2e6;
  border-left: 4px solid #1f559e;
  border-radius: 8px;
  padding: 14px 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.ai-import-label {
  font-size: 13.5px;
  color: #334155;
}

.ai-import-row {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.sdo-input {
  height: 36px;
  padding: 0 12px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  font-size: 13.5px;
}

.sdo-input-sm {
  height: 32px;
  padding: 0 8px;
  border: 1px solid #cbd5e1;
  border-radius: 5px;
  font-size: 13px;
  background: #ffffff;
}

.w-70 {
  width: 70px;
}

.flex-1 {
  flex: 1;
  min-width: 240px;
}

.events-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.section-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.section-head h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
}

.btn-link {
  background: transparent;
  border: none;
  color: #1f559e;
  font-size: 13px;
  cursor: pointer;
  text-decoration: underline;
}

.events-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  gap: 14px;
}

.org-event-card {
  background: #ffffff;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  cursor: pointer;
  transition: border-color 0.15s, box-shadow 0.15s;
}

.org-event-card:hover {
  border-color: #1f559e;
  box-shadow: 0 4px 12px rgba(31, 85, 158, 0.08);
}

.card-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}

.cat-badge {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  color: #64748b;
}

.stage-badge {
  background: #eef3fa;
  color: #1f559e;
  font-size: 12px;
  font-weight: 600;
  padding: 3px 9px;
  border-radius: 4px;
}

.ev-title {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: #1f559e;
}

.ev-desc {
  margin: 0;
  font-size: 13.5px;
  color: #475569;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-bottom {
  margin-top: auto;
  padding-top: 10px;
  border-top: 1px solid #f1f5f9;
  display: flex;
  justify-content: space-between;
  font-size: 12.5px;
  color: #64748b;
}

.open-link {
  color: #1f559e;
  font-weight: 600;
}

.sub-topbar,
.detail-header {
  background: #ffffff;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  padding: 12px 18px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.meta-inline,
.detail-title-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.detail-title-wrap h2 {
  margin: 0;
  font-size: 18px;
}

.detail-tabs {
  display: flex;
  gap: 4px;
  border-bottom: 1px solid #dee2e6;
}

.tab-btn {
  background: transparent;
  border: none;
  border-bottom: 3px solid transparent;
  padding: 10px 16px;
  font-size: 14px;
  font-weight: 500;
  color: #475569;
  cursor: pointer;
}

.tab-btn.active {
  color: #1f559e;
  font-weight: 600;
  border-bottom-color: #1f559e;
}

.reg-cards {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.reg-detail-card {
  background: #ffffff;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.reg-main-row {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  flex-wrap: wrap;
}

.reg-user-line {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 6px;
}

.group-pill {
  background: #f1f5f9;
  color: #334155;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
}

.team-pill {
  background: #eef3fa;
  color: #1f559e;
  font-size: 12px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 4px;
}

.reg-contacts {
  display: flex;
  gap: 14px;
  font-size: 13px;
  color: #64748b;
  flex-wrap: wrap;
}

.team-members-row {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  margin-top: 8px;
  font-size: 12.5px;
}

.member-tag {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  padding: 2px 7px;
  border-radius: 4px;
}

.reg-actions-box {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}

.submissions-box {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  padding: 10px 14px;
}

.sub-box-title {
  font-size: 12px;
  font-weight: 700;
  color: #475569;
  margin-bottom: 6px;
}

.sub-fields-grid {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 13px;
}

.sub-key {
  font-weight: 600;
  color: #1f559e;
  margin-right: 6px;
}

.state-box {
  background: #ffffff;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  padding: 24px;
  text-align: center;
  color: #64748b;
  font-size: 14px;
}

.group-picker {
  position: relative;
  display: inline-block;
}

.group-picker-btn {
  display: inline-flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  min-width: 190px;
  max-width: 280px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  cursor: pointer;
  color: #1e293b;
}

.group-picker-btn:hover {
  border-color: #1f559e;
  background-color: #f8fafc;
}

.group-dropdown {
  position: absolute;
  top: calc(100% + 4px);
  right: 0;
  z-index: 60;
  width: 250px;
  max-height: 250px;
  overflow-y: auto;
  background-color: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 8px;
  box-shadow: 0 8px 20px rgba(15, 23, 42, 0.14);
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.w-full {
  width: 100%;
  box-sizing: border-box;
}

.group-actions-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 2px 0 4px 0;
  border-bottom: 1px solid #e2e8f0;
}

.btn-mini {
  background: transparent;
  border: none;
  color: #1f559e;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  padding: 2px 4px;
}

.btn-mini:hover {
  text-decoration: underline;
}

.group-option {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 4px 6px;
  border-radius: 4px;
  font-size: 13px;
  color: #1e293b;
  cursor: pointer;
  user-select: none;
}

.group-option:hover {
  background-color: #f1f5f9;
}

.muted-sm {
  font-size: 12px;
  color: #64748b;
  text-align: center;
  padding: 8px 0;
}

.draft-badge {
   background: #fef3c7; 
   color: #b45309; 
   border: 1px solid #fcd34d; 
   font-size: 11.5px; 
   font-weight: 700; 
   padding: 2px 8px; 
   border-radius: 4px; 
  }

</style>

