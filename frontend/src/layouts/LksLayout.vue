<script setup>
defineProps({
  userName: {
    type: String,
    default: 'Салахов Г.'
  },
  activeMenu: {
    type: String,
    default: 'profile'
  }
})

const emit = defineEmits(['go-sdo', 'select-menu'])

const menuItems = [
  { id: 'profile', label: 'Профиль', icon: '', hasArrow: false },
  { id: 'news', label: 'Новости и уведомления', icon: '', hasArrow: false },
  { id: 'schedule', label: 'Расписание', icon: '', hasArrow: false },
  { id: 'study', label: 'Обучение', icon: '', hasArrow: true },
  { id: 'program', label: 'Образовательная программа', icon: '', hasArrow: true },
  { id: 'services', label: 'Сервисы', icon: '', hasArrow: true }
]
</script>

<template>
  <div class="lks-layout">
    <!-- Левая боковая панель -->
    <aside class="lks-sidebar">
      <div class="lks-sidebar-top">
        <!-- Бренд и место под логотип -->
        <div class="lks-brand">
          <div class="lks-logo-slot">
            <slot name="logo"></slot>
          </div>
          <div class="lks-brand-text">
            Личный кабинет<br />
            обучающегося<br />
            РТУ МИРЭА
          </div>
        </div>

        <!-- Меню -->
        <nav class="lks-menu">
          <button
            v-for="item in menuItems"
            :key="item.id"
            type="button"
            class="lks-menu-item"
            :class="{ active: activeMenu === item.id }"
            @click="emit('select-menu', item.id)"
          >
            <span class="lks-menu-icon">{{ item.icon }}</span>
            <span class="lks-menu-label">{{ item.label }}</span>
            <span v-if="item.hasArrow" class="lks-menu-arrow">›</span>
          </button>
        </nav>
      </div>

      <!-- Подвал сайдбара -->
      <div class="lks-sidebar-footer">
        <div class="lks-socials">
          <span>VK</span>
          <span>TG</span>
          <span>RT</span>
          <span>OK</span>
        </div>
        <div class="lks-copyright">
          © 2026 МИРЭА — Российский технологический университет
        </div>
      </div>
    </aside>

    <!-- Правая рабочая зона (шапка + центр) -->
    <div class="lks-workspace">
      <header class="lks-topbar">
        <nav class="lks-top-links">
          <a href="#" @click.prevent>Ресурсы</a>
          <a href="#" @click.prevent="emit('go-sdo')">Дистанционное обучение</a>
          <a href="#" @click.prevent>Техническая поддержка</a>
          <a href="#" @click.prevent>Обращение к ректору</a>
        </nav>

        <div class="lks-user-dropdown">
          <span>{{ userName }}</span>
          <span class="lks-chevron">⌄</span>
        </div>
      </header>

      <!-- Центральная часть под сертификаты и контент -->
      <main class="lks-content">
        <slot></slot>
      </main>
    </div>
  </div>
</template>

<style scoped>
.lks-layout {
  min-height: 100vh;
  display: flex;
  background-color: #f5f7fa;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  color: #1a1d20;
}

/* Левый сайдбар */
.lks-sidebar {
  width: 245px;
  background-color: #ffffff;
  border-right: 1px solid #e9ecef;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 18px 14px;
  flex-shrink: 0;
}

.lks-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 6px 22px 6px;
}

.lks-logo-slot {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background-color: #eef3fb;
  border: 1px dashed #c5d6f0;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.lks-logo-slot :deep(img) {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.lks-brand-text {
  font-size: 13px;
  font-weight: 700;
  line-height: 1.25;
  color: #1f559e;
}

.lks-menu {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.lks-menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 10px 12px;
  border: none;
  border-radius: 8px;
  background: transparent;
  color: #495057;
  font-size: 13px;
  text-align: left;
  cursor: pointer;
  transition: background-color 0.15s, color 0.15s;
}

.lks-menu-item:hover {
  background-color: #f4f6f9;
  color: #1a1d20;
}

.lks-menu-item.active {
  background-color: #f1f5fb;
  color: #1f559e;
  font-weight: 600;
}

.lks-menu-icon {
  font-size: 15px;
  opacity: 0.8;
  width: 18px;
  text-align: center;
}

.lks-menu-label {
  flex: 1;
  line-height: 1.3;
}

.lks-menu-arrow {
  font-size: 16px;
  color: #adb5bd;
}

/* Подвал левого сайдбара */
.lks-sidebar-footer {
  padding-top: 16px;
  border-top: 1px solid #f1f3f5;
  text-align: center;
}

.lks-socials {
  display: flex;
  justify-content: center;
  gap: 12px;
  font-size: 11px;
  font-weight: 700;
  color: #2b5db0;
  margin-bottom: 10px;
}

.lks-copyright {
  font-size: 11px;
  line-height: 1.35;
  color: #6c757d;
}

/* Правая часть */
.lks-workspace {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.lks-topbar {
  height: 58px;
  background-color: #ffffff;
  border-bottom: 1px solid #e9ecef;
  padding: 0 28px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.lks-top-links {
  display: flex;
  align-items: center;
  gap: 24px;
}

.lks-top-links a {
  font-size: 13px;
  font-weight: 500;
  color: #212529;
  text-decoration: none;
}

.lks-top-links a:hover {
  color: #1f559e;
}

.lks-user-dropdown {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 600;
  color: #212529;
  cursor: pointer;
}

.lks-chevron {
  color: #6c757d;
  font-size: 14px;
}

.lks-content {
  flex: 1;
  padding: 24px 28px;
  max-width: 1200px;
  width: 100%;
}
</style>
