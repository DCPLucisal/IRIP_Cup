<template>
  <div class="events_drawer_wrapper" :class="{ open: isDrawerOpen }">
    <!-- Выезжающая панель слева -->
    <aside class="events_sidebar">
      <!-- Шапка виджета -->
      <div class="sidebar_header">
        <div class="header_title">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#19468D" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
          </svg>
          <h3>Ближайшие события</h3>
        </div>
        <div class="header_actions">
          <span class="count_badge">{{ filteredList.length }}</span>
          <button type="button" class="close_drawer_btn" title="Свернуть" @click="isDrawerOpen = false">
            ✕
          </button>
        </div>
      </div>

      <!-- Вкладки: Вузовские / Внешние  -->
      <div v-if="userRole !== 'teacher'" class="sidebar_tabs">
        <button
          type="button"
          :class="['tab_btn', { active: activeTab === 'university' }]"
          @click="switchTab('university')"
        >
          Вузовские
        </button>
        <button
          type="button"
          :class="['tab_btn', { active: activeTab === 'external_ai' }]"
          @click="switchTab('external_ai')"
        >
          Внешние 
        </button>
      </div>

      <!-- Список карточек мероприятий -->
      <div class="events_list" v-if="filteredList.length">
        <div
          class="sidebar_event_card"
          v-for="event in filteredList"
          :key="event.id"
        >
          <div class="card_top">
            <span :class="['cat_tag', event.category]">
              {{ categoryNames[event.category] || 'Событие' }}
            </span>
            <span class="deadline_text" v-if="event.deadline">
              до {{ event.deadline }}
            </span>
          </div>

          <h4 class="event_title" @click="handleOpen(event.id)">
            {{ event.title }}
          </h4>
          <p class="event_short_desc">{{ event.description }}</p>

          <div class="card_footer">
            <span class="format_tag" v-if="event.source_type === 'university'">
              {{ event.is_team_event ? 'Команда (до ' + event.max_team_size + ')' : 'Соло' }}
            </span>
            <span class="format_tag ai_tag" v-else>
            </span>

            <template v-if="event.source_type === 'university'">
              <button
                v-if="isRegistered(event.id)"
                type="button"
                class="action_btn registered_btn"
                @click="handleRegister(event)"
              >
                {{ userRole === 'teacher' ? '✓ В жюри (Открыть)' : '✓ Заявка подана' }}
              </button>
              <button
                v-else
                type="button"
                class="action_btn"
                @click="handleRegister(event)"
              >
                {{ userRole === 'teacher' ? 'В жюри' : 'Участвовать' }}
              </button>
            </template>

            <div v-else class="external_footer">
              <a
                :href="sanitizeUrl(event.external_url)"
                target="_blank"
                rel="noopener noreferrer"
                class="action_btn external_btn"
              >
                На сайт
              </a>
            <p class="copyright" v-if="activeTab === 'external_ai'">Мероприятие взято с сайта <a href="https://www.xn--80aa3anexr8c.xn--p1acf/" target="_blank">хакатоны.рус</a></p>
            </div>

          </div>
        </div>
      </div>

      <!-- Заглушка, если во вкладке пока пусто -->
      <div class="empty_state" v-else>
        {{ isAutoLoading ? 'Не удалось загрузить мероприятия' : 'В этой категории пока нет актуальных событий для вашей группы.' }}
      </div>

      <!-- Кнопка перехода в полный каталог -->
      <button type="button" class="all_events_btn" @click="handleViewAll">
        Все мероприятия университета 
      </button>
    </aside>

    <!-- Вертикальный язычок слева экрана (нажал — выехало, нажал ещё раз — убралось) -->
    <button
      type="button"
      class="drawer_handle_tab"
      @click="isDrawerOpen = !isDrawerOpen"
    >
      <span class="handle_dot"></span>
      <span>Мероприятия ({{ roleEvents.length }})</span>
    </button>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import api from '../api/client'



const props = defineProps({
  filter_events: {
    type: Array,
    default: () => new Array()
  },
  userRegistrations: {
    type: Array,
    default: () => new Array()
  },
  userRole: {
    type: String,
    default: 'student'
  }
})




const emit = defineEmits(['register', 'open-event', 'view-all', 'refresh'])

watch(
  () => props.userRole,
  (newRole) => {
    if (newRole === 'teacher') {
      activeTab.value = 'university'
    }
  }
)


const isDrawerOpen = ref(false)
const activeTab = ref('university')
const hasAutoScraped = ref(false)
const isAutoLoading = ref(false)

const hasTriedAutoScrape = ref(false)

async function switchTab(tabName) {
  activeTab.value = tabName
  if (tabName === 'external_ai' && !filteredList.value.length && !hasTriedAutoScrape.value) {
    hasTriedAutoScrape.value = true
    isAutoLoading.value = true
    try {
      await api.scrapeEvents('all')
      emit('refresh')
    } catch (err) {
      console.error('Ошибка автосбора внешних мероприятий:', err)
    } finally {
      isAutoLoading.value = false
    }
  }
}


const categoryNames = {
  hackathon: 'Хакатон',
  olympiad: 'Олимпиада',
  conference: 'Конференция'
}

const roleEvents = computed(() => {
  const list = Array.isArray(props.filter_events) ? props.filter_events : []
  const published = list.filter((ev) => String(ev?.status || '').trim().toLowerCase() !== 'draft')
  if (props.userRole === 'teacher') {
    return published.filter((e) => (e.source_type || 'university') === 'university')
  }
  return published
})

