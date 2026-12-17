<template>
  <div class="mirea-event-page" v-if="event" :style="pageWrapperStyle">
    <!-- Хлебные крошки и заголовок мероприятия -->
    <div class="mirea-page-header">
      <nav class="mirea-breadcrumbs">
        <a href="#" @click.prevent="$emit('back')">Домашняя страница</a>
        <span>/</span>
        <a href="#" @click.prevent="$emit('back')">Мероприятия</a>
        <span>/</span>
        <span class="current">{{ event.title }}</span>
      </nav>
      <div class="mirea-title-row">
        <h1 class="mirea-h1">{{ event.title }}</h1>
        <div class="event-badges">
          <span class="stage-pill" :style="{ color: accentColor, borderColor: accentColor }">
            Этап: {{ event.current_stage }}
          </span>
          <span class="deadline-pill" v-if="event.deadline">Дедлайн: {{ event.deadline }}</span>
        </div>
      </div>

      <!-- Полоса вкладок сверху -->
      <div v-if="navPos !== 'left' && navPos !== 'hidden'" class="mirea-course-tabs">
        <div class="mirea-tabs-list" :style="navPos === 'center' ? { justifyContent: 'center' } : {}">
          <button
            v-for="(tab, idx) in activeTabs"
            :key="tab.id || idx"
            type="button"
            :class="['mirea-course-tab', { active: activeTabIndex === idx }]"
            :style="activeTabIndex === idx ? { color: accentColor, borderBottomColor: accentColor } : {}"
            @click="activeTabIndex = idx"
          >
            {{ tab.title }}
          </button>
        </div>
      </div>
    </div>

    <!-- Обёртка контента (делится на 2 колонки, если вкладки слева) -->
    <div :class="['mirea-content-layout', { 'nav-left-layout': navPos === 'left' }]">
      <!-- Боковое меню вкладок (если выбрано "слева") -->
      <aside v-if="navPos === 'left'" class="mirea-left-tabs">
        <button
          v-for="(tab, idx) in activeTabs"
          :key="tab.id || idx"
          type="button"
          :class="['mirea-left-tab-btn', { active: activeTabIndex === idx }]"
          :style="activeTabIndex === idx ? { backgroundColor: accentColor, color: '#ffffff' } : {}"
          @click="activeTabIndex = idx"
        >
          {{ tab.title }}
        </button>
      </aside>

      <!-- Карточка текущей вкладки со сворачиваемым аккордеоном Moodle -->
      <div class="mirea-section-card" v-if="currentTab">
        <div class="mirea-section-header">
          <div class="mirea-section-title-group">
            <button
              type="button"
              class="mirea-accordion-circle"
              @click="collapsed = !collapsed"
            >
              <svg
                width="14"
                height="14"
                viewBox="0 0 24 24"
                fill="none"
                :stroke="accentColor"
                stroke-width="2.5"
                :style="{ transform: collapsed ? 'rotate(-90deg)' : 'rotate(0deg)', transition: 'transform 0.2s' }"
              >
                <polyline points="6 9 12 15 18 9"></polyline>
              </svg>
            </button>
            <h2 class="mirea-section-heading">{{ currentTab.title }}</h2>
          </div>
        </div>

        <div v-show="!collapsed" class="mirea-section-body">
          <div
            v-for="el in currentTab.elements"
            :key="el.id"
            class="mirea-rendered-block"
            :style="computeStyle(el)"
          >
            <!-- 1. КОНТЕЙНЕР БЛОК (DIV) С ВЛОЖЕННЫМИ ЭЛЕМЕНТАМИ -->
            <div v-if="el.type === 'block'">
              <p v-if="el.props?.text" class="block-text mb-8">{{ el.props.text }}</p>

              <div
                v-if="el.children && el.children.length"
                :style="{
                  display: 'flex',
                  flexDirection: el.props?.direction || 'column',
                  gap: (el.props?.gap || 12) + 'px'
                }"
              >
                <div
                  v-for="child in el.children"
                  :key="child.id"
                  class="mirea-rendered-child"
                  :style="computeStyle(child)"
                >
                  <p v-if="child.type === 'text'" class="block-text">{{ child.props?.text }}</p>

                  <div v-else-if="child.type === 'input'" class="field-box">
                    <label class="field-label">{{ child.props?.label }}</label>
                    <input
                      v-if="child.props?.systemField === 'full_name' || child.props?.systemField === 'group_or_dept'"
                      type="text"
                      class="mirea-input readonly-auto"
                      :value="child.props.systemField === 'full_name' ? currentUser?.full_name : currentUser?.group_or_dept"
                      readonly
                    />
                    <div v-else-if="child.props?.systemField === 'team_members'" class="team-selector">
                      <input v-model="formState.team_name" type="text" class="mirea-input mb-8" :disabled="!!existingRegistration" placeholder="Название команды..." />
                      <div class="sdo-students-pick" v-if="availableStudents.length">
                        <span class="sub-hint">Пригласить студентов из базы СДО:</span>
                        <div class="chips-row">
                          <label v-for="st in availableStudents" :key="st.id" class="student-check-chip">
                            <input type="checkbox" :value="st.id" v-model="formState.invited_user_ids" :disabled="!!existingRegistration" />
                            {{ st.full_name.split(' ')[0] }} {{ st.full_name.split(' ')[1]?.[0] }}. ({{ st.group_or_dept }})
                          </label>
                        </div>
                      </div>
                      <input v-model="formState.external_team_info" type="text" class="mirea-input mt-8" :disabled="!!existingRegistration" placeholder="Участники не из МИРЭА (ФИО, вуз — если есть)..." />
                    </div>
                    <input
                      v-else-if="child.props?.bindingType === 'system_db'"
                      v-model="formState[child.props.systemField]"
                      :disabled="!!existingRegistration"
                      :type="child.props.inputType || 'text'"
                      class="mirea-input"
                      :placeholder="child.props?.placeholder"
                    />
                    <textarea
                      v-else-if="child.props?.inputType === 'textarea'"
                      v-model="customJsonState[child.props.jsonKey]"
                      rows="4"
                      class="mirea-input"
                      :placeholder="child.props?.placeholder"
                    ></textarea>
                    <input
                      v-else
                      v-model="customJsonState[child.props.jsonKey]"
                      :type="child.props?.inputType || 'text'"
                      class="mirea-input"
                      :placeholder="child.props?.placeholder"
                    />
                  </div>

                  <div v-else-if="child.type === 'button'">
                    <button
                      type="button"
                      class="mirea-submit-btn"
                      :style="{ backgroundColor: child.style?.backgroundColor || accentColor, color: child.style?.color || '#ffffff', borderRadius: (child.style?.borderRadius ?? 6) + 'px' }"
                      @click="handleSubmit"
                    >
                      {{ child.props?.text || 'Отправить' }}
                    </button>
                  </div>

                  <div v-else-if="child.type === 'document'" class="resource-row">
                    <span class="pdf-badge">PDF</span>
                    <a :href="child.props?.url || '#'" target="_blank" class="mirea-link">{{ child.props?.text || 'Документ.pdf' }}</a>
                  </div>

                  <div v-else-if="child.type === 'img'">
                    <img v-if="child.props?.url" :src="child.props.url" alt="" style="max-width: 100%; border-radius: 6px;" />
                  </div>

                  <div v-else-if="child.type === 'link'" class="resource-row">
                    <span class="url-badge">URL</span>
                    <a :href="child.props?.url || '#'" target="_blank" class="mirea-link">{{ child.props?.text || child.props?.url }}</a>
                  </div>
                </div>
              </div>
            </div>

            <!-- 2. Текст -->
            <p v-else-if="el.type === 'text'" class="block-text">
              {{ el.props?.text }}
            </p>

            <!-- 3. Интерактивное поле формы -->
            <div v-else-if="el.type === 'input'" class="field-box">
              <label class="field-label">{{ el.props?.label }}</label>
              <input
                v-if="el.props?.systemField === 'full_name' || el.props?.systemField === 'group_or_dept'"
                type="text"
                class="mirea-input readonly-auto"
                :value="el.props.systemField === 'full_name' ? currentUser?.full_name : currentUser?.group_or_dept"
                readonly
              />
              <div v-else-if="el.props?.systemField === 'team_members'" class="team-selector">
                <input v-model="formState.team_name" type="text" class="mirea-input mb-8" :disabled="!!existingRegistration" placeholder="Название команды..." />
                <div class="sdo-students-pick" v-if="availableStudents.length">
                  <span class="sub-hint">Пригласить студентов из базы СДО:</span>
                  <div class="chips-row">
                    <label v-for="st in availableStudents" :key="st.id" class="student-check-chip">
                      <input type="checkbox" :value="st.id" v-model="formState.invited_user_ids" :disabled="!!existingRegistration" />
                      {{ st.full_name.split(' ')[0] }} {{ st.full_name.split(' ')[1]?.[0] }}. ({{ st.group_or_dept }})
                    </label>
                  </div>
                </div>
                <input
                  v-model="formState.external_team_info"
                  type="text"
                  :disabled="!!existingRegistration"
                  class="mirea-input mt-8"
                  placeholder="Участники не из МИРЭА (ФИО, вуз — если есть)..."
                />
              </div>

              <!-- Системные телефон / почта / название -->
              <input
                v-else-if="el.props?.bindingType === 'system_db'"
                v-model="formState[el.props.systemField]"
                :disabled="!!existingRegistration"
                :type="el.props.inputType || 'text'"
                class="mirea-input"
                :placeholder="el.props?.placeholder"
              />

              <!-- Кастомные поля (улетают в submissions_json) -->
              <textarea
                v-else-if="el.props?.inputType === 'textarea'"
                v-model="customJsonState[el.props.jsonKey]"
                rows="4"
                class="mirea-input"
                :placeholder="el.props?.placeholder"
              ></textarea>
              <input
                v-else
                v-model="customJsonState[el.props.jsonKey]"
                :type="el.props?.inputType || 'text'"
                class="mirea-input"
                :placeholder="el.props?.placeholder"
              />
            </div>

            <!-- 4. Кнопка отправки -->
            <div v-else-if="el.type === 'button'">
              <button
                type="button"
                class="mirea-submit-btn"
                :style="{
                  backgroundColor: el.style?.backgroundColor || accentColor,
                  color: el.style?.color || '#ffffff',
                  borderRadius: (el.style?.borderRadius ?? 6) + 'px'
                }"
                @click="handleSubmit"
              >
                {{ el.props?.text || 'Отправить' }}
              </button>
            </div>

            <!-- 5. Документ PDF -->
            <div v-else-if="el.type === 'document'" class="resource-row">
              <span class="pdf-badge">PDF</span>
              <a :href="el.props?.url || '#'" target="_blank" class="mirea-link">
                {{ el.props?.text || 'Положение_о_мероприятии.pdf' }}
              </a>
            </div>

            <!-- 6. Картинка -->
            <div v-else-if="el.type === 'img'">
              <img v-if="el.props?.url" :src="el.props.url" alt="" style="max-width: 100%; border-radius: 6px;" />
            </div>

            <!-- 7. Внешняя ссылка -->
            <div v-else-if="el.type === 'link'" class="resource-row">
              <span class="url-badge">URL</span>
              <a :href="el.props?.url || '#'" target="_blank" class="mirea-link">
                {{ el.props?.text || el.props?.url }}
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>



