<!-- Отображает движение студента по соревнованию -->
<!-- Универсальная карточка мероприятия. Умеет безопасно рендерить и стандартное 
описание, и кастомную HTML-вставку организатора, а также показывать бейдж категории 
(Хакатон / Олимпиада / Конференция)
)-->

<!-- Трекер этапов участия студента и статус сертификата (в стиле СДО РТУ МИРЭА) -->
<template>
  <div class="mirea-tracker-card" v-if="registration && registration.event">
    <!-- Верхняя строка: название события, формат и текущий статус -->
    <div class="tracker-header">
      <div class="title-block">
        <span class="cat-label">{{ categoryNames[registration.event.category] || 'Мероприятие' }}</span>
        <h3 class="event-name" @click="$emit('open-event', registration.event.id)">
          {{ registration.event.title }}
        </h3>
      </div>

      <span :class="['status-badge', registration.status]">
        {{ statusNames[registration.status] || 'Участник' }}
      </span>
    </div>

    <!-- Информация о команде (если мероприятие командное) -->
    <div class="team-info-row" v-if="registration.team_name || (registration.members && registration.members.length)">
      <span class="info-label">Команда:</span>
      <strong>{{ registration.team_name || 'Без названия' }}</strong>
      
      <div class="members-list" v-if="registration.members && registration.members.length">
        <span 
          v-for="m in registration.members" 
          :key="m.id" 
          :class="['member-chip', m.invite_status]"
          :title="m.invite_status === 'invited' ? 'Ожидает подтверждения' : 'В составе'"
        >
          {{ m.user?.full_name?.split(' ')[0] }} {{ m.user?.full_name?.split(' ')[1]?.[0] }}.
          <small v-if="m.is_captain">(кап.)</small>
          <small v-else-if="m.invite_status === 'invited'">(ожидает)</small>
          <small v-else-if="m.invite_status === 'declined'">(отказ)</small>
        </span>
      </div>
    </div>

    <!-- Прогресс-бар и шаги (stages_list) -->
    <div class="stages-section">
      <div class="progress-meta">
        <span>Текущий этап: <strong>{{ registration.event.current_stage }}</strong></span>
        <span>Прогресс: <strong>{{ registration.progress_percent }}%</strong></span>
      </div>

      <div class="progress-track">
        <div 
          class="progress-fill" 
          :style="{ width: registration.progress_percent + '%' }"
        ></div>
      </div>

      <!-- Список этапов по шагам -->
      <div class="steps-row">
        <div 
          v-for="(stage, idx) in parsedStages" 
          :key="idx"
          :class="['step-item', getStepState(idx)]"
        >
          <span class="step-dot">{{ idx + 1 }}</span>
          <span class="step-text">{{ stage }}</span>
        </div>
      </div>
    </div>

    <!-- Нижняя панель: результат и кнопка скачивания PDF-сертификата -->
    <div class="tracker-footer">
      <div class="result-text">
        <span class="info-label">Результат:</span>
        <span>{{ registration.result_detail || 'В процессе прохождения' }}</span>
      </div>

      <div class="footer-actions">
        <a 
          v-if="registration.certificate_url" 
          :href="registration.certificate_url" 
          target="_blank" 
          download
          class="mirea-cert-btn"
        >
          Скачать сертификат (PDF)
        </a>
        <button 
          v-else 
          type="button" 
          class="mirea-open-btn" 
          @click="$emit('open-event', registration.event.id)"
        >
          Перейти в раздел →
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  registration: {
    type: Object,
    required: true
  }
})

defineEmits(['open-event'])

const categoryNames = {
  hackathon: 'Хакатон',
  olympiad: 'Олимпиада',
  conference: 'Конференция'
}

const statusNames = {
  registered: 'Заявка подана',
  participant: 'Участник',
  finalist: 'Финалист',
  prize_winner: 'Призёр',
  winner: 'Победитель'
}

