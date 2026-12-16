<!-- Шаблон для роли студента -->

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import api from '../api/client'
import BaseSdoLayout from './BaseSdoLayout.vue'
import LksLayout from './LksLayout.vue'
import CoursesView from './Courses.vue'
import AlertBanner from '../templates/AlertBanner.vue'
import EventsSidebar from '../templates/EventsSidebar.vue'
import EventCard from '../templates/EventCard.vue'
import StageTracker from '../templates/StageTracker.vue'
import CertificatesList from '../templates/CertificatesList.vue'

const props = defineProps({
  currentUser: {
    type: Object,
    required: true
  },
  allUsers: {
    type: Array,
    default: () => []
  },
  activeRole: {
    type: String,
    default: 'student'
  },
  invitesCount: {
    type: Number,
    default: 0
  }
})

const emit = defineEmits([
  'update:activeRole',
  'change-user',
  'toggle-invites',
  'refresh-invites'
])

// 2 главных шага (экрана) студента: 'sdo' (Шаг 1) | 'lks' (Шаг 2)
const studentStep = ref('sdo')

// Вкладка внутри СДО: 'courses' | 'home' | 'events' | 'profile'
const sdoTab = ref('courses')

// Выбранное мероприятие для открытия карточки регистрации / сдачи решений
const activeEvent = ref(null)

// Данные из бэкенда
const banners = ref([])
const events = ref([])
const registrations = ref([])
const certificates = ref([])

const loadingCerts = ref(false)
const isScraping = ref(false)

const currentRegistrationForActiveEvent = computed(() => {
  if (!activeEvent.value) return null
  return registrations.value.find((r) => r.event_id === activeEvent.value.id) || null
})

async function loadStudentData() {
  if (!props.currentUser?.id) return
  const uid = props.currentUser.id
  const grp = props.currentUser.group_or_dept || null

  try {
    const [bRes, eRes, rRes] = await Promise.all([
      api.getActiveBanners(uid, grp),
      api.getEvents(),
      api.getUserRegistrations(uid)
    ])
    banners.value = bRes.data || []
    events.value = eRes.data || []
    registrations.value = rRes.data || []
  } catch (err) {
    console.error('Ошибка загрузки данных студента:', err)
  }
}

async function loadCertificates() {
  if (!props.currentUser?.id) return
  loadingCerts.value = true
  try {
    const res = await api.getUserCertificates(props.currentUser.id)
    certificates.value = res.data || []
  } catch (err) {
    console.error('Ошибка загрузки сертификатов:', err)
  } finally {
    loadingCerts.value = false
  }
}
const activeRegistrations = computed(() => {
  return registrations.value.filter((r) => (r.progress_percent || 0) < 100)
})


function goToStep(step) {
  studentStep.value = step
  if (step === 'lks') {
    loadCertificates()
  } else {
    loadStudentData()
  }
}

async function handleOpenEventById(eventId) {
  studentStep.value = 'sdo'
  const found = events.value.find((e) => e.id === eventId)
  if (found) {
    activeEvent.value = found
    return
  }
  try {
    const res = await api.getEventById(eventId)
    activeEvent.value = res.data
  } catch (err) {
    alert('Не удалось загрузить мероприятие: ' + err.message)
  }
}

import OrganizerWorkspaceLayout from './OrganizerWorkspaceLayout.vue'

async function handleSelectEvent(ev) {
  // Если выбран преподаватель — сразу регистрируем в жюри без студенческой формы
  if (props.activeRole === 'teacher') {
    const alreadyIn = registrations.value.some((r) => r.event_id === ev.id)
    if (!alreadyIn) {
      try {
        await api.registerToEvent({
          user_id: props.currentUser.id,
          event_id: ev.id,
          team_name: 'Эксперт / Жюри',
          phone: null,
          email: props.currentUser.email || null,
          invited_user_ids: [],
          external_team_info: 'Преподаватель (жюри)',
          submissions_json: { role_in_event: 'Член жюри / Эксперт' }
        })
        alert(`Вы записаны в жюри мероприятия «${ev.title}»!`)
        await loadStudentData()
      } catch (err) {
        alert('Ошибка записи в жюри: ' + JSON.stringify(err.response?.data?.detail || err.message))
      }
    }
    // Открываем режим просмотра участников и работ как у организатора
    activeEvent.value = ev
    return
  }

  // Для студента — как раньше открываем форму регистрации
  activeEvent.value = ev
}


async function handleDismissBanner(eventId) {
  try {
    await api.dismissBanner(props.currentUser.id, eventId)
    banners.value = banners.value.filter((b) => b.id !== eventId)
  } catch (err) {
    banners.value = banners.value.filter((b) => b.id !== eventId)
  }
}

