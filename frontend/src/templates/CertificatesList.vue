<script setup>
import { ref, computed } from 'vue'
import api from '../api/client'

const props = defineProps({
  certificates: {
    type: Array,
    default: () => []
  },
  loading: {
    type: Boolean,
    default: false
  },
  userName: {
    type: String,
    default: 'Студент'
  }
})

const emit = defineEmits(['refresh', 'open-event'])

const statusFilter = ref('all')

const statusLabels = {
  winner: 'Победитель',
  prize_winner: 'Призёр',
  finalist: 'Финалист',
  participant: 'Участник'
}

const categoryLabels = {
  hackathon: 'Хакатон',
  olympiad: 'Олимпиада',
  conference: 'Конференция'
}

const filteredCertificates = computed(() => {
  if (statusFilter.value === 'all') return props.certificates
  return props.certificates.filter((c) => c.status === statusFilter.value)
})

function getPdfUrl(relativePath) {
  return api.getCertificateFullUrl(relativePath)
}
</script>

<template>
  <div class="certs-page">
    <!-- Заголовок раздела в ЛКС -->
    <div class="certs-header">
      <div>
        <h1 class="certs-title">Мои сертификаты и дипломы</h1>
        <p class="certs-subtitle">
          Цифровое портфолио достижений студента ({{ userName }}) — документы формируются автоматически по итогам мероприятий СДО
        </p>
      </div>

      <button type="button" class="btn-refresh" @click="emit('refresh')">
        ↻ Обновить список
      </button>
    </div>

    <!-- Сводка + фильтры -->
    <div class="certs-toolbar">
      <div class="certs-stats">
        <span class="stat-pill">Всего документов: <strong>{{ certificates.length }}</strong></span>
        <span class="stat-pill stat-gold">
          Побед и призовых мест:
          <strong>{{ certificates.filter(c => ['winner', 'prize_winner'].includes(c.status)).length }}</strong>
        </span>
      </div>

      <div class="filter-pills">
        <button
          type="button"
          :class="['pill-btn', { active: statusFilter === 'all' }]"
          @click="statusFilter = 'all'"
        >
          Все
        </button>
        <button
          type="button"
          :class="['pill-btn', { active: statusFilter === 'winner' }]"
          @click="statusFilter = 'winner'"
        >
          Победители
        </button>
        <button
          type="button"
          :class="['pill-btn', { active: statusFilter === 'prize_winner' }]"
          @click="statusFilter = 'prize_winner'"
        >
          Призёры
        </button>
        <button
          type="button"
          :class="['pill-btn', { active: statusFilter === 'participant' }]"
          @click="statusFilter = 'participant'"
        >
          Участники
        </button>
      </div>
    </div>

    <!-- Состояния загрузки / пустоты -->
    <div v-if="loading" class="empty-card">
      Загрузка сертификатов из портфолио...
    </div>

    <div v-else-if="!filteredCertificates.length" class="empty-card">
      <div class="empty-icon">🎓</div>
      <div class="empty-title">Сертификатов в этой категории пока нет</div>
      <div class="empty-text">
        Участвуйте в хакатонах и олимпиадах в СДО — после подведения итогов организатором ваш именной PDF-диплом появится здесь автоматически.
      </div>
    </div>

    <!-- Сетка карточек сертификатов -->
    <div v-else class="certs-grid">
      <div
        v-for="cert in filteredCertificates"
        :key="cert.registration_id"
        class="cert-card"
      >
        <!-- Превью-шапка документа -->
        <div class="cert-preview-banner" :class="'status-' + cert.status">
          <div class="cert-seal">РТУ МИРЭА</div>
          <div class="cert-doc-type">
            {{ ['winner', 'prize_winner'].includes(cert.status) ? 'ДИПЛОМ' : 'СЕРТИФИКАТ' }}
          </div>
          <div class="cert-doc-status">
            {{ statusLabels[cert.status] || 'Участник' }}
          </div>
        </div>

        <!-- Информация -->
        <div class="cert-body">
          <div class="cert-meta-row">
            <span class="cat-tag">{{ categoryLabels[cert.category] || 'Мероприятие' }}</span>
            <span v-if="cert.team_name" class="team-tag">Команда: {{ cert.team_name }}</span>
          </div>

          <h3 class="cert-event-title">{{ cert.event_title }}</h3>

          <div v-if="cert.result_detail" class="cert-result">
            <strong>Результат:</strong> {{ cert.result_detail }}
          </div>

          <div class="cert-actions">
            <a
              v-if="cert.certificate_url"
              :href="getPdfUrl(cert.certificate_url)"
              target="_blank"
              rel="noopener"
              class="btn-pdf-open"
            >
              Открыть PDF
            </a>
            <a
              v-if="cert.certificate_url"
              :href="getPdfUrl(cert.certificate_url)"
              download
              class="btn-pdf-download"
              title="Скачать файл"
            >
              Скачать
            </a>
            <button
              type="button"
              class="btn-event-link"
              @click="emit('open-event', cert.event_id)"
            >
              О мероприятии
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.certs-page {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.certs-header {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 20px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.certs-title {
  margin: 0 0 6px 0;
  font-size: 22px;
  font-weight: 700;
  color: #1a1d20;
}

.certs-subtitle {
  margin: 0;
  font-size: 13.5px;
  color: #64748b;
}

.btn-refresh {
  background: #ffffff;
  color: #1f559e;
  border: 1px solid #cbd5e1;
  border-radius: 7px;
  padding: 8px 14px;
  font-size: 13.5px;
  font-weight: 600;
  cursor: pointer;
}

.btn-refresh:hover {
  background: #f1f5fb;
  border-color: #1f559e;
}

.certs-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.certs-stats {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.stat-pill {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 7px 14px;
  font-size: 13px;
  color: #475569;
}

.stat-gold strong {
  color: #b45309;
}

.filter-pills {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.pill-btn {
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 20px;
  padding: 6px 14px;
  font-size: 13px;
  color: #475569;
  cursor: pointer;
}

.pill-btn:hover {
  border-color: #1f559e;
  color: #1f559e;
}

.pill-btn.active {
  background: #1f559e;
  border-color: #1f559e;
  color: #ffffff;
  font-weight: 600;
}

.certs-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 16px;
}

.cert-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  transition: box-shadow 0.15s, border-color 0.15s;
}

.cert-card:hover {
  border-color: #1f559e;
  box-shadow: 0 6px 16px rgba(31, 85, 158, 0.08);
}

/* Декоративная шапка диплома/сертификата */
.cert-preview-banner {
  padding: 18px 20px;
  background: linear-gradient(135deg, #1f559e 0%, #2b6cb0 100%);
  color: #ffffff;
  text-align: center;
  position: relative;
}

.cert-preview-banner.status-winner {
  background: linear-gradient(135deg, #b45309 0%, #d97706 100%);
}

.cert-preview-banner.status-prize_winner {
  background: linear-gradient(135deg, #0f766e 0%, #0d9488 100%);
}

.cert-seal {
  font-size: 10px;
  letter-spacing: 1.5px;
  opacity: 0.85;
  margin-bottom: 4px;
}

.cert-doc-type {
  font-size: 18px;
  font-weight: 800;
  letter-spacing: 1px;
}

.cert-doc-status {
  display: inline-block;
  margin-top: 6px;
  padding: 2px 10px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.2);
  font-size: 12px;
  font-weight: 600;
}

.cert-body {
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
}

.cert-meta-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.cat-tag {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  color: #64748b;
}

.team-tag {
  background: #eef3fb;
  color: #1f559e;
  font-size: 12px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 4px;
}

.cert-event-title {
  margin: 0;
  font-size: 15.5px;
  font-weight: 700;
  color: #1a1d20;
  line-height: 1.35;
}

.cert-result {
  font-size: 13.5px;
  color: #334155;
  background: #f8fafc;
  padding: 8px 10px;
  border-radius: 6px;
  border-left: 3px solid #1f559e;
}

.cert-actions {
  margin-top: auto;
  padding-top: 10px;
  border-top: 1px solid #f1f5f9;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.btn-pdf-open {
  background: #1f559e;
  color: #ffffff;
  text-decoration: none;
  font-size: 13px;
  font-weight: 600;
  padding: 7px 12px;
  border-radius: 6px;
}

.btn-pdf-open:hover {
  background: #17427c;
}

.btn-pdf-download {
  background: #f1f5f9;
  color: #1e293b;
  text-decoration: none;
  font-size: 13px;
  font-weight: 500;
  padding: 7px 11px;
  border-radius: 6px;
}

.btn-pdf-download:hover {
  background: #e2e8f0;
}

.btn-event-link {
  margin-left: auto;
  background: transparent;
  border: none;
  color: #64748b;
  font-size: 12.5px;
  cursor: pointer;
  text-decoration: underline;
}

.empty-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 36px 24px;
  text-align: center;
  color: #64748b;
}

.empty-icon {
  font-size: 32px;
  margin-bottom: 8px;
}

.empty-title {
  font-size: 16px;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 6px;
}

.empty-text {
  font-size: 13.5px;
  max-width: 480px;
  margin: 0 auto;
  line-height: 1.45;
}
</style>
