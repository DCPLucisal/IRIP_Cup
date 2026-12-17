<!-- Приложение внутри страницы Moodle. Шапку, меню, вход и «Мои курсы» даёт сам Moodle,
     поэтому здесь только возможности модуля мероприятий. -->
<script setup>
import { computed, onMounted, ref } from 'vue'

import api from '../api/client'
import OrganizerWorkspaceLayout from '../layouts/OrganizerWorkspaceLayout.vue'
import AlertBanner from '../templates/AlertBanner.vue'
import CertificatesList from '../templates/CertificatesList.vue'
import EventCard from '../templates/EventCard.vue'
import StageTracker from '../templates/StageTracker.vue'
import config from './config'
import EventsCatalog from './EventsCatalog.vue'
import PublishPanel from './PublishPanel.vue'

const roleNames = { student: 'Студент', teacher: 'Преподаватель', organizer: 'Организатор' }
const tabsByRole = {
  student: { catalog: 'Мероприятия', mine: 'Мои заявки', certificates: 'Сертификаты' },
  teacher: { catalog: 'Мероприятия' },
  organizer: { workspace: 'Кабинет организатора', publish: 'Публикация и внешние' }
}

const user = config.user
const role = ref(config.roles[0])
const tab = ref(null)
const activeEvent = ref(null)
const notice = ref(null)
const loading = ref(true)

const events = ref([])
const registrations = ref([])
const invites = ref([])
const banners = ref([])
const certificates = ref([])
const people = ref([])
const search = ref('')
const searching = ref(false)

const tabs = computed(() => tabsByRole[role.value])
const activeRegistration = computed(
  () => registrations.value.find((r) => r.event_id === activeEvent.value?.id) || null
)
const needsTeam = computed(
  () =>
    !activeRegistration.value &&
    JSON.stringify(activeEvent.value?.structure_json || '').includes('"team_members"')
)

