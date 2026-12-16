<!-- Список полученнхы сертификатов -->

<!-- Мини-конструктор макета сертификата и массовая выдача PDF (в стиле СДО РТУ МИРЭА) -->
<template>
  <div class="mirea-cert-builder">
    <!-- Шапка модуля -->
    <div class="cert-header">
      <div>
        <h3>Конструктор и выдача сертификатов</h3>
        <span class="subtitle">Настройте макет бланка с автоподстановкой данных из БД и сформируйте PDF для участников</span>
      </div>
      <button type="button" class="mirea-btn-primary" @click="issueAllCertificates">
        Сформировать и выдать PDF ({{ participants.length }})
      </button>
    </div>

    <div class="cert-grid">
      <!-- ЛЕВАЯ ЧАСТЬ: Мини-конструктор макета сертификата -->
      <div class="cert-designer-card">
        <div class="designer-toolbar">
          <div class="tool-group">
            <label class="mirea-btn-outline file-label">
              Загрузить фон бланка
              <input type="file" accept="image/*" @change="handleBgUpload" hidden />
            </label>
            <button type="button" class="mirea-btn-outline" @click="addTextField">
              + Текстовое поле
            </button>
          </div>

          <!-- Вставка переменных из БД -->
          <div class="vars-bar">
            <span class="vars-label">Переменные БД:</span>
            <button 
              v-for="v in dbVariables" 
              :key="v.tag" 
              type="button" 
              class="var-chip"
              @click="insertVariable(v.tag)"
              :title="v.desc"
            >
              {{ v.label }}
            </button>
          </div>
        </div>

        <!-- Холст предпросмотра сертификата (формат A4 альбомный) -->
        <div 
          class="cert-canvas" 
          :style="{ 
            backgroundImage: bgImage ? `url(${bgImage})` : 'none',
            borderColor: accentColor
          }"
        >
          <div class="cert-mirea-watermark" v-if="!bgImage">
            РТУ МИРЭА • ОФИЦИАЛЬНЫЙ ДОКУМЕНТ
          </div>

          <div
            v-for="(block, idx) in certBlocks"
            :key="block.id"
            :class="['cert-text-block', { selected: selectedIdx === idx }]"
            :style="{
              fontSize: block.fontSize + 'px',
              fontWeight: block.fontWeight,
              color: block.color,
              marginTop: block.offsetTop + 'px'
            }"
            @click="selectedIdx = idx"
          >
            {{ renderPreviewText(block.text) }}
          </div>
        </div>

        <!-- Панель настройки выбранного блока + ИИ-помощник -->
        <div class="block-inspector" v-if="selectedBlock">
          <div class="inspector-row">
            <input v-model="selectedBlock.text" class="mirea-input flex-1" placeholder="Текст или переменная {{full_name}}..." />
            <input type="color" v-model="selectedBlock.color" class="color-input" title="Цвет текста" />
            <select v-model="selectedBlock.fontSize" class="mirea-select">
              <option :value="14">14 px</option>
              <option :value="18">18 px</option>
              <option :value="24">24 px</option>
              <option :value="30">30 px</option>
            </select>
            <select v-model="selectedBlock.fontWeight" class="mirea-select">
              <option value="400">Обычный</option>
              <option value="700">Жирный</option>
            </select>
            <button type="button" class="btn-del" @click="removeBlock(selectedIdx)" title="Удалить строку">✕</button>
          </div>

          <div class="ai-cert-row">
            <input 
              v-model="aiPrompt" 
              class="mirea-input flex-1" 
              placeholder="Запрос для ИИ (например: официальный текст диплома победителя хакатона)..." 
            />
            <button type="button" class="mirea-btn-outline" @click="generateWithAI">
              Сгенерировать текст и верстку (ИИ)
            </button>
          </div>
        </div>
      </div>

      <!-- ПРАВАЯ ЧАСТЬ: Список участников и выставление статусов -->
      <div class="participants-card">
        <div class="card-head">
          <h4>Ведомость участников</h4>
          <label class="mirea-btn-outline" style="font-size: 12px; padding: 4px 10px; cursor: pointer;">
            {{ csvFile ? `Файл: ${csvFile.name}` : 'Загрузить CSV-список' }}
            <input type="file" accept=".csv" @change="handleCsvUpload" hidden />
         </label>
      </div>

        <div class="participants-list">
          <div v-for="p in participants" :key="p.id" class="participant-row">
            <div class="p-info">
              <strong>{{ p.user?.full_name || 'Участник' }}</strong>
              <span>{{ p.user?.group_or_dept }} {{ p.team_name ? `• Команда «${p.team_name}»` : '' }}</span>
            </div>

            <div class="p-controls">
              <select v-model="p.status" class="mirea-select-sm">
                <option value="participant">Участник</option>
                <option value="finalist">Финалист</option>
                <option value="winner">Победитель</option>
              </select>
              <input v-model="p.result_detail" class="mirea-input-sm" placeholder="Место / баллы" />
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  eventId: {
    type: [Number, String],
    required: true
  },
  participants: {
    type: Array,
    default: () => []
  },
  eventTitle: {
    type: String,
    default: 'Чемпионат «Кубок ИРИП»'
  }
})

