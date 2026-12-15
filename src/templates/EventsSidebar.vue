<!-- Всплывающее окно в основном разделе для показа текущих событий -->


<template>
  <aside class="events_sidebar">
    <!-- Шапка виджета -->
    <div class="sidebar_header">
      <div class="header_title">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#19468D" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
          <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
        </svg>
        <h3>Ближайшие события</h3>
      </div>
      <span class="count_badge">{{ filteredList.length }}</span>
    </div>

    <div class="sidebar_tabs">
      <button 
        :class="['tab_btn', { active: activeTab === 'university' }]"
        @click="activeTab = 'university'"
      >
        Вузовские
      </button>
      <button 
        :class="['tab_btn', { active: activeTab === 'external_ai' }]"
        @click="activeTab = 'external_ai'"
      >
        ✨ Внешние (AI)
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

        <h4 class="event_title" @click="$emit('open-event', event.id)">
          {{ event.title }}
        </h4>

        <p class="event_short_desc">{{ event.description }}</p>

        <div class="card_footer">
          <span class="format_tag" v-if="event.source_type === 'university'">
            {{ event.is_team_event ? `Команда (до ${event.max_team_size})` : 'Соло' }}
          </span>
          <span class="format_tag ai_tag" v-else>
            Подборка ИИ
          </span>

          <!-- Кнопка для вузовского события -->
          <button 
            v-if="event.source_type === 'university'"
            class="action_btn"
            @click="$emit('register', event)"
          >
            {{ userRole === 'teacher' ? 'В жюри →' : 'Участвовать' }}
          </button>

          <!-- Кнопка для внешнего хакатона -->
          <a 
            v-else
            :href="event.external_url || '#'"
            target="_blank"
            class="action_btn external_btn"
          >
            На сайт ↗
          </a>
        </div>
      </div>
    </div>

    <!-- Заглушка, если во вкладке пока пусто -->
    <div class="empty_state" v-else>
      В этой категории пока нет актуальных событий для вашей группы.
    </div>

    <!-- Кнопка перехода в полный каталог всех мероприятий вуза -->
    <button class="all_events_btn" @click="$emit('view-all')">
      Все мероприятия университета →
    </button>
  </aside>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  filter_events: {
    type: Array,
    default: () => []
  },
  userRole: {
    type: String,
    default: 'student' // 'student' | 'teacher' | 'organizer'
  }
})

defineEmits(['register', 'open-event', 'view-all'])

const activeTab = ref('university')

const categoryNames = {
  hackathon: 'Хакатон',
  olympiad: 'Олимпиада',
  conference: 'Конференция'
}

// Автоматически фильтруем переданный массив по выбранной вкладке
const filteredList = computed(() => {
  return props.filter_events.filter(e => e.source_type === activeTab.value)
})
</script>

<style lang="css" scoped>
.events_sidebar {
  background: #ffffff;
  border: 1px solid #dbe2ef;
  border-radius: 10px;
  padding: 16px;
  box-shadow: 0 2px 10px rgba(25, 70, 141, 0.05);
  display: flex;
  flex-direction: column;
  gap: 14px;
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

.count_badge {
  background: #eef2ff;
  color: #2b4acb;
  font-size: 12px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 12px;
}

/* Вкладки */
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

/* Карточки */
.events_list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.sidebar_event_card {
  border: 1px solid #e2e8f0;
  border-left: 3px solid #2b4acb;
  border-radius: 8px;
  padding: 12px;
  background: #fafcff;
  transition: border-color 0.2s ease, transform 0.15s ease;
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
  transition: background 0.2s ease;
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
  transition: all 0.2s ease;
}

.all_events_btn:hover {
  background: #19468D;
  color: #ffffff;
}
</style>