// Разбиваем строку "Регистрация,Отбор,Финал" в массив
const parsedStages = computed(() => {
  const raw = props.registration?.event?.stages_list || 'Регистрация,Отбор,Финал'
  return raw.split(',').map(s => s.trim()).filter(Boolean)
})

// Определяем пройденные, текущий и будущие этапы
const getStepState = (index) => {
  const currentName = props.registration?.event?.current_stage
  const currentIndex = parsedStages.value.indexOf(currentName)
  
  if (props.registration.progress_percent === 100 || index < currentIndex) {
    return 'done'
  }
  if (index === currentIndex) {
    return 'current'
  }
  return 'upcoming'
}
</script>

<style scoped>
.mirea-tracker-card {
  background: #ffffff;
  border: 1px solid #DEE2E6;
  border-left: 4px solid #19468D;
  border-radius: 8px;
  padding: 16px 20px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  color: #1E293B;
}

.tracker-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  flex-wrap: wrap;
}

.title-block {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.cat-label {
  font-size: 11.5px;
  font-weight: 600;
  color: #64748B;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

.event-name {
  margin: 0;
  font-size: 16.5px;
  font-weight: 700;
  color: #19468D;
  cursor: pointer;
}

.event-name:hover {
  text-decoration: underline;
}

/* Статус-бейджи */
.status-badge {
  font-size: 12px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 4px;
  background: #EEF3FA;
  color: #19468D;
  border: 1px solid #CBD5E1;
}

.status-badge.participant {
  background: #F1F5F9;
  color: #334155;
}

.status-badge.finalist {
  background: #FEF3C7;
  color: #92400E;
  border-color: #FCD34D;
}

.status-badge.winner {
  background: #DCFCE7;
  color: #166534;
  border-color: #86EFAC;
}

/* Команда */
.team-info-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  font-size: 13px;
  background: #F8FAFC;
  padding: 8px 12px;
  border-radius: 6px;
  border: 1px solid #E2E8F0;
}

.info-label {
  color: #64748B;
  font-size: 13px;
}

.members-list {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-left: 4px;
}

.member-chip {
  font-size: 12px;
  background: #ffffff;
  border: 1px solid #CBD5E1;
  padding: 2px 8px;
  border-radius: 4px;
  color: #1E293B;
}

.member-chip.invited {
  border-style: dashed;
  color: #64748B;
}

/* Этапы и прогресс */
.stages-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.progress-meta {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  color: #475569;
}

.progress-track {
  width: 100%;
  height: 8px;
  background: #E2E8F0;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: #19468D;
  transition: width 0.3s ease;
}

.steps-row {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  margin-top: 4px;
  flex-wrap: wrap;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12.5px;
  color: #64748B;
}

.step-dot {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #E2E8F0;
  color: #475569;
  font-size: 11px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}

.step-item.done {
  color: #1E293B;
  font-weight: 500;
}

.step-item.done .step-dot {
  background: #19468D;
  color: #ffffff;
}

.step-item.current {
  color: #19468D;
  font-weight: 700;
}

.step-item.current .step-dot {
  background: #ffffff;
  color: #19468D;
  border: 2px solid #19468D;
}

/* Подвал карточки */
.tracker-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding-top: 12px;
  border-top: 1px solid #E2E8F0;
  flex-wrap: wrap;
}

.result-text {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13.5px;
}

.mirea-cert-btn {
  display: inline-block;
  background: #19468D;
  color: #ffffff;
  text-decoration: none;
  font-size: 13px;
  font-weight: 500;
  padding: 7px 14px;
  border-radius: 5px;
  transition: background-color 0.15s;
}

.mirea-cert-btn:hover {
  background: #12356E;
}

.mirea-open-btn {
  background: #ffffff;
  color: #19468D;
  border: 1px solid #CBD5E1;
  font-size: 13px;
  font-weight: 500;
  padding: 6px 12px;
  border-radius: 5px;
  cursor: pointer;
}

.mirea-open-btn:hover {
  background: #EEF3FA;
  border-color: #19468D;
}
</style>