const emit = defineEmits(['issue-certificates'])

const bgImage = ref('')
const accentColor = ref('#19468D')
const aiPrompt = ref('')
const selectedIdx = ref(1)

const dbVariables = [
  { label: '+ ФИО', tag: '{{full_name}}', desc: 'ФИО студента из СДО' },
  { label: '+ Группа', tag: '{{group}}', desc: 'Учебная группа' },
  { label: '+ Команда', tag: '{{team_name}}', desc: 'Название команды' },
  { label: '+ Мероприятие', tag: '{{event_title}}', desc: 'Название турнира' },
  { label: '+ Результат', tag: '{{result_detail}}', desc: 'Место или статус' }
]

const certBlocks = ref([
  { id: 1, text: 'СЕРТИФИКАТ', fontSize: 30, fontWeight: '700', color: '#19468D', offsetTop: 10 },
  { id: 2, text: 'Настоящим подтверждается, что {{full_name}} ({{group}})', fontSize: 18, fontWeight: '700', color: '#1E293B', offsetTop: 18 },
  { id: 3, text: 'принял(а) участие в мероприятии «{{event_title}}» в составе команды «{{team_name}}»', fontSize: 14, fontWeight: '400', color: '#334155', offsetTop: 12 },
  { id: 4, text: 'Результат: {{result_detail}}', fontSize: 18, fontWeight: '700', color: '#19468D', offsetTop: 18 }
])

const selectedBlock = computed(() => certBlocks.value[selectedIdx.value])

// Подстановка реальных данных первого участника для живого предпросмотра
const renderPreviewText = (rawText) => {
  const sample = props.participants[0] || {
    team_name: 'Код ИРИП',
    result_detail: '1 место (Победитель)',
    user: { full_name: 'Иванов Алексей Сергеевич', group_or_dept: 'ИКБО-01-23' }
  }
  return rawText
    .replace('{{full_name}}', sample.user?.full_name || 'Иванов Алексей Сергеевич')
    .replace('{{group}}', sample.user?.group_or_dept || 'ИКБО-01-23')
    .replace('{{team_name}}', sample.team_name || 'Соло')
    .replace('{{event_title}}', props.eventTitle)
    .replace('{{result_detail}}', sample.result_detail || 'Участник')
}

const bgFile = ref(null)
const csvFile = ref(null)
const isIssuing = ref(false)

const handleBgUpload = (e) => {
  const file = e.target.files?.[0]
  if (file) {
    bgFile.value = file
    bgImage.value = URL.createObjectURL(file)
  }
}

const handleCsvUpload = (e) => {
  const file = e.target.files?.[0]
  if (file) {
    csvFile.value = file
  }
}

const addTextField = () => {
  certBlocks.value.push({
    id: Date.now(),
    text: 'Дополнительный текст сертификата',
    fontSize: 14,
    fontWeight: '400',
    color: '#1E293B',
    offsetTop: 12
  })
  selectedIdx.value = certBlocks.value.length - 1
}

const removeBlock = (idx) => {
  certBlocks.value.splice(idx, 1)
  selectedIdx.value = Math.max(0, idx - 1)
}

const insertVariable = (tag) => {
  if (!selectedBlock.value) return
  selectedBlock.value.text += ` ${tag}`
}

const generateWithAI = () => {
  certBlocks.value = [
    { id: 1, text: 'ДИПЛОМ ПОБЕДИТЕЛЯ', fontSize: 30, fontWeight: '700', color: '#19468D', offsetTop: 8 },
    { id: 2, text: 'Награждается {{full_name}} (группа {{group}})', fontSize: 18, fontWeight: '700', color: '#1E293B', offsetTop: 16 },
    { id: 3, text: 'за высокие результаты и разработку лучшего технического решения в рамках «{{event_title}}» ({{result_detail}})', fontSize: 14, fontWeight: '400', color: '#334155', offsetTop: 12 }
  ]
  selectedIdx.value = 0
  aiPrompt.value = ''
}

const issueAllCertificates = async () => {
  isIssuing.value = true
  try {
    const formData = new FormData()
    formData.append('blocks_json', JSON.stringify(certBlocks.value))
    formData.append(
      'participants_json',
      JSON.stringify(
        props.participants.map((p) => ({
          id: p.id,
          status: p.status,
          result_detail: p.result_detail
        }))
      )
    )
    if (bgFile.value) {
      formData.append('bg_file', bgFile.value)
    }
    if (csvFile.value) {
      formData.append('csv_table', csvFile.value)
    }

    const response = await fetch(`http://localhost:8000/api/events/${props.eventId}/issue-certificates`, {
      method: 'POST',
      body: formData
    })

    if (!response.ok) throw new Error('Ошибка генерации сертификатов')
    const data = await response.json()
    alert(`Готово! Сформировано и отправлено в ЛК студентов: ${data.issued_count} сертификат(ов).`)
    emit('issue-certificates', data)
  } catch (err) {
    console.error(err)
    alert('Не удалось сформировать сертификаты. Проверьте соединение с сервером.')
  } finally {
    isIssuing.value = false
  }
}
</script>