const filteredList = computed(() => {
  return roleEvents.value.filter((e) => (e.source_type || 'university') === activeTab.value)
})


const registeredEventIds = computed(() => {
  return new Set(props.userRegistrations.map((r) => r.event_id))
})

function isRegistered(eventId) {
  return registeredEventIds.value.has(eventId)
}

function sanitizeUrl(url) {
  if (!url) return '#'
  const clean = String(url).trim()
  return clean.startsWith('https://') || clean.startsWith('http://') ? clean : '#'
}


function handleOpen(eventId) {
  isDrawerOpen.value = false
  emit('open-event', eventId)
}

function handleRegister(event) {
  isDrawerOpen.value = false
  emit('register', event)
}

function handleViewAll() {
  isDrawerOpen.value = false
  emit('view-all')
}
</script>

<style lang="css" scoped>
.external_footer
{
  display: flex;
  flex-direction: column;
  width: 100%;
  a
  {
    width: 30%;

  }

  .copyright
  {
    color: rgb(151, 151, 151);
    font-size: 12px;
    a
    {
      text-decoration: none;
      color: rgb(143, 142, 142);

      &:hover
      {
        color: rgb(123, 123, 123);
      }
    }
  }
}


.events_drawer_wrapper {
  position: fixed;
  top: 98px;
  left: 0;
  bottom: 0;
  z-index: 95;
  display: flex;
  align-items: flex-start;
  transform: translateX(-370px);
  transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1);
  pointer-events: none;
}

.events_drawer_wrapper.open {
  transform: translateX(0);
}

.events_sidebar {
  width: 370px;
  max-width: 85vw;
  height: 100%;
  background: #ffffff;
  border-right: 1px solid #dbe2ef;
  padding: 16px;
  box-shadow: 6px 0 24px rgba(15, 23, 42, 0.14);
  display: flex;
  flex-direction: column;
  gap: 12px;
  box-sizing: border-box;
  pointer-events: auto;
  overflow-y: auto;
}

.drawer_handle_tab {
  pointer-events: auto;
  margin-top: 130px;
  background: #1f559e;
  color: #ffffff;
  border: none;
  border-radius: 0 12px 12px 0;
  padding: 16px 10px;
  writing-mode: vertical-rl;
  transform: rotate(180deg);
  font-size: 13.5px;
  font-weight: 600;
  letter-spacing: 0.3px;
  cursor: pointer;
  box-shadow: 2px 2px 10px rgba(31, 85, 158, 0.28);
  display: inline-flex;
  align-items: center;
  gap: 8px;
  transition: background-color 0.15s;
}

.drawer_handle_tab:hover {
  background: #17427c;
}

.handle_dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #22c55e;
}

.sidebar_header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header_title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.header_title h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: #1e2952;
}

.header_actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.count_badge {
  background: #eef2ff;
  color: #2b4acb;
  font-size: 12px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 12px;
}

.close_drawer_btn {
  background: transparent;
  border: none;
  font-size: 15px;
  color: #64748b;
  cursor: pointer;
  padding: 2px 6px;
}

.sidebar_tabs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  background: #f1f5f9;
  padding: 4px;
  border-radius: 8px;
  gap: 4px;
}

.tab_btn {
  border: none;
  background: transparent;
  padding: 7px 10px;
  font-size: 13px;
  font-weight: 600;
  color: #64748b;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.tab_btn.active {
  background: #ffffff;
  color: #19468D;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.events_list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
}

.sidebar_event_card {
  border: 1px solid #e2e8f0;
  border-left: 3px solid #2b4acb;
  border-radius: 8px;
  padding: 12px;
  background: #fafcff;
}

.sidebar_event_card:hover {
  border-color: #93c5fd;
  background: #ffffff;
}

.card_top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.cat_tag {
  font-size: 11px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 4px;
  background: #e0e7ff;
  color: #3730a3;
}

.cat_tag.olympiad {
  background: #dbeafe;
  color: #1e40af;
}

.cat_tag.conference {
  background: #f3e8ff;
  color: #6b21a8;
}

.deadline_text {
  font-size: 11.5px;
  font-weight: 600;
  color: #64748b;
}

.event_title {
  margin: 0 0 6px 0;
  font-size: 14px;
  font-weight: 700;
  color: #1e2952;
  line-height: 1.3;
  cursor: pointer;
}

.event_title:hover {
  color: #2b4acb;
  text-decoration: underline;
}

.event_short_desc {
  margin: 0 0 10px 0;
  font-size: 12.5px;
  color: #475569;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card_footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 8px;
  border-top: 1px dashed #e2e8f0;
}

.format_tag {
  font-size: 11.5px;
  color: #64748b;
  font-weight: 500;
}

.ai_tag {
  color: #6d28d9;
  font-weight: 600;
}

.action_btn {
  background: #19468D;
  color: #ffffff;
  border: none;
  padding: 5px 11px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  text-decoration: none;
}

.action_btn:hover {
  background: #2b4acb;
}

.external_btn {
  background: #4f46e5;
}

.external_btn:hover {
  background: #4338ca;
}

.empty_state {
  text-align: center;
  padding: 20px 10px;
  font-size: 13px;
  color: #64748b;
  background: #f8fafc;
  border-radius: 8px;
}

.all_events_btn {
  width: 100%;
  background: #eef2ff;
  color: #19468D;
  border: 1px solid #c7d2fe;
  padding: 9px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  margin-top: auto;
  transition: all 0.2s ease;
}

.all_events_btn:hover {
  background: #19468D;
  color: #ffffff;
}
</style>