<script setup>
import { ref, computed, watch } from 'vue'

const props = defineProps({
  event: { type: Object, required: true },
  currentUser: {
    type: Object,
    default: () => ({
      id: 1,
      full_name: 'Иванов Алексей Сергеевич',
      group_or_dept: 'ИКБО-01-23',
      email: 'ivanov@edu.mirea.ru'
    })
  },
  allUsers: { type: Array, default: () => new Array() },
  existingRegistration: { type: Object, default: null }
})

const emit = defineEmits(['submit-registration', 'update-submissions', 'back'])

const activeTabIndex = ref(0)
const collapsed = ref(false)

const formState = ref({
  team_name: '',
  phone: '',
  email: props.currentUser?.email || '',
  invited_user_ids: new Array(),
  external_team_info: ''
})
const customJsonState = ref({})

// Заявка уже подана: показываем сохранённые ответы. Дальше форма обновляет их, а не подаёт заявку заново.
watch(
  () => props.existingRegistration,
  (reg) => {
    if (!reg) return
    customJsonState.value = { ...(reg.submissions_json || {}), ...customJsonState.value }
    formState.value.team_name = reg.team_name || ''
    formState.value.phone = reg.phone || ''
    formState.value.email = reg.email || ''
    formState.value.external_team_info = reg.external_team_info || ''
    formState.value.invited_user_ids = (reg.members || []).map((m) => m.user_id)
  },
  { immediate: true }
)

// Безопасно распаковываем structure_json (на случай если SQLite отдал строку или объект)
const parsedStructure = computed(() => {
  let raw = props.event?.structure_json
  if (!raw) return null
  let attempts = 0
  while (typeof raw === 'string' && attempts < 3) {
    try {
      raw = JSON.parse(raw)
    } catch (e) {
      return null
    }
    attempts++
  }
  return typeof raw === 'object' ? raw : null
})

const parseCustomCss = (cssString) => {
  if (!cssString) return {}
  const styleObj = {}
  cssString.split(';').forEach((rule) => {
    const [prop, val] = rule.split(':')
    if (prop && val) {
      styleObj[prop.trim()] = val.trim()
    }
  })
  return styleObj
}

const pageStyle = computed(() => parsedStructure.value?.pageStyle || {})
const accentColor = computed(() => pageStyle.value.accentColor || '#19468D')
const navPos = computed(() => pageStyle.value.navPosition || 'top')

const pageWrapperStyle = computed(() => ({
  backgroundColor: pageStyle.value.backgroundColor || 'transparent',
  backgroundImage: pageStyle.value.backgroundImage ? `url(${pageStyle.value.backgroundImage})` : 'none',
  backgroundSize: 'cover',
  backgroundPosition: 'center',
  padding: pageStyle.value.backgroundColor ? '20px' : '0',
  borderRadius: '12px',
  ...parseCustomCss(pageStyle.value.customCss)
}))

const activeTabs = computed(() => {
  if (parsedStructure.value?.tabs?.length) {
    return parsedStructure.value.tabs
  }
  return [
    {
      id: 'default_tab',
      title: 'Общее',
      elements: [
        {
          id: 'def_1',
          type: 'block',
          name: 'Описание мероприятия',
          props: { text: props.event?.description },
          style: { backgroundColor: '#f8fafc', padding: 16, borderRadius: 8 }
        },
        {
          id: 'def_2',
          type: 'input',
          name: 'Телефон',
          props: {
            label: 'Контактный телефон',
            inputType: 'tel',
            bindingType: 'system_db',
            systemField: 'phone',
            placeholder: '+7 (___) ___-__-__'
          },
          style: { backgroundColor: '#ffffff', padding: 12, borderRadius: 6 }
        },
        {
          id: 'def_3',
          type: 'button',
          name: 'Запись',
          props: { text: 'Зарегистрироваться на мероприятие' },
          style: { backgroundColor: '#19468D', color: '#ffffff' }
        }
      ]
    }
  ]
})

const currentTab = computed(() => activeTabs.value[activeTabIndex.value])

const availableStudents = computed(() => {
  return props.allUsers.filter((u) => u.role === 'student' && u.id !== props.currentUser?.id)
})

const computeStyle = (el) => {
  const base =
    el.type === 'button'
      ? { padding: '4px 0', backgroundColor: 'transparent' }
      : {
          backgroundColor: el.style?.backgroundColor || '#ffffff',
          color: el.style?.color || '#1E293B',
          borderRadius: (el.style?.borderRadius ?? 8) + 'px',
          padding: (el.style?.padding ?? 14) + 'px',
          fontSize: (el.style?.fontSize ?? 14) + 'px',
          fontWeight: el.style?.fontWeight || '400'
        }
  return {
    ...base,
    ...parseCustomCss(el.customCss)
  }
}

const handleSubmit = () => {
  if (props.existingRegistration) {
    emit('update-submissions', {
      registrationId: props.existingRegistration.id,
      submissions_json: customJsonState.value
    })
    return
  }
  emit('submit-registration', {
    user_id: props.currentUser.id,
    event_id: props.event.id,
    team_name: formState.value.team_name || null,
    phone: formState.value.phone || null,
    email: formState.value.email || null,
    invited_user_ids: formState.value.invited_user_ids,
    external_team_info: formState.value.external_team_info || null,
    submissions_json: customJsonState.value
  })
}
</script>


<style scoped>
.mirea-event-page {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  color: #1E293B;
}

.mirea-page-header {
  margin-bottom: 20px;
}

.mirea-breadcrumbs {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #64748B;
  margin-bottom: 10px;
}

.mirea-breadcrumbs a {
  color: #1D56B3;
  text-decoration: none;
}

.mirea-breadcrumbs a:hover {
  text-decoration: underline;
}

.mirea-title-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}

.mirea-h1 {
  margin: 0;
  font-size: 26px;
  font-weight: 700;
  color: #111827;
}

.event-badges {
  display: flex;
  gap: 8px;
}

.stage-pill {
  background: #EEF3FA;
  color: #19468D;
  font-size: 13px;
  font-weight: 600;
  padding: 5px 12px;
  border-radius: 6px;
  border: 1px solid #CBD5E1;
}

.deadline-pill {
  background: #F8FAFC;
  color: #475569;
  font-size: 13px;
  font-weight: 500;
  padding: 5px 12px;
  border-radius: 6px;
  border: 1px solid #E2E8F0;
}

.mirea-course-tabs {
  border-bottom: 1px solid #DEE2E6;
}

.mirea-tabs-list {
  display: flex;
  gap: 4px;
  overflow-x: auto;
}

.mirea-course-tab {
  background: transparent;
  border: none;
  border-bottom: 3px solid transparent;
  padding: 12px 16px;
  font-size: 14.5px;
  font-weight: 500;
  color: #475569;
  cursor: pointer;
}

.mirea-course-tab.active {
  color: #19468D;
  font-weight: 600;
  border-bottom-color: #19468D;
}

.mirea-section-card {
  background: #ffffff;
  border: 1px solid #DEE2E6;
  border-radius: 12px;
  padding: 20px 24px;
}

.mirea-section-header {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.mirea-section-title-group {
  display: flex;
  align-items: center;
  gap: 12px;
}

.mirea-accordion-circle {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #EEF3FA;
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.mirea-section-heading {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
}

.mirea-section-body {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.mirea-rendered-block {
  border: 1px solid #E2E8F0;
}

.block-title {
  font-size: 15px;
  font-weight: 600;
  color: #19468D;
  margin-bottom: 6px;
}

.block-text {
  margin: 0;
  line-height: 1.55;
}

.field-box {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field-label {
  font-size: 14px;
  font-weight: 600;
  color: #1E293B;
}

.mirea-input {
  width: 100%;
  box-sizing: border-box;
  border: 1px solid #CBD5E1;
  border-radius: 6px;
  padding: 9px 12px;
  font-size: 14px;
  font-family: inherit;
}

.mirea-input.readonly-auto {
  background: #F1F5F9;
  color: #475569;
  font-weight: 500;
}

.sdo-students-pick {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-top: 4px;
}

.sub-hint {
  font-size: 12.5px;
  color: #64748B;
}

.chips-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.student-check-chip {
  display: flex;
  align-items: center;
  gap: 6px;
  background: #EEF3FA;
  border: 1px solid #CBD5E1;
  padding: 5px 10px;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
}

.mirea-submit-btn {
  border: none;
  border-radius: 6px;
  padding: 10px 20px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}

.resource-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.pdf-badge {
  background: #DC2626;
  color: #ffffff;
  font-size: 11px;
  font-weight: 700;
  padding: 3px 7px;
  border-radius: 4px;
}

.url-badge {
  background: #19468D;
  color: #ffffff;
  font-size: 11px;
  font-weight: 700;
  padding: 3px 7px;
  border-radius: 4px;
}

.mirea-link {
  color: #1D56B3;
  text-decoration: none;
  font-weight: 500;
}

.mb-8 { margin-bottom: 8px; }
.mt-8 { margin-top: 8px; }

.mirea-content-layout.nav-left-layout {
  display: grid;
  grid-template-columns: 220px 1fr;
  gap: 18px;
  align-items: start;
}

.mirea-left-tabs {
  background: #ffffff;
  border: 1px solid #DEE2E6;
  border-radius: 10px;
  padding: 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.mirea-left-tab-btn {
  text-align: left;
  padding: 10px 14px;
  border: none;
  border-radius: 7px;
  background: transparent;
  font-size: 14px;
  font-weight: 500;
  color: #334155;
  cursor: pointer;
}

.mirea-left-tab-btn:hover {
  background: #F1F5F9;
}

</style>
