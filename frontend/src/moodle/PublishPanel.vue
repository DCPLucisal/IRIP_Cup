<!-- То, что сервер умеет, а в кабинете организатора прототипа кнопок для этого нет:
     баннер, этап, размер команды, описание (в том числе от ИИ), импорт внешних мероприятий -->
<script setup>
import { computed, onMounted, ref, watch } from 'vue'

import api from '../api/client'

const emit = defineEmits(['notify'])

const events = ref([])
const selectedId = ref(null)
const form = ref(null)
const keywords = ref('')
const externalUrl = ref('')
const busy = ref('')

const ownEvents = computed(() => events.value.filter((e) => e.source_type !== 'external_ai'))
const externalCount = computed(() => events.value.length - ownEvents.value.length)
const stages = computed(() =>
  (form.value?.stages_list || '').split(',').map((s) => s.trim()).filter(Boolean)
)

async function load() {
  events.value = (await api.getEvents()).data
  if (!ownEvents.value.some((e) => e.id === selectedId.value)) {
    selectedId.value = ownEvents.value.at(-1)?.id ?? null
  }
}

watch([selectedId, events], () => {
  const event = events.value.find((e) => e.id === selectedId.value)
  form.value = event
    ? {
        description: event.description || '',
        deadline: event.deadline || '',
        stages_list: event.stages_list || '',
        current_stage: event.current_stage || '',
        is_banner: !!event.is_banner,
        is_team_event: !!event.is_team_event,
        max_team_size: event.max_team_size > 1 ? event.max_team_size : 5
      }
    : null
})

async function run(name, action) {
  busy.value = name
  try {
    await action()
  } catch (err) {
    emit('notify', 'danger', err.response?.data?.detail || err.message)
  } finally {
    busy.value = ''
  }
}

const save = () =>
  run('save', async () => {
    await api.updateEvent(selectedId.value, {
      ...form.value,
      current_stage: stages.value.includes(form.value.current_stage)
        ? form.value.current_stage
        : stages.value[0] || ''
    })
    await load()
    emit('notify', 'success', 'Параметры мероприятия сохранены.')
  })

const generate = () =>
  run('generate', async () => {
    form.value.description = (await api.generateEventBlock(keywords.value.trim())).data.generated_text
  })

const importUrl = () =>
  run('import', async () => {
    const { title } = (await api.parseExternalUrl(externalUrl.value.trim())).data
    externalUrl.value = ''
    await load()
    emit('notify', 'success', 'Добавлено внешнее мероприятие: «' + title + '».')
  })

const scrape = () =>
  run('scrape', async () => {
    const count = (await api.scrapeEvents('all')).data.created_count
    await load()
    emit('notify', 'success', 'Поиск завершён. Новых внешних мероприятий: ' + count + '.')
  })

onMounted(() => run('load', load))
</script>

<template>
  <div class="iripcup-stack">
    <section class="iripcup-panel">
      <h2>Публикация мероприятия</h2>
      <p v-if="!form" class="iripcup-muted mb-0">
        {{ busy === 'load' ? 'Загрузка…' : 'Сначала создайте мероприятие на вкладке «Кабинет организатора».' }}
      </p>
      <form v-else class="publish-form" @submit.prevent="save">
        <label>
          <span>Мероприятие</span>
          <select v-model="selectedId" class="custom-select form-select">
            <option v-for="e in ownEvents" :key="e.id" :value="e.id">{{ e.title }}</option>
          </select>
        </label>
        <label>
          <span>Описание для карточки и баннера</span>
          <textarea v-model="form.description" class="form-control" rows="3"></textarea>
        </label>
        <div class="iripcup-row">
          <input v-model="keywords" class="form-control publish-grow" placeholder="О чём написать: тема, партнёры, призы" aria-label="Тезисы для ИИ" />
          <button type="button" class="btn btn-outline-primary" :disabled="!keywords.trim() || !!busy" @click="generate">
            {{ busy === 'generate' ? 'Пишу…' : 'Написать описание с ИИ' }}
          </button>
        </div>
        <div class="publish-cols">
          <label>
            <span>Этапы через запятую</span>
            <input v-model="form.stages_list" class="form-control" required />
          </label>
          <label>
            <span>Текущий этап</span>
            <select v-model="form.current_stage" class="custom-select form-select">
              <option v-for="s in stages" :key="s" :value="s">{{ s }}</option>
            </select>
          </label>
          <label>
            <span>Дедлайн регистрации</span>
            <input v-model="form.deadline" type="date" class="form-control" />
          </label>
        </div>
        <label class="publish-check">
          <input v-model="form.is_banner" type="checkbox" />
          <span>Показывать баннер в личном кабинете Moodle</span>
        </label>
        <div class="iripcup-row">
          <label class="publish-check">
            <input v-model="form.is_team_event" type="checkbox" />
            <span>Командное, человек в команде не больше</span>
          </label>
          <input v-model.number="form.max_team_size" type="number" min="2" max="20" class="form-control publish-size" :disabled="!form.is_team_event" aria-label="Размер команды" />
        </div>
        <div>
          <button type="submit" class="btn btn-primary" :disabled="!!busy">
            {{ busy === 'save' ? 'Сохраняю…' : 'Сохранить параметры' }}
          </button>
        </div>
      </form>
    </section>

    <section class="iripcup-panel">
      <h2>Внешние мероприятия ({{ externalCount }})</h2>
      <form class="iripcup-row" @submit.prevent="importUrl">
        <input v-model="externalUrl" type="url" class="form-control publish-grow" placeholder="https://codenrock.com/contests/…" aria-label="Ссылка на мероприятие" required />
        <button type="submit" class="btn btn-outline-primary" :disabled="!!busy">
          {{ busy === 'import' ? 'Загружаю…' : 'Добавить по ссылке' }}
        </button>
        <button type="button" class="btn btn-outline-primary" :disabled="!!busy" @click="scrape">
          {{ busy === 'scrape' ? 'Ищу…' : 'Найти новые сейчас' }}
        </button>
      </form>
      <p class="iripcup-muted mt-2 mb-0">Источник: codenrock.com. Раз в день поиск запускается сам.</p>
    </section>
  </div>
</template>

<style scoped>
.publish-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.publish-form label {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin: 0;
}

.publish-form .publish-check {
  flex-direction: row;
  align-items: center;
  gap: 8px;
}

.publish-cols {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.publish-grow {
  flex: 1 1 280px;
  width: auto;
}

.publish-size {
  width: 90px;
}
</style>