function notify(type, text) {
  notice.value = { type, text }
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

const fail = (err) => notify('danger', err.response?.data?.detail || err.message)

async function load() {
  try {
    const [e, r] = await Promise.all([api.getEvents(), api.getUserRegistrations(user.id)])
    events.value = e.data
    registrations.value = r.data
    if (role.value === 'student') {
      const [i, b, c] = await Promise.all([
        api.getUserInvites(user.id),
        api.getActiveBanners(),
        api.getUserCertificates(user.id)
      ])
      invites.value = i.data
      banners.value = b.data
      certificates.value = c.data
    }
  } catch (err) {
    fail(err)
  } finally {
    loading.value = false
  }
}

// Адрес страницы отражает, что открыто: работают «Назад», ссылки из уведомлений и обновление страницы
function go(nextTab, eventId = null, { push = true } = {}) {
  notice.value = null
  tab.value = nextTab in tabs.value ? nextTab : Object.keys(tabs.value)[0]
  activeEvent.value = null
  if (push) {
    const url = new URL(location.href)
    url.search = new URLSearchParams({
      role: role.value,
      view: tab.value,
      ...(eventId ? { event: eventId } : {})
    })
    history.pushState(null, '', url)
  }
  if (eventId) openEvent(eventId)
}

async function openEvent(eventId) {
  try {
    activeEvent.value = (await api.getEventById(eventId)).data
    if (needsTeam.value && role.value === 'student') await findPeople()
  } catch (err) {
    fail(err)
  }
}

function restore() {
  const query = new URLSearchParams(location.search)
  if (config.roles.includes(query.get('role'))) role.value = query.get('role')
  go(query.get('view'), Number(query.get('event')) || null, { push: false })
}

async function switchRole() {
  people.value = []
  go(null)
  loading.value = true
  await load()
}

// Без запроса приходят одногруппники. Найденных добавляем к списку, чтобы отметки в форме не терялись
async function findPeople() {
  searching.value = true
  try {
    const found = (await api.getUsers(search.value.trim())).data
    const known = new Set(found.map((p) => p.id))
    people.value = [...found, ...people.value.filter((p) => !known.has(p.id))]
    if (search.value.trim() && !found.length) notify('warning', 'Никого не нашлось. Проверьте фамилию.')
  } catch (err) {
    fail(err)
  } finally {
    searching.value = false
  }
}

async function register(payload) {
  try {
    await api.registerToEvent(payload)
    await load()
    go('mine')
    notify('success', 'Заявка отправлена. Приглашённые получили уведомление.')
  } catch (err) {
    fail(err)
  }
}

async function saveAnswers({ registrationId, submissions_json }) {
  try {
    await api.updateSubmissions(registrationId, submissions_json)
    await load()
    notify('success', 'Ответы сохранены.')
  } catch (err) {
    fail(err)
  }
}

async function respond(invite, accept) {
  try {
    await api.respondToInvite(invite.id, accept)
    await load()
    notify('success', accept ? 'Вы в команде.' : 'Приглашение отклонено.')
  } catch (err) {
    fail(err)
  }
}

async function joinJury(event) {
  try {
    await api.joinJury(event.id)
    await load()
    notify('success', 'Вы в жюри мероприятия «' + event.title + '».')
  } catch (err) {
    fail(err)
  }
}

async function dismiss(eventId) {
  banners.value = banners.value.filter((b) => b.id !== eventId)
  await api.dismissBanner(user.id, eventId).catch(fail)
}

// Компоненту организатора список людей нужен только для выбора групп и предпросмотра
async function loadGroups() {
  if (role.value === 'organizer') people.value = (await api.getGroups()).data
}

onMounted(() => {
  restore()
  window.addEventListener('popstate', restore)
  load()
  loadGroups().catch(fail)
})
</script>

<template>
  <div class="iripcup">
    <div class="iripcup-bar">
      <ul class="nav nav-tabs">
        <li v-for="(label, id) in tabs" :key="id" class="nav-item">
          <button
            type="button"
            class="nav-link"
            :class="{ active: tab === id }"
            :aria-current="tab === id ? 'page' : null"
            @click="go(id)"
          >
            {{ label }}<template v-if="id === 'mine' && registrations.length"> ({{ registrations.length }})</template>
          </button>
        </li>
      </ul>
      <label v-if="config.roles.length > 1" class="iripcup-role">
        <span>Я здесь как</span>
        <select v-model="role" class="custom-select form-select" @change="switchRole().then(loadGroups)">
          <option v-for="r in config.roles" :key="r" :value="r">{{ roleNames[r] }}</option>
        </select>
      </label>
    </div>

    <div v-if="notice" class="alert" :class="'alert-' + notice.type" role="status">{{ notice.text }}</div>

    <template v-if="role === 'student' && !activeEvent">
      <div v-for="invite in invites" :key="invite.id" class="alert alert-info iripcup-row">
        <span>
          {{ invite.registration.user?.full_name }} приглашает вас в команду
          «{{ invite.registration.team_name || 'без названия' }}» на «{{ invite.registration.event.title }}».
        </span>
        <button type="button" class="btn btn-primary btn-sm" @click="respond(invite, true)">Принять</button>
        <button type="button" class="btn btn-outline-secondary btn-sm" @click="respond(invite, false)">Отклонить</button>
      </div>
    </template>

    <p v-if="loading" class="iripcup-muted">Загрузка…</p>

    <template v-else-if="role === 'organizer'">
      <OrganizerWorkspaceLayout v-if="tab === 'workspace'" :current-user="user" :all-users="people" />
      <PublishPanel v-else @notify="notify" />
    </template>

    <template v-else-if="activeEvent">
      <OrganizerWorkspaceLayout
        v-if="role === 'teacher'"
        :current-user="user"
        :initial-event="activeEvent"
        read-only
        @back="go('catalog')"
      />
      <div v-else class="iripcup-stack">
        <form v-if="needsTeam" class="iripcup-panel" @submit.prevent="findPeople">
          <label class="mb-2" for="iripcup-find">Кого пригласить в команду</label>
          <div class="iripcup-row">
            <input id="iripcup-find" v-model="search" type="search" class="form-control app-find" placeholder="Фамилия студента, от 3 букв" minlength="3" />
            <button type="submit" class="btn btn-outline-primary" :disabled="searching">Найти</button>
          </div>
          <p class="iripcup-muted mt-2 mb-0">Найденные студенты появятся в форме ниже. Отметьте тех, кого приглашаете.</p>
        </form>
        <p v-if="activeRegistration && activeRegistration.user_id !== user.id" class="alert alert-info mb-0">
          Вы в команде «{{ activeRegistration.team_name }}». Ответы отправляет капитан.
        </p>
        <EventCard
          :key="activeEvent.id"
          :event="activeEvent"
          :current-user="user"
          :all-users="people"
          :existing-registration="activeRegistration"
          @submit-registration="register"
          @update-submissions="saveAnswers"
          @back="go('catalog')"
        />
      </div>
    </template>

    <template v-else-if="tab === 'catalog'">
      <AlertBanner v-if="role === 'student'" :filter_events="banners" @dismiss="dismiss" />
      <EventsCatalog
        :events="events"
        :registrations="registrations"
        :role="role"
        @open="(id) => go('catalog', id)"
        @join-jury="joinJury"
      />
    </template>

    <div v-else-if="tab === 'mine'" class="iripcup-stack">
      <p v-if="!registrations.length" class="iripcup-empty">Вы ещё не подавали заявок.</p>
      <StageTracker
        v-for="reg in registrations"
        :key="reg.id"
        :registration="reg"
        @open-event="(id) => go('mine', id)"
      />
    </div>

    <CertificatesList
      v-else
      :certificates="certificates"
      :user-name="user.full_name"
      @refresh="load"
      @open-event="(id) => go('certificates', id)"
    />
  </div>
</template>

<style scoped>
.app-find {
  flex: 1 1 260px;
  width: auto;
}
</style>
