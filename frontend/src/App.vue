<template>
  <div style="padding: 20px; width: 100%; max-width: 1400px; margin: 0 auto; font-family: system-ui, -apple-system, sans-serif;">
    <!-- Панель навигации для демонстрации ролей и модулей СДО -->
    <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; background: #fff; padding: 14px 20px; border-radius: 10px; border: 1px solid #e2e8f0; margin-bottom: 20px;">
      <div style="display: flex; gap: 8px;">
        <button
          @click="activeTab = 'constructor'"
          :style="tabStyle(activeTab === 'constructor')"
        >
          1. Конструктор мероприятия
        </button>
        <button
          @click="openCertificatesTab"
          :style="tabStyle(activeTab === 'certificates')"
        >
          2. Конструктор и выдача сертификатов
        </button>
        <button
          @click="openStudentTab"
          :style="tabStyle(activeTab === 'student')"
        >
          3. Кабинет студента (Мои сертификаты)
        </button>
      </div>

      <!-- Выбор мероприятия для работы с сертификатами -->
      <div v-if="activeTab === 'certificates'" style="display: flex; align-items: center; gap: 8px;">
        <span style="font-size: 13px; color: #64748b;">Мероприятие:</span>
        <select v-model="selectedEventId" @change="loadParticipants" style="padding: 6px 10px; border-radius: 6px; border: 1px solid #cbd5e1;">
          <option v-for="ev in events" :key="ev.id" :value="ev.id">
            {{ ev.title }}
          </option>
        </select>
      </div>
    </div>

    <!-- Вкладка 1: Ваш текущий конструктор мероприятия -->
    <EventConstructor
      v-if="activeTab === 'constructor'"
      @publish="(data) => console.log('Собранный JSON:', data)"
    />

    <!-- Вкладка 2: Конструктор и массовая выдача PDF-сертификатов -->
    <CertificatesIssuer
      v-else-if="activeTab === 'certificates'"
      :event-id="selectedEventId"
      :event-title="currentEventTitle"
      :participants="participants"
      @issue-certificates="loadParticipants"
    />

    <!-- Вкладка 3: Кабинет студента для проверки выданных PDF -->
    <div v-else-if="activeTab === 'student'" style="background: #fff; padding: 24px; border-radius: 12px; border: 1px solid #e2e8f0;">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
        <div>
          <h3 style="margin: 0; color: #1e293b;">Портфолио и сертификаты студента</h3>
          <span style="font-size: 13px; color: #64748b;">Профиль СДО: Иванов Алексей Сергеевич (ИКБО-01-23)</span>
        </div>
        <button @click="loadStudentCertificates" style="padding: 8px 14px; border-radius: 6px; border: 1px solid #19468D; background: #fff; color: #19468D; cursor: pointer;">
          Обновить список
        </button>
      </div>

      <div v-if="studentCerts.length === 0" style="color: #64748b; padding: 20px; text-align: center;">
        У студента пока нет выданных сертификатов. Сформируйте их во вкладке организатора!
      </div>

      <div v-else style="display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px;">
        <div
          v-for="cert in studentCerts"
          :key="cert.registration_id"
          style="border: 1px solid #cbd5e1; border-radius: 10px; padding: 16px; display: flex; flex-direction: column; justify-content: space-between; gap: 12px;"
        >
          <div>
            <span style="display: inline-block; font-size: 11px; font-weight: 700; text-transform: uppercase; padding: 3px 8px; border-radius: 4px; background: #eff6ff; color: #19468D; margin-bottom: 8px;">
              {{ cert.status }} • {{ cert.result_detail || 'Участник' }}
            </span>
            <h4 style="margin: 0 0 6px 0; color: #0f172a;">{{ cert.event_title }}</h4>
            <p v-if="cert.team_name" style="margin: 0; font-size: 13px; color: #475569;">Команда: «{{ cert.team_name }}»</p>
          </div>

          <a
            :href="`http://localhost:8000${cert.certificate_url}`"
            target="_blank"
            style="display: inline-block; text-align: center; background: #19468D; color: #fff; text-decoration: none; padding: 9px 14px; border-radius: 6px; font-size: 13px; font-weight: 600;"
          >
            Открыть / Скачать PDF
          </a>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import EventConstructor from '@/templates/EventConstructor.vue'
import CertificatesIssuer from '@/templates/CertificatesIssuer.vue'

const activeTab = ref('certificates')
const events = ref([])
const selectedEventId = ref(1)
const participants = ref([])
const studentCerts = ref([])

const currentEventTitle = computed(() => {
  const found = events.value.find((e) => e.id === selectedEventId.value)
  return found ? found.title : 'Кубок ИРИП по продуктовому программированию'
})

const tabStyle = (isActive) => ({
  padding: '8px 14px',
  borderRadius: '6px',
  border: isActive ? '1px solid #19468D' : '1px solid #cbd5e1',
  background: isActive ? '#19468D' : '#f8fafc',
  color: isActive ? '#ffffff' : '#334155',
  fontWeight: '600',
  fontSize: '13px',
  cursor: 'pointer'
})

const loadEvents = async () => {
  try {
    const res = await fetch('http://localhost:8000/api/events')
    if (res.ok) {
      events.value = await res.json()
      if (events.value.length && !events.value.some((e) => e.id === selectedEventId.value)) {
        selectedEventId.value = events.value[0].id
      }
    }
  } catch (e) {
    console.error('Ошибка загрузки мероприятий:', e)
  }
}

const loadParticipants = async () => {
  try {
    const res = await fetch(`http://localhost:8000/api/events/${selectedEventId.value}/participants`)
    if (res.ok) {
      participants.value = await res.json()
    }
  } catch (e) {
    console.error('Ошибка загрузки участников:', e)
  }
}

const loadStudentCertificates = async () => {
  try {
    const res = await fetch('http://localhost:8000/api/users/1/certificates')
    if (res.ok) {
      studentCerts.value = await res.json()
    }
  } catch (e) {
    console.error('Ошибка загрузки сертификатов студента:', e)
  }
}

const openCertificatesTab = async () => {
  activeTab.value = 'certificates'
  await loadParticipants()
}

const openStudentTab = async () => {
  activeTab.value = 'student'
  await loadStudentCertificates()
}

onMounted(async () => {
  await loadEvents()
  await loadParticipants()
})
</script>
