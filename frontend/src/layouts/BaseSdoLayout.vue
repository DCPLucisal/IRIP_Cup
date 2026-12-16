<!-- Основная часть сайта шапка, подвал, переключение ролей -->

<script setup>
import { computed } from 'vue'

const props = defineProps({
  activeTab: {
    type: String,
    default: 'courses'
  },
  activeRole: {
    type: String,
    default: 'student'
  },
  currentUser: {
    type: Object,
    default: () => ({ full_name: 'Салахов Герман', role: 'student' })
  },
  users: {
    type: Array,
    default: () => []
  },
  invitesCount: {
    type: Number,
    default: 0
  }
})

const emit = defineEmits([
  'update:activeTab',
  'update:activeRole',
  'change-user',
  'toggle-invites'
])

const navItems = [
  { id: 'home', label: 'В начало' },
  { id: 'courses', label: 'Мои курсы' },
  { id: 'events', label: 'Мероприятия' },
  { id: 'profile', label: 'Портфолио' }
]

const initials = computed(() => {
  const name = props.currentUser?.full_name || 'СГ'
  const parts = name.trim().split(/\s+/)
  if (parts.length >= 2) {
    return (parts[0][0] + parts[1][0]).toUpperCase()
  }
  return name.slice(0, 2).toUpperCase()
})

function onUserSelect(event) {
  const userId = Number(event.target.value)
  emit('change-user', userId)
}
</script>

<template>
  <div class="sdo-layout">
    <!-- Синяя шапка СДО -->
    <header class="sdo-header">
      <div class="sdo-header-inner">
        <div class="sdo-left">
          <!-- Место под логотип (36x36) + название -->
          <div class="sdo-brand" @click="emit('update:activeTab', 'home')">
            <div class="sdo-logo-slot">
              <slot name="logo"></slot>
            </div>
            <span class="sdo-brand-title">Дистанционное обучение Университета</span>
          </div>

          <!-- Навигация -->
          <nav class="sdo-nav">
            <button
              v-for="item in navItems"
              :key="item.id"
              type="button"
              class="sdo-nav-btn"
              :class="{ active: activeTab === item.id }"
              @click="emit('update:activeTab', item.id)"
            >
              {{ item.label }}
            </button>
          </nav>
        </div>

        <!-- Правая часть: переключатели прототипа, колокольчик и аватар -->
        <div class="sdo-right">
          <select
            class="sdo-select"
            :value="activeRole"
            @change="emit('update:activeRole', $event.target.value)"
            title="Переключение роли"
          >
            <option value="student">Роль: Студент</option>
            <option value="teacher">Роль: Преподаватель</option>
            <option value="organizer">Роль: Организатор</option>
          </select>

          <select
            v-if="activeRole === 'student' && users.filter(u => u.role === 'student').length"
            class="sdo-select"
            :value="currentUser?.id"
            @change="onUserSelect"
            title="Выбор студента"
          >
            <option
              v-for="u in users.filter(u => u.role === 'student')"
              :key="u.id"
              :value="u.id"
            >
              {{ u.full_name }} ({{ u.group_or_dept }})
            </option>
          </select>

          <!-- Колокольчик приглашений -->
          <button
            type="button"
            class="sdo-bell-btn"
            title="Уведомления и приглашения"
            @click="emit('toggle-invites')"
          >
            <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
              <path d="M12 22c1.1 0 2-.9 2-2h-4c0 1.1.9 2 2 2zm6-6v-5c0-3.07-1.63-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.64 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z" />
            </svg>
            <span v-if="invitesCount > 0" class="sdo-badge">{{ invitesCount }}</span>
          </button>

          <!-- Аватар с инициалами -->
          <button
            type="button"
            class="sdo-avatar"
            :title="currentUser?.full_name"
            @click="emit('update:activeTab', 'profile')"
          >
            {{ initials }}
          </button>
        </div>
      </div>
    </header>

    <!-- Основной контент -->
    <main class="sdo-main">
      <div class="sdo-container">
        <slot></slot>
      </div>
    </main>

    <!-- Подвал СДО -->
    <footer class="sdo-footer">
      <div class="sdo-footer-inner">
        <div class="sdo-footer-row">
          <span class="sdo-footer-icon">📱</span>
          <span>8-499-600-80-80 (21221, 21222, 21226)</span>
        </div>
        <div class="sdo-footer-row">
          <span class="sdo-footer-icon">✉️</span>
          <a href="mailto:online@mirea.ru" class="sdo-footer-link">online@mirea.ru</a>
        </div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.sdo-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: #f4f6f9;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  color: #1d2125;
}

/* Шапка */
.sdo-header {
  background-color: #1f559e;
  color: #ffffff;
  height: 56px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.12);
  position: sticky;
  top: 0;
  z-index: 100;
}

.sdo-header-inner {
  max-width: 1400px;
  height: 100%;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.sdo-left {
  display: flex;
  align-items: center;
  gap: 24px;
  height: 100%;
}

.sdo-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  user-select: none;
}

.sdo-logo-slot {
  width: 34px;
  height: 34px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.14);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  overflow: hidden;
}

.sdo-logo-slot :deep(img) {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.sdo-brand-title {
  font-size: 16px;
  font-weight: 600;
  white-space: nowrap;
}

.sdo-nav {
  display: flex;
  align-items: center;
  height: 100%;
  gap: 4px;
}

.sdo-nav-btn {
  height: 100%;
  padding: 0 12px;
  background: transparent;
  border: none;
  border-bottom: 3px solid transparent;
  color: rgba(255, 255, 255, 0.88);
  font-size: 14px;
  cursor: pointer;
  transition: background-color 0.15s, color 0.15s;
}

.sdo-nav-btn:hover {
  background-color: rgba(255, 255, 255, 0.08);
  color: #ffffff;
}

.sdo-nav-btn.active {
  color: #ffffff;
  font-weight: 500;
  border-bottom-color: #ffffff;
}

/* Правая часть шапки */
.sdo-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.sdo-select {
  height: 32px;
  padding: 0 8px;
  border-radius: 4px;
  border: 1px solid rgba(255, 255, 255, 0.35);
  background-color: rgba(255, 255, 255, 0.15);
  color: #ffffff;
  font-size: 13px;
  cursor: pointer;
  outline: none;
}

.sdo-select option {
  color: #1d2125;
  background-color: #ffffff;
}

.sdo-bell-btn {
  position: relative;
  background: transparent;
  border: none;
  color: #ffffff;
  cursor: pointer;
  padding: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.sdo-badge {
  position: absolute;
  top: 0;
  right: 0;
  background-color: #e53935;
  color: #ffffff;
  font-size: 10px;
  font-weight: 700;
  padding: 1px 4px;
  border-radius: 8px;
  line-height: 1.2;
}

.sdo-avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background-color: #e9ecef;
  color: #343a40;
  border: none;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Контент */
.sdo-main {
  flex: 1;
  padding: 24px 0;
}

.sdo-container {
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 20px;
}

/* Подвал */
.sdo-footer {
  background-color: #ffffff;
  border-top: 1px solid #dee2e6;
  padding: 18px 20px;
  margin-top: auto;
}

.sdo-footer-inner {
  max-width: 1280px;
  margin: 0 auto;
  text-align: center;
  font-size: 13px;
  color: #343a40;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.sdo-footer-row {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
}

.sdo-footer-link {
  color: #1f559e;
  text-decoration: none;
}

.sdo-footer-link:hover {
  text-decoration: underline;
}
</style>
