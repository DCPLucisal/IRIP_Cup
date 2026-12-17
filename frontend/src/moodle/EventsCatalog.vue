<!-- Каталог мероприятий: вузовские и внешние (подборка ИИ) -->
<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  events: { type: Array, required: true },
  registrations: { type: Array, required: true },
  role: { type: String, required: true }
})

defineEmits(['open', 'join-jury'])

const source = ref('university')
const category = ref('')
const search = ref('')

const categories = { hackathon: 'Хакатон', olympiad: 'Олимпиада', conference: 'Конференция' }

const isExternal = (event) => event.source_type === 'external_ai'
const counts = computed(() => {
  const external = props.events.filter(isExternal).length
  return { university: props.events.length - external, external_ai: external }
})

// Дедлайн из конструктора: ГГГГ-ММ-ДД. У внешних мероприятий это может быть произвольный текст
const isDate = (value) => /^\d{4}-\d{2}-\d{2}$/.test(value || '')
const formatDeadline = (value) => (isDate(value) ? value.split('-').reverse().join('.') : value)
const now = new Date()
const today = [now.getFullYear(), now.getMonth() + 1, now.getDate()]
  .map((n) => String(n).padStart(2, '0'))
  .join('-')
const isClosed = (event) => isDate(event.deadline) && event.deadline < today

const registered = computed(() => new Set(props.registrations.map((r) => r.event_id)))

const visible = computed(() => {
  const query = search.value.trim().toLowerCase()
  return props.events.filter(
    (e) =>
      isExternal(e) === (source.value === 'external_ai') &&
      (!category.value || e.category === category.value) &&
      (!query || (e.title + ' ' + (e.description || '')).toLowerCase().includes(query))
  )
})
</script>

<template>
  <section class="iripcup-stack">
    <div class="iripcup-row">
      <div class="btn-group" role="group" aria-label="Источник мероприятий">
        <button
          v-for="(label, id) in { university: 'Вузовские', external_ai: 'Внешние (ИИ)' }"
          :key="id"
          type="button"
          class="btn"
          :class="source === id ? 'btn-primary' : 'btn-outline-primary'"
          :aria-pressed="source === id"
          @click="source = id"
        >
          {{ label }} ({{ counts[id] }})
        </button>
      </div>
      <select v-model="category" class="custom-select form-select catalog-filter" aria-label="Категория">
        <option value="">Все категории</option>
        <option v-for="(label, id) in categories" :key="id" :value="id">{{ label }}</option>
      </select>
      <input v-model="search" type="search" class="form-control catalog-filter" placeholder="Найти мероприятие" aria-label="Найти мероприятие" />
    </div>

    <p v-if="!visible.length" class="iripcup-empty">
      {{ source === 'external_ai'
        ? 'Внешних мероприятий пока нет. Подборка обновляется автоматически раз в день.'
        : 'Сейчас нет мероприятий для вашей группы.' }}
    </p>

    <div v-else class="catalog-grid">
      <article v-for="event in visible" :key="event.id" class="catalog-card">
        <div class="catalog-meta">
          <span>{{ categories[event.category] || 'Мероприятие' }}</span>
          <span v-if="event.deadline">до {{ formatDeadline(event.deadline) }}</span>
        </div>
        <h3>{{ event.title }}</h3>
        <p>{{ event.description }}</p>
        <div class="catalog-foot">
          <template v-if="isExternal(event)">
            <a class="btn btn-outline-primary btn-sm" :href="event.external_url" target="_blank" rel="noopener">Открыть сайт организатора</a>
          </template>
          <template v-else-if="role === 'teacher'">
            <button type="button" class="btn btn-primary btn-sm" @click="$emit('open', event.id)">Участники и работы</button>
            <span v-if="registered.has(event.id)" class="iripcup-muted">Вы в жюри</span>
            <button v-else type="button" class="btn btn-outline-primary btn-sm" @click="$emit('join-jury', event)">Войти в жюри</button>
          </template>
          <template v-else>
            <button type="button" class="btn btn-sm" :class="registered.has(event.id) || isClosed(event) ? 'btn-outline-primary' : 'btn-primary'" @click="$emit('open', event.id)">
              {{ registered.has(event.id) ? 'Открыть заявку' : isClosed(event) ? 'Подробнее' : 'Участвовать' }}
            </button>
            <span v-if="isClosed(event)" class="iripcup-muted">Регистрация закрыта</span>
            <span v-else-if="event.is_team_event" class="iripcup-muted">Команда до {{ event.max_team_size }}</span>
          </template>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.catalog-filter {
  width: auto;
  flex: 0 1 220px;
}

.catalog-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 290px), 1fr));
  gap: 16px;
}

.catalog-card {
  display: flex;
  flex-direction: column;
  gap: 8px;
  background: #fff;
  border: 1px solid var(--irip-border);
  border-radius: 8px;
  padding: 18px;
}

.catalog-card h3 {
  font-size: 1.05rem;
  margin: 0;
  overflow-wrap: anywhere;
}

.catalog-card p {
  margin: 0;
  color: #334155;
  display: -webkit-box;
  -webkit-line-clamp: 4;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.catalog-meta {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  font-size: 0.85rem;
  color: var(--irip-muted);
}

.catalog-foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin-top: auto;
  padding-top: 6px;
}
</style>