async function handleSubmitRegistration(payload) {
  try {
    await api.registerToEvent(payload)
    alert('Заявка успешно отправлена!')
    activeEvent.value = null
    await loadStudentData()
    emit('refresh-invites')
  } catch (err) {
    alert('Ошибка регистрации: ' + JSON.stringify(err.response?.data?.detail || err.message))
  }
}


async function handleUpdateSubmissions({ registrationId, submissions_json }) {
  try {
    await api.updateSubmissions(registrationId, submissions_json)
    alert('Ответы и ссылки на решение сохранены!')
    await loadStudentData()
  } catch (err) {
    alert('Ошибка сохранения ответов: ' + JSON.stringify(err.response?.data?.detail || err.message))
  }
}

async function handleAiScrape() {
  isScraping.value = true
  try {
    const res = await api.scrapeEvents('all')
    const count = res.data?.created_count || 0
    alert(`ИИ-агент завершил поиск! Добавлено новых мероприятий: ${count}`)
    await loadStudentData()
  } catch (err) {
    alert('Ошибка ИИ-поиска: ' + JSON.stringify(err.response?.data?.detail || err.message))
  } finally {
    isScraping.value = false
  }
}

watch(
  () => props.currentUser?.id,
  () => {
    activeEvent.value = null
    loadStudentData()
    if (studentStep.value === 'lks') loadCertificates()
  }
)

onMounted(() => {
  loadStudentData()
  loadCertificates()
})
</script>

<template>
  <div class="student-flow-root">
    <!-- ВЕРХНЯЯ ПАНЕЛЬ ПЕРЕХОДНИКОВ (2 ШАГА: СДО -> ЛКС) -->
    <div class="scenario-stepper-bar">
      <div class="stepper-inner">
        <span class="stepper-caption">Путь студента:</span>

        <div class="stepper-circles">
          <button
            type="button"
            class="step-pill"
            :class="{ active: studentStep === 'sdo' }"
            @click="goToStep('sdo')"
          >
            <span class="step-circle">1</span>
            <span class="step-text">СДО РТУ Университета (Мероприятия и регистрация)</span>
          </button>

          <span class="step-arrow">→</span>

          <button
            type="button"
            class="step-pill"
            :class="{ active: studentStep === 'lks' }"
            @click="goToStep('lks')"
          >
            <span class="step-circle">2</span>
            <span class="step-text">ЛКС Университета (Мои сертификаты и дипломы)</span>
          </button>
        </div>
      </div>
    </div>

    <!-- ЭКРАН 1: СДО Университета -->
    <BaseSdoLayout
      v-if="studentStep === 'sdo'"
      v-model:active-tab="sdoTab"
      :active-role="activeRole"
      :current-user="currentUser"
      :users="allUsers"
      :invites-count="invitesCount"
      @update:active-role="emit('update:activeRole', $event)"
      @change-user="emit('change-user', $event)"
      @toggle-invites="emit('toggle-invites')"
    >
      <!-- Уведомления о новых хакатонах/олимпиадах сверху -->
      <AlertBanner
        v-if="banners.length"
        :banners="banners"
        @open-event="handleOpenEventById"
        @dismiss="handleDismissBanner"
      />

      <!-- Если выбрано мероприятие -->
      <div v-if="activeEvent" class="event-card-wrapper">
        <!-- Для преподавателя: просмотр участников и работ как у организатора -->
        <OrganizerWorkspaceLayout
          v-if="activeRole === 'teacher'"
          :current-user="currentUser"
          :all-users="allUsers"
          :initial-event="activeEvent"
          :read-only="true"
          @back="activeEvent = null"
        />

        <!-- Для студента: форма регистрации / сдачи решений -->
        <EventCard
          v-else
          :event="activeEvent"
          :current-user="currentUser"
          :all-users="allUsers"
          :existing-registration="currentRegistrationForActiveEvent"
          @submit-registration="handleSubmitRegistration"
          @update-submissions="handleUpdateSubmissions"
          @back="activeEvent = null"
        />
      </div>


      <!-- Основная сетка СДО: слева курсы/заявки, справа боковая панель мероприятий -->
      <div v-else class="sdo-two-columns">
        <div class="sdo-main-col">
                  <!-- Плашка активных мероприятий, в которых пользователь сейчас участвует -->
        <div v-if="activeRegistrations.length" class="active-events-strip">
          <div class="strip-head">
            <strong>Ваши активные мероприятия ({{ activeRegistrations.length }})</strong>
          </div>
          <div class="strip-cards">
            <div
              v-for="reg in activeRegistrations"
              :key="reg.id"
              class="active-mini-card"
              @click="handleSelectEvent(reg.event || { id: reg.event_id, title: reg.event_title })"
            >
              <div class="mini-title">{{ reg.event?.title || reg.event_title || 'Мероприятие #' + reg.event_id }}</div>
              <div class="mini-meta">
                <span class="mini-stage">Этап: {{ reg.event?.current_stage || 'В процессе' }}</span>
                <span class="mini-action">Перейти →</span>
              </div>
            </div>
          </div>
        </div>

          <CoursesView v-if="sdoTab === 'courses' || sdoTab === 'home'" :role="activeRole" />

          <StageTracker
            :registrations="registrations"
            @open-event="handleOpenEventById"
            @go-submit="(reg) => handleOpenEventById(reg.event_id)"
          />
        </div>

        <aside class="sdo-side-col">
          <EventsSidebar
            :filter_events="events"
            :user-registrations="registrations"
            :user-role="activeRole"
            @open-event="handleOpenEventById"
            @register="handleSelectEvent"
            @refresh="loadStudentData"
            @view-all="sdoTab = 'events'"
          />
        </aside>
      </div>
    </BaseSdoLayout>

    <!-- ЭКРАН 2: ЛКС УНИВЕРСИТАТЕТА (МОИ СЕРТИФИКАТЫ) -->
    <LksLayout
      v-else
      :user-name="currentUser?.full_name || 'Студент'"
      @go-sdo="goToStep('sdo')"
    >
      <CertificatesList
        :certificates="certificates"
        :loading="loadingCerts"
        :user-name="currentUser?.full_name || 'Студент'"
        @refresh="loadCertificates"
        @open-event="handleOpenEventById"
      />
    </LksLayout>
  </div>