<style scoped>
.mirea-cert-builder {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  color: #1E293B;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.cert-header {
  background: #ffffff;
  border: 1px solid #DEE2E6;
  border-radius: 8px;
  padding: 16px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.cert-header h3 {
  margin: 0 0 4px 0;
  font-size: 18px;
  color: #111827;
}

.subtitle {
  font-size: 13px;
  color: #64748B;
}

.mirea-btn-primary {
  background: #19468D;
  color: #ffffff;
  border: 1px solid #19468D;
  border-radius: 6px;
  padding: 9px 16px;
  font-size: 13.5px;
  font-weight: 500;
  cursor: pointer;
}

.mirea-btn-primary:hover {
  background: #12356E;
}

.mirea-btn-outline {
  background: #ffffff;
  color: #19468D;
  border: 1px solid #CBD5E1;
  border-radius: 5px;
  padding: 6px 12px;
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
}

.mirea-btn-outline:hover {
  background: #EEF3FA;
  border-color: #19468D;
}

.cert-grid {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 16px;
  align-items: start;
}

.cert-designer-card,
.participants-card {
  background: #ffffff;
  border: 1px solid #DEE2E6;
  border-radius: 8px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.designer-toolbar {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding-bottom: 12px;
  border-bottom: 1px solid #E2E8F0;
}

.tool-group {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
}

.file-label {
    display: inline-block;
}

.vars-bar {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
}
.vars-label {
    font-size: 12px;
    font-weight: 600;
    color: #64748B;
}
.var-chip {
    background: #EEF3FA;
    color: #19468D;
    border: 1px solid #CBD5E1;
    border-radius: 4px;
    padding: 3px 8px;
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
}
.var-chip:hover {
    background: #19468D;
    color: #ffffff;
}
    /* Холст сертификата (альбомный A4) */
.cert-canvas {
    background-color: #FAFCFF;
    background-size: cover;
    background-position: center;
    border: 2px solid #19468D;
    border-radius: 6px;
    min-height: 290px;
    padding: 28px 32px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    position: relative;
}
.cert-mirea-watermark {
    position: absolute;
    top: 12px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #94A3B8;
}
.cert-text-block {
    padding: 4px 10px;
    border: 1px dashed transparent;
    border-radius: 4px;
    cursor: pointer;
    max-width: 90%;
    line-height: 1.4;
}
.cert-text-block:hover {
    border-color: #93C5FD;
}
.cert-text-block.selected {
    border-color: #19468D;
    background: rgba(238, 243, 250, 0.7);
}
    /* Редактор выбранной строки */
.block-inspector {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;
}
.inspector-row,
.ai-cert-row {
    display: flex;
    gap: 6px;
    align-items: center;
    flex-wrap: wrap;
}
.flex-1 {
    flex: 1;
    min-width: 160px;
}
.mirea-input,
.mirea-select {
    border: 1px solid #CBD5E1;
    border-radius: 4px;
    padding: 6px 8px;
    font-size: 13px;
    background: #ffffff;
}
.color-input {
    width: 28px;
    height: 28px;
    border: none;
    background: transparent;
    cursor: pointer;
}
.btn-del {
    background: transparent;
    border: none;
    color: #DC2626;
    cursor: pointer;
    font-size: 13px;
    padding: 4px 6px;
}
    /* Ведомость участников справа */
.card-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #E2E8F0;
    padding-bottom: 10px;
}
.card-head h4 {
    margin: 0;
    font-size: 15px;
}
.count-pill {
    background: #EEF3FA;
    color: #19468D;
    font-size: 12px;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 10px;
}
.participants-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
}
.participant-row {
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    background: #F8FAFC;
}
.p-info {
    display: flex;
    flex-direction: column;
    gap: 2px;
}
.p-info strong {
    font-size: 13.5px;
}
.p-info span {
    font-size: 12px;
    color: #64748B;
}
.p-controls {
    display: grid;
    grid-template-columns: 120px 1fr;
    gap: 6px;
}
.mirea-select-sm,
.mirea-input-sm {
    border: 1px solid #CBD5E1;
    border-radius: 4px;
    padding: 5px 8px;
    font-size: 12.5px;
    background: #ffffff;
}
@media (max-width: 960px) {
    .cert-grid {
    grid-template-columns: 1fr;
    }
}
</style>