<script setup>
import { ref, watch, onMounted } from 'vue'
import api from './api/client'
import BaseSdoLayout from './layouts/BaseSdoLayout.vue'
import StudentDashboardLayout from './layouts/StudentDashboardLayout.vue'
import OrganizerWorkspaceLayout from './layouts/OrganizerWorkspaceLayout.vue'

// Роли: 'student' | 'teacher' | 'organizer'
const activeRole = ref('student')
const users = ref(new Array())
const currentUser = ref({
  id: 1,
  full_name: 'Иванов Алексей Сергеевич',
  role: 'student',
  group_or_dept: 'ИКБО-01-23',
  email: 'ivanov@edu.mirea.ru'
})

const invites = ref(new Array())
const showInvitesModal = ref(false)

async function loadUsers() {
  try {
    const res = await api.getUsers()
    if (res.data && res.data.length) {
      users.value = res.data
      const defaultUser = res.data.find((u) => u.role === activeRole.value) || res.data[0]
      currentUser.value = defaultUser
      await loadInvites()
    }
  } catch (err) {
    console.warn('Не удалось загрузить пользователей из API:', err)
  }
}

async function loadInvites() {
  if (!currentUser.value || !currentUser.value.id) return
  try {
    const res = await api.getUserInvites(currentUser.value.id)
    const list = res.data || new Array()
    invites.value = list.filter((inv) => inv.invite_status === 'invited')
  } catch (err) {
    invites.value = new Array()
  }
}

function handleChangeUser(userId) {
  const found = users.value.find((u) => u.id === userId)
  if (found) {
    currentUser.value = found
    loadInvites()
  }
}

async function handleRespondInvite(inviteId, accept) {
  try {
    await api.respondToInvite(inviteId, accept)
    await loadInvites()
    alert(accept ? 'Вы вступили в команду!' : 'Приглашение отклонено')
  } catch (err) {
    alert('Ошибка обработки приглашения: ' + err.message)
  }
}

// При смене роли автоматически подставляем пользователя этой роли из БД
watch(activeRole, (newRole) => {
  if (!users.value.length) return
  const matched = users.value.find((u) => u.role === newRole)
  if (matched) {
    currentUser.value = matched
  }
  loadInvites()
})

onMounted(loadUsers)
</script>

<template>
  <div class="app-wrapper">
    <!-- РОЛИ УЧАСТНИКОВ: СТУДЕНТ И ПРЕПОДАВАТЕЛЬ (СДО + ЛКС) -->
    <StudentDashboardLayout
      v-if="activeRole === 'student' || activeRole === 'teacher'"
      v-model:active-role="activeRole"
      :current-user="currentUser"
      :all-users="users"
      :invites-count="invites.length"
      @change-user="handleChangeUser"
      @toggle-invites="showInvitesModal = !showInvitesModal"
      @refresh-invites="loadInvites"
    />

    <!-- РОЛЬ ОРГАНИЗАТОРА (Создание мероприятий, заявки команд, PDF-дипломы) -->
    <BaseSdoLayout
      v-else
      v-model:active-role="activeRole"
      active-tab="events"
      :current-user="currentUser"
      :users="users"
      :invites-count="invites.length"
      @change-user="handleChangeUser"
      @toggle-invites="showInvitesModal = !showInvitesModal"
    >
      <OrganizerWorkspaceLayout
        :current-user="currentUser"
        :all-users="users"
      />
    </BaseSdoLayout>

    <!-- Выпадающее окно приглашений в команду по клику на колокольчик -->
    <div v-if="showInvitesModal" class="invites-popover">
      <div class="invites-head">
        <strong>Приглашения в команду ({{ invites.length }})</strong>
        <button type="button" class="btn-close-x" @click="showInvitesModal = false">✕</button>
      </div>
      <div v-if="!invites.length" class="invites-empty">
        Новых приглашений нет
      </div>
      <div v-else class="invites-list">
        <div v-for="inv in invites" :key="inv.id" class="invite-item">
          <div class="invite-text">
            Вас пригласили в команду <strong>«{{ inv.team_name || 'Команда' }}»</strong>
            на мероприятие «{{ inv.event_title || 'Хакатон' }}»
          </div>
          <div class="invite-btns">
            <button type="button" class="btn-acc" @click="handleRespondInvite(inv.id, true)">Принять</button>
            <button type="button" class="btn-dec" @click="handleRespondInvite(inv.id, false)">Отклонить</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
body {
  margin: 0;
  padding: 0;
  background-color: #f4f6f9;
}

.invites-popover {
  position: fixed;
  top: 62px;
  right: 24px;
  z-index: 999;
  width: 340px;
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.16);
  overflow: hidden;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

.invites-head {
  padding: 12px 14px;
  background: #f8fafc;
  border-bottom: 1px solid #e2e8f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13.5px;
}

.btn-close-x {
  background: transparent;
  border: none;
  cursor: pointer;
  color: #64748b;
  font-size: 14px;
}

.invites-empty {
  padding: 20px;
  text-align: center;
  font-size: 13px;
  color: #64748b;
}

.invites-list {
  display: flex;
  flex-direction: column;
  max-height: 300px;
  overflow-y: auto;
}

.invite-item {
  padding: 12px 14px;
  border-bottom: 1px solid #f1f5f9;
  font-size: 13px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.invite-btns {
  display: flex;
  gap: 8px;
}

.btn-acc {
  background: #1f559e;
  color: #ffffff;
  border: none;
  border-radius: 5px;
  padding: 5px 12px;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
}

.btn-dec {
  background: #f1f5f9;
  color: #475569;
  border: none;
  border-radius: 5px;
  padding: 5px 12px;
  font-size: 12.5px;
  cursor: pointer;
}
</style>