</template>

<style scoped>
.student-flow-root {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* Полоса шагов 1 -> 2 */
.scenario-stepper-bar {
  background-color: #0f294a;
  color: #ffffff;
  padding: 8px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.12);
}

.stepper-inner {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  flex-wrap: wrap;
}

.stepper-caption {
  font-size: 12.5px;
  color: rgba(255, 255, 255, 0.75);
  font-weight: 500;
}

.stepper-circles {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.step-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 4px 12px 4px 6px;
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.25);
  background: rgba(255, 255, 255, 0.08);
  color: rgba(255, 255, 255, 0.85);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.15s;
}

.step-pill:hover {
  background: rgba(255, 255, 255, 0.16);
}

.step-pill.active {
  background: #ffffff;
  color: #1f559e;
  border-color: #ffffff;
  font-weight: 700;
}

.step-circle {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
}

.step-pill.active .step-circle {
  background: #1f559e;
  color: #ffffff;
}

.step-arrow {
  color: rgba(255, 255, 255, 0.5);
  font-weight: 700;
}

/* Сетка СДО */
.sdo-two-columns {
  display: grid;
  grid-template-columns: 1fr 360px;
  gap: 20px;
  align-items: start;
}

@media (max-width: 1024px) {
  .sdo-two-columns {
    grid-template-columns: 1fr;
  }
}

.sdo-main-col {
  display: flex;
  flex-direction: column;
  gap: 20px;
  min-width: 0;
}

.sdo-side-col {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.ai-scrape-box {
  background: #ffffff;
  border: 1px solid #dee2e6;
  border-left: 4px solid #1f559e;
  border-radius: 8px;
  padding: 14px 16px;
}

.ai-scrape-title {
  font-size: 14px;
  font-weight: 700;
  color: #1f559e;
  margin-bottom: 4px;
}

.ai-scrape-desc {
  margin: 0 0 10px 0;
  font-size: 12.5px;
  color: #64748b;
  line-height: 1.4;
}

.btn-ai-scrape {
  width: 100%;
  background: #eef3fa;
  color: #1f559e;
  border: 1px solid #bfd3ee;
  border-radius: 6px;
  padding: 7px 12px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.btn-ai-scrape:hover:not(:disabled) {
  background: #1f559e;
  color: #ffffff;
}

.btn-ai-scrape:disabled {
  opacity: 0.6;
  cursor: wait;
}

.sdo-single-col {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.active-events-strip {
  background: #ffffff;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  padding: 16px 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.strip-head {
  font-size: 15px;
  color: #1f559e;
}

.strip-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
}

.active-mini-card {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-left: 4px solid #1f559e;
  border-radius: 8px;
  padding: 12px 14px;
  cursor: pointer;
  transition: border-color 0.15s, box-shadow 0.15s;
}

.active-mini-card:hover {
  background: #ffffff;
  border-color: #1f559e;
  box-shadow: 0 4px 10px rgba(31, 85, 158, 0.08);
}

.mini-title {
  font-size: 14px;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 6px;
}

.mini-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12.5px;
  color: #64748b;
}

.mini-action {
  color: #1f559e;
  font-weight: 600;
}

</style>
