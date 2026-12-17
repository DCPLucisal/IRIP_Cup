<template>
  <div class="builder-root">
    <!-- Верхняя панель управления конструктором -->
    <div class="builder-topbar">
      <div class="topbar-left">
        <input
          v-model="eventTitle"
          :style="titleError ? { borderColor: '#dc2626', backgroundColor: '#fef2f2' } : {}"
          class="event-title-input"
          :placeholder="titleError ? 'Необходимо ввести название!' : 'Название мероприятия'"
        />
      </div>
      <div class="topbar-actions">
        <button type="button" class="btn-outline" @click="previewMode = !previewMode">
          {{ previewMode ? 'Режим редактора' : 'Предпросмотр сайта' }}
        </button>
        <button type="button" class="btn-outline" @click="emitSave('draft')">
          Сохранить черновик
        </button>
        <button type="button" class="btn-primary" @click="emitSave('published')">
          Опубликовать
        </button>
      </div>

    </div>

    <!-- Основная 3-колоночная рабочая область -->
    <div :class="['builder-workspace', { 'is-preview': previewMode }]">
      <!-- ЛЕВАЯ КОЛОНКА: Элементы, Вкладки и Шаблоны -->
      <aside v-if="!previewMode" class="panel-card">
        <nav class="seg-tabs">
          <button
            type="button"
            :class="{ active: leftTab === 'elements' }"
            @click="leftTab = 'elements'"
          >
            Элементы
          </button>
          <button
            type="button"
            :class="{ active: leftTab === 'tabs' }"
            @click="leftTab = 'tabs'"
          >
            Вкладки
          </button>
          <button
            type="button"
            :class="{ active: leftTab === 'presets' }"
            @click="leftTab = 'presets'"
          >
            Пресеты
          </button>
        </nav>

        <!-- 1. Элементы и дерево слоёв -->
        <div v-if="leftTab === 'elements'" class="panel-body">
          <div class="target-hint" v-if="selectedBlockContainer">
            Добавление внутрь: <strong>{{ selectedBlockContainer.name }}</strong>
            <button type="button" class="link-reset" @click="selectedId = null">в корень</button>
          </div>
          <div class="subhead" v-else>Добавить на страницу</div>

          <div class="tools-grid">
            <button type="button" class="tool-btn" @click="addElement('block')">
              <img v-if="elementIcons.block" :src="elementIcons.block" alt="" />
              <span>Блок (div)</span>
            </button>
            <button type="button" class="tool-btn" @click="addElement('text')">
              <span class="ico-aa">Aa</span>
              <span>Текст</span>
            </button>
            <button type="button" class="tool-btn" @click="addElement('input')">
              <img v-if="elementIcons.input" :src="elementIcons.input" alt="" />
              <span>Поле формы</span>
            </button>
            <button type="button" class="tool-btn" @click="addElement('button')">
              <img v-if="elementIcons.button" :src="elementIcons.button" alt="" />
              <span>Кнопка</span>
            </button>
            <button type="button" class="tool-btn" @click="addElement('document')">
              <img v-if="elementIcons.document" :src="elementIcons.document" alt="" />
              <span>Документ</span>
            </button>
            <button type="button" class="tool-btn" @click="addElement('img')">
              <img v-if="elementIcons.img" :src="elementIcons.img" alt="" />
              <span>Картинка</span>
            </button>
            <button type="button" class="tool-btn" @click="addElement('link')">
              <img v-if="elementIcons.link" :src="elementIcons.link" alt="" />
              <span>Ссылка</span>
            </button>
          </div>

          <div class="divider"></div>
          <div class="subhead">Слои вкладки «{{ currentTab?.title }}»</div>

          <div class="layers-tree" v-if="currentTab">
            <template v-for="(el, idx) in currentTab.elements" :key="el.id">
              <!-- Родительский элемент -->
              <div
                :class="['layer-item', { active: selectedId === el.id }]"
                @click="selectedId = el.id"
              >
                <span class="layer-name">{{ el.name }}</span>
                <div class="layer-btns" @click.stop>
                  <button type="button" :disabled="idx === 0" @click="moveRootElement(idx, -1)">↑</button>
                  <button type="button" :disabled="idx === currentTab.elements.length - 1" @click="moveRootElement(idx, 1)">↓</button>
                  <button type="button" class="danger" @click="removeElementById(el.id)">✕</button>
                </div>
              </div>

              <!-- Вложенные элементы внутри Блока (div) -->
              <div
                v-for="child in el.children || []"
                :key="child.id"
                :class="['layer-item is-child', { active: selectedId === child.id }]"
                @click="selectedId = child.id"
              >
                <span class="child-arrow">↳</span>
                <span class="layer-name">{{ child.name }}</span>
                <div class="layer-btns" @click.stop>
                  <button type="button" class="danger" @click="removeElementById(child.id)">✕</button>
                </div>
              </div>
            </template>
          </div>
        </div>

        <!-- 2. Вкладки (Страницы микросайта) -->
        <div v-if="leftTab === 'tabs'" class="panel-body">
          <div class="btn-pair">
            <button type="button" class="btn-outline" @click="createTab">+ Вкладка</button>
            <button type="button" class="btn-outline" @click="groupSelectedTabs">В группу</button>
          </div>
          <div class="layers-tree">
            <div
              v-for="(tab, idx) in structure.tabs"
              :key="tab.id"
              :class="['layer-item', { active: activeTabIndex === idx }]"
              @click="selectTab(idx)"
            >
              <input type="checkbox" v-model="tab.selectedForGroup" @click.stop />
              <input v-model="tab.title" class="inline-tab-edit" @click.stop />
              <span v-if="tab.groupName" class="group-pill">{{ tab.groupName }}</span>
              <button
                v-if="structure.tabs.length > 1"
                type="button"
                class="danger-icon"
                @click.stop="removeTab(idx)"
              >✕</button>
            </div>
          </div>
        </div>

        <!-- 3. Пресеты страниц и шаблоны блоков -->
        <div v-if="leftTab === 'presets'" class="panel-body">
          <div class="subhead">Пресеты страниц</div>
          <div class="presets-stack">
            <button type="button" class="preset-card" @click="applyPagePreset('hackathon_landing')">
              <strong>Лендинг хакатона</strong>
              <span>Баннер, тайминг, треки и блок регистрации</span>
            </button>
            <button type="button" class="preset-card" @click="applyPagePreset('registration')">
              <strong>Страница регистрации</strong>
              <span>Автополя СДО, команда, телефон и почта</span>
            </button>
            <button type="button" class="preset-card" @click="applyPagePreset('declaration')">
              <strong>Вкладка «Декларация»</strong>
              <span>Паспорт проекта, User Cases и стек</span>
            </button>
          </div>

          <div class="divider"></div>
          <div class="subhead">Шаблоны блоков (div)</div>
          <div class="presets-stack">
            <button type="button" class="preset-card" @click="insertBlockTemplate('two_cols_info')">
              <strong>+ Двухколоночный блок</strong>
              <span>Контейнер в 2 колонки с описанием и условиями</span>
            </button>
            <button type="button" class="preset-card" @click="insertBlockTemplate('solution_submit')">
              <strong>+ Блок сдачи решения</strong>
              <span>Ссылка на GitHub и загрузка презентации</span>
            </button>
          </div>
        </div>
      </aside>

      <!-- ЦЕНТРАЛЬНАЯ КОЛОНКА: Свободный холст микросайта -->
      <main class="canvas-col">
        <div
          :class="['microsite-canvas', `nav-${structure.pageStyle.navPosition}`]"
          :style="computePageStyle"
          @click.self="selectedId = null"
        >
          <!-- Навигация вкладок микросайта -->
          <nav
            v-if="structure.pageStyle.navPosition !== 'hidden'"
            :class="['microsite-nav', `pos-${structure.pageStyle.navPosition}`]"
          >
            <div class="site-brand-label">{{ eventTitle }}</div>
            <div class="site-nav-links">
              <button
                v-for="(tab, idx) in structure.tabs"
                :key="tab.id"
                type="button"
                :class="['site-nav-btn', { active: activeTabIndex === idx }]"
                :style="activeTabIndex === idx ? { backgroundColor: structure.pageStyle.accentColor, color: '#ffffff' } : {}"
                @click.stop="selectTab(idx)"
              >
                {{ tab.title }}
              </button>
            </div>
          </nav>

          <!-- Рабочая область элементов выбранной вкладки -->
          <div class="microsite-content" @click.self="selectedId = null">
            <div
              v-for="el in currentTab?.elements || []"
              :key="el.id"
              :class="['site-el', { selected: !previewMode && selectedId === el.id, 'is-container': el.type === 'block' }]"
              :style="computeElementStyle(el)"
              @click.stop="!previewMode && (selectedId = el.id)"
            >
              <span v-if="!previewMode && selectedId === el.id" class="el-tag">{{ el.name }}</span>

              <!-- 1. КОНТЕЙНЕР БЛОК (DIV) С ВЛОЖЕННЫМИ ЭЛЕМЕНТАМИ -->
              <template v-if="el.type === 'block'">
                <p v-if="el.props.text" class="block-lead">{{ el.props.text }}</p>

                <div
                  class="block-children-grid"
                  :style="{
                    display: 'flex',
                    flexDirection: el.props.direction || 'column',
                    gap: (el.props.gap || 12) + 'px'
                  }"
                >
                  <div
                    v-for="child in el.children || []"
                    :key="child.id"
                    :class="['site-el child-el', { selected: !previewMode && selectedId === child.id }]"
                    :style="computeElementStyle(child)"
                    @click.stop="!previewMode && (selectedId = child.id)"
                  >
                    <span v-if="!previewMode && selectedId === child.id" class="el-tag">{{ child.name }}</span>
                    <p v-if="child.type === 'text'" class="el-text">{{ child.props.text }}</p>
                    <div v-else-if="child.type === 'input'" class="el-field">
                      <label>{{ child.props.label }}</label>
                      <input :type="child.props.inputType" :placeholder="child.props.placeholder" :disabled="!previewMode" />
                    </div>
                    <button
                      v-else-if="child.type === 'button'"
                      type="button"
                      class="el-btn"
                      :style="{ backgroundColor: child.style.backgroundColor, color: child.style.color, borderRadius: child.style.borderRadius + 'px' }"
                    >
                      {{ child.props.text }}
                    </button>
                    <div v-else-if="child.type === 'document'" class="el-doc">
                      [Файл] {{ child.props.text || 'Документ.pdf' }}
                    </div>
                    <div v-else-if="child.type === 'img'" class="el-img-box">
                      <img v-if="child.props.url" :src="sanitizeUrl(child.props.url)" alt="" />
                      <span v-else>Изображение</span>
                    </div>
                    <a
                      v-else-if="el.type === 'link'"
                      :href="sanitizeUrl(el.props.url)"
                      target="_blank"
                      rel="noopener noreferrer"
                      class="el-link"
                    >
                      {{ el.props.text || el.props.url || 'Ссылка' }}
                    </a>
                  </div>
                  <div v-if="!previewMode && !(el.children && el.children.length)" class="empty-div-hint">
                    Пустой контейнер (div). Выделите его и добавьте элементы слева.
                  </div>
                </div>
              </template>

              <!-- 2. ТЕКСТ -->
              <p v-else-if="el.type === 'text'" class="el-text">{{ el.props.text }}</p>

              <!-- 3. ПОЛЕ ФОРМЫ -->
              <div v-else-if="el.type === 'input'" class="el-field">
                <div class="field-top">
                  <label>{{ el.props.label }}</label>
                  <span v-if="!previewMode" class="bind-pill">
                    {{ el.props.bindingType === 'system_db' ? `БД: ${el.props.systemField}` : `JSON: ${el.props.jsonKey}` }}
                  </span>
                </div>
                <textarea v-if="el.props.inputType === 'textarea'" rows="3" :placeholder="el.props.placeholder" :disabled="!previewMode"></textarea>
                <select v-else-if="el.props.inputType === 'select'" :disabled="!previewMode">
                  <option>{{ el.props.placeholder || 'Выберите вариант...' }}</option>
                </select>
                <input v-else :type="el.props.inputType" :placeholder="el.props.placeholder" :disabled="!previewMode" />
              </div>

              <!-- 4. КНОПКА -->
              <div v-else-if="el.type === 'button'">
                <button
                  type="button"
                  class="el-btn"
                  :style="{ backgroundColor: el.style.backgroundColor, color: el.style.color, borderRadius: el.style.borderRadius + 'px' }"
                >
                  {{ el.props.text }}
                </button>
              </div>

              <!-- 5. ДОКУМЕНТ -->
              <div v-else-if="el.type === 'document'" class="el-doc">
                [Файл] {{ el.props.text || 'Положение_мероприятия.pdf' }}
              </div>

              <!-- 6. КАРТИНКА / БАННЕР -->
              <div v-else-if="el.type === 'img'" class="el-img-box">
                <img v-if="el.props.url" :src="sanitizeUrl(el.props.url)" alt="" />
                <span v-else>Баннер / Изображение (укажите URL справа)</span>
              </div>

              <!-- 7. ССЫЛКА -->
              <a
                v-else-if="el.type === 'link'"
                :href="sanitizeUrl(el.props.url)"
                target="_blank"
                rel="noopener noreferrer"
                class="el-link"
              >
                {{ el.props.text || el.props.url || 'Ссылка' }}
              </a>
            </div>

            <div v-if="!currentTab?.elements?.length" class="empty-page-hint">
              Страница пуста. Добавьте Блок (div) или готовый пресет из левой панели.
            </div>
          </div>
        </div>
      </main>

      <!-- ПРАВАЯ КОЛОНКА: Инспектор (Настройки страницы ИЛИ Выбранного элемента) -->
      <aside v-if="!previewMode" class="panel-card">
        <div class="inspector-head">
          <h4>{{ selectedElement ? `Элемент: ${selectedElement.name}` : 'Настройки страницы' }}</h4>
          <button v-if="selectedElement" type="button" class="link-reset" @click="selectedId = null">
            К странице
          </button>
        </div>

        <!-- РЕЖИМ 1: Настройки выбранного элемента -->
        <div v-if="selectedElement" class="panel-body">
          <div class="field-group">
            <label>Название слоя</label>
            <input v-model="selectedElement.name" class="ctrl-input" />
          </div>

          <div v-if="selectedElement.type === 'block'" class="field-group box-light">
            <label>Расположение элементов внутри блока</label>
            <select v-model="selectedElement.props.direction" class="ctrl-input">
              <option value="column">Вертикально (в столбец)</option>
              <option value="row">Горизонтально (в ряд / колонки)</option>
            </select>
            <label class="mt-6">Отступ между элементами: {{ selectedElement.props.gap || 12 }}px</label>
            <input type="range" min="4" max="32" v-model="selectedElement.props.gap" class="ctrl-range" />
            <label class="mt-6">Вводный текст блока (необязательно)</label>
            <input v-model="selectedElement.props.text" class="ctrl-input" />
          </div>

          <div v-if="['text', 'button', 'link', 'document'].includes(selectedElement.type)" class="field-group">
            <label>Текст / Подпись</label>
            <textarea v-model="selectedElement.props.text" rows="2" class="ctrl-input"></textarea>
          </div>

          <div v-if="['link', 'img', 'document'].includes(selectedElement.type)" class="field-group">
            <label>URL-адрес</label>
            <input v-model="selectedElement.props.url" class="ctrl-input" placeholder="https://..." />
          </div>

          <div v-if="selectedElement.type === 'text'" class="field-group">
            <label>Размер шрифта: {{ selectedElement.style.fontSize }}px</label>
            <input type="range" min="12" max="36" v-model="selectedElement.style.fontSize" class="ctrl-range" />
            <label class="mt-6">Жирность</label>
            <select v-model="selectedElement.style.fontWeight" class="ctrl-input">
              <option value="400">Обычный (400)</option>
              <option value="600">Полужирный (600)</option>
              <option value="700">Жирный (700)</option>
            </select>
          </div>

          <div v-if="selectedElement.type === 'input'" class="field-group box-light">
            <label>Заголовок поля</label>
            <input v-model="selectedElement.props.label" class="ctrl-input" />
            <label class="mt-6">Подсказка</label>
            <input v-model="selectedElement.props.placeholder" class="ctrl-input" />
            <label class="mt-6">Тип поля</label>
            <select v-model="selectedElement.props.inputType" class="ctrl-input">
              <option value="text">Текст (text)</option>
              <option value="textarea">Многострочный текст</option>
              <option value="tel">Телефон</option>
              <option value="email">Email</option>
              <option value="select">Список</option>
              <option value="file">Файл</option>
              <option value="url">Ссылка</option>
            </select>
            <label class="mt-6">Куда сохранять</label>
            <select v-model="selectedElement.props.bindingType" class="ctrl-input">
              <option value="system_db">Стандартная регистрация (БД СДО)</option>
              <option value="custom_json">Дополнительное поле (JSON)</option>
            </select>
            <template v-if="selectedElement.props.bindingType === 'system_db'">
              <label class="mt-6">Поле профиля СДО</label>
              <select v-model="selectedElement.props.systemField" class="ctrl-input">
                <option value="full_name">ФИО участника (авто)</option>
                <option value="group_or_dept">Группа (авто)</option>
                <option value="team_members">Команда (БД + внешние)</option>
                <option value="team_name">Название команды</option>
                <option value="phone">Телефон</option>
                <option value="email">Email</option>
              </select>
            </template>
            <template v-else>
              <label class="mt-6">Ключ в JSON</label>
              <input v-model="selectedElement.props.jsonKey" class="ctrl-input" placeholder="user_cases" />
            </template>
          </div>

          <div class="divider"></div>
          <div class="subhead">Оформление элемента</div>
          <div class="row-between">
            <span>Фон блока</span>
            <input type="color" v-model="selectedElement.style.backgroundColor" />
          </div>
          <div class="row-between">
            <span>Цвет текста</span>
            <input type="color" v-model="selectedElement.style.color" />
          </div>
          <label>Скругление: {{ selectedElement.style.borderRadius }}px</label>
          <input type="range" min="0" max="24" v-model="selectedElement.style.borderRadius" class="ctrl-range" />
          <label>Отступы внутри: {{ selectedElement.style.padding }}px</label>
          <input type="range" min="0" max="36" v-model="selectedElement.style.padding" class="ctrl-range" />

          <div class="divider"></div>
          <div class="subhead">Свой CSS и ИИ-генерация</div>
          <textarea
            v-model="selectedElement.customCss"
            rows="3"
            class="ctrl-input code-font"
            placeholder="border: 1px solid #cbd5e1; box-shadow: 0 4px 12px rgba(0,0,0,0.06);"
          ></textarea>
        </div>

        <!-- РЕЖИМ 2: Глобальные настройки микросайта (когда элемент не выбран) -->
        <div v-else class="panel-body">
          <div class="subhead">Внешний вид микросайта</div>
          <div class="row-between">
            <span>Фон страницы</span>
            <input type="color" v-model="structure.pageStyle.backgroundColor" />
          </div>
          <div class="row-between">
            <span>Акцентный цвет</span>
            <input type="color" v-model="structure.pageStyle.accentColor" />
          </div>
          <div class="field-group">
            <label>Фоновое изображение (URL)</label>
            <input v-model="structure.pageStyle.backgroundImage" class="ctrl-input" placeholder="https://..." />
          </div>
          <div class="field-group">
            <label>Расположение меню вкладок</label>
            <select v-model="structure.pageStyle.navPosition" class="ctrl-input">
              <option value="top">Сверху (шапка сайта)</option>
              <option value="left">Слева (боковое меню)</option>
              <option value="center">По центру (переключатель)</option>
              <option value="hidden">Скрыть меню (одностраничник)</option>
            </select>
          </div>
          <div class="field-group">
            <label>Глобальный CSS страницы</label>
            <textarea
              v-model="structure.pageStyle.customCss"
              rows="4"
              class="ctrl-input code-font"
              placeholder="max-width: 1100px; margin: 0 auto;"
            ></textarea>
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import blockIcon from '../assets/block_element.png'
import buttonIcon from '../assets/button_element.png'
import documentIcon from '../assets/document_element.png'
import imgIcon from '../assets/img_element.png'
import inputIcon from '../assets/input_element.png'
import linkIcon from '../assets/link_element.png'

const props = defineProps({
  initialEvent: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['publish'])

const elementIcons = {
  block: blockIcon,
  button: buttonIcon,
  document: documentIcon,
  img: imgIcon,
  input: inputIcon,
  link: linkIcon
}

const leftTab = ref('elements')
const previewMode = ref(false)
const eventTitle = ref('')
const aiStylePrompt = ref('')

const structure = ref({
  pageStyle: {
    backgroundColor: '#ffffff',
    accentColor: '#19468D',
    backgroundImage: '',
    navPosition: 'top',
    customCss: ''
  },
  tabs: [
    {
      id: 'tab_1',
      title: 'Главная',
      groupName: '',
      selectedForGroup: false,
      elements: [
        {
          id: 'blk_hero',
          type: 'block',
          name: 'Секция-контейнер (div)',
          props: {
            text: 'Добро пожаловать на страницу мероприятия! Выделите этот блок и добавьте внутрь текст, поля или кнопки.',
            direction: 'column',
            gap: 12
          },
          style: {
            backgroundColor: '#f8fafc',
            color: '#1e293b',
            borderRadius: 8,
            padding: 20,
            fontSize: 15,
            fontWeight: '400'
          },
          customCss: 'border: 1px solid #e2e8f0;',
          children: [
            {
              id: 'ch_1',
              type: 'input',
              name: 'Команда (БД СДО)',
              props: {
                label: 'Состав команды',
                placeholder: 'Поиск студентов МИРЭА...',
                inputType: 'text',
                bindingType: 'system_db',
                systemField: 'team_members',
                jsonKey: ''
              },
              style: {
                backgroundColor: '#ffffff',
                color: '#1e293b',
                borderRadius: 6,
                padding: 12,
                fontSize: 14,
                fontWeight: '400'
              },
              customCss: ''
            }
          ]
        }
      ]
    },
    {
      id: 'tab_2',
      title: 'Декларация',
      groupName: '',
      selectedForGroup: false,
      elements: new Array()
    }
  ]
})

const activeTabIndex = ref(0)
const selectedId = ref(null)

// Подгружаем реальные данные мероприятия, если открыли режим редактирования
watch(
  () => props.initialEvent,
  (ev) => {
    if (!ev) return
    eventTitle.value = ev.title || ''
    if (ev.structure_json && ev.structure_json.tabs) {
      structure.value = JSON.parse(JSON.stringify(ev.structure_json))
    }
    activeTabIndex.value = 0
    selectedId.value = null
  },
  { immediate: true }
)

const sanitizeUrl = (url) => {
  if (!url) return ''
  const clean = String(url).trim()
  if (clean.startsWith('https://') || clean.startsWith('http://') || clean.startsWith('/')) {
    return clean
  }
  return '#'
}

const ALLOWED_CSS_PROPS = new Set([
  'color', 'background-color', 'background', 'border', 'border-radius',
  'padding', 'margin', 'font-size', 'font-weight', 'text-align',
  'box-shadow', 'max-width', 'width', 'min-height', 'flex', 'gap'
])


const currentTab = computed(() => structure.value.tabs[activeTabIndex.value])

const selectedElement = computed(() => {
  if (!selectedId.value || !currentTab.value) return null
  for (const el of currentTab.value.elements) {
    if (el.id === selectedId.value) return el
    if (el.children) {
      const foundChild = el.children.find((c) => c.id === selectedId.value)
      if (foundChild) return foundChild
    }
  }
  return null
})

const selectedBlockContainer = computed(() => {
  if (!selectedId.value || !currentTab.value) return null
  for (const el of currentTab.value.elements) {
    if (el.type === 'block' && el.id === selectedId.value) return el
    if (el.type === 'block' && el.children?.some((c) => c.id === selectedId.value)) {
      return el
    }
  }
  return null
})

const selectTab = (idx) => {
  activeTabIndex.value = idx
  selectedId.value = null
}

const createTab = () => {
  structure.value.tabs.push({
    id: 'tab_' + Date.now(),
    title: 'Новая страница',
    groupName: '',
    selectedForGroup: false,
    elements: new Array()
  })
  selectTab(structure.value.tabs.length - 1)
}

const removeTab = (idx) => {
  structure.value.tabs.splice(idx, 1)
  selectTab(0)
}

const groupSelectedTabs = () => {
  const selected = structure.value.tabs.filter((t) => t.selectedForGroup)
  if (selected.length < 2) {
    alert('Отметьте минимум 2 вкладки галочками, чтобы объединить их в группу.')
    return
  }
  const groupName = prompt('Название группы вкладок:', 'Документация')
  if (groupName) {
    selected.forEach((t) => {
      t.groupName = groupName
      t.selectedForGroup = false
    })
  }
}

const defaultNames = {
  block: 'Контейнер (div)',
  text: 'Текстовый блок',
  input: 'Поле формы',
  button: 'Кнопка',
  document: 'Документ',
  img: 'Изображение',
  link: 'Ссылка'
}

const addElement = (type) => {
  if (!currentTab.value) return
  const newEl = {
    id: 'el_' + Date.now(),
    type,
    name: defaultNames[type] || 'Элемент',
    props: {
      text: type === 'button' ? 'Отправить заявку' : type === 'block' ? '' : 'Текст элемента',
      label: 'Новое поле',
      placeholder: 'Введите данные...',
      url: '',
      inputType: 'text',
      direction: 'column',
      gap: 12,
      bindingType: 'custom_json',
      systemField: 'phone',
      jsonKey: 'field_' + Date.now().toString().slice(-4)
    },
    style: {
      backgroundColor: type === 'button' ? structure.value.pageStyle.accentColor : '#ffffff',
      color: type === 'button' ? '#ffffff' : '#1e293b',
      borderRadius: 6,
      padding: type === 'block' ? 18 : 12,
      fontSize: 14,
      fontWeight: type === 'button' ? '600' : '400'
    },
    customCss: type === 'block' ? 'border: 1px solid #cbd5e1;' : '',
    children: type === 'block' ? new Array() : undefined
  }
  if (selectedBlockContainer.value && type !== 'block') {
    selectedBlockContainer.value.children.push(newEl)
  } else {
    currentTab.value.elements.push(newEl)
  }
  selectedId.value = newEl.id
}

async function handleSave(targetStatus = 'draft') {
  if (!form.title?.trim()) {
    alert('Введите название мероприятия!')
    return
  }

  const payload = {
    ...form,
    status: targetStatus
  }

  try {
    if (props.initialEvent?.id) {
      await api.updateEvent(props.initialEvent.id, payload)
    } else {
      await api.createEvent(payload)
    }
    form.status = targetStatus
    emit('saved')
  } catch (err) {
    alert('Ошибка сохранения: ' + JSON.stringify(err.response?.data?.detail || err.message))
  }
}


const moveRootElement = (idx, dir) => {
  const list = currentTab.value?.elements
  if (!list) return
  const target = idx + dir
  if (target < 0 || target >= list.length) return
  const [item] = list.splice(idx, 1)
  list.splice(target, 0, item)
}

const removeElementById = (id) => {
  if (!currentTab.value) return
  const rootIdx = currentTab.value.elements.findIndex((e) => e.id === id)
  if (rootIdx !== -1) {
    currentTab.value.elements.splice(rootIdx, 1)
  } else {
    for (const el of currentTab.value.elements) {
      if (el.children) {
        const cIdx = el.children.findIndex((c) => c.id === id)
        if (cIdx !== -1) {
          el.children.splice(cIdx, 1)
          break
        }
      }
    }
  }
  if (selectedId.value === id) selectedId.value = null
}

const applyPagePreset = (preset) => {
  if (!currentTab.value) return
  if (preset === 'hackathon_landing') {
    currentTab.value.title = 'О хакатоне'
    currentTab.value.elements = [
      {
        id: 'h_1',
        type: 'block',
        name: 'Главный экран (Hero)',
        props: { text: 'Решайте реальные кейсы от индустриальных партнеров и получите баллы в портфолио.', direction: 'column', gap: 12 },
        style: { backgroundColor: '#19468D', color: '#ffffff', borderRadius: 10, padding: 28, fontSize: 16, fontWeight: '500' },
        customCss: '',
        children: [
          { id: 'h_btn', type: 'button', name: 'Кнопка участия', props: { text: 'Зарегистрировать команду' }, style: { backgroundColor: '#ffffff', color: '#19468D', borderRadius: 6, padding: 10, fontSize: 14, fontWeight: '700' }, customCss: '' }
        ]
      }
    ]
  } else if (preset === 'registration') {
    currentTab.value.title = 'Регистрация'
    currentTab.value.elements = [
      {
        id: 'r_box',
        type: 'block',
        name: 'Форма регистрации',
        props: { text: 'Заполните данные для участия в мероприятии', direction: 'column', gap: 10 },
        style: { backgroundColor: '#f8fafc', color: '#1e293b', borderRadius: 8, padding: 20, fontSize: 14, fontWeight: '400' },
        customCss: 'border: 1px solid #cbd5e1;',
        children: [
          { id: 'r_1', type: 'input', name: 'ФИО (БД)', props: { label: 'ФИО участника', inputType: 'text', bindingType: 'system_db', systemField: 'full_name' }, style: { backgroundColor: '#ffffff', color: '#1e293b', borderRadius: 6, padding: 10, fontSize: 14, fontWeight: '400' }, customCss: '' },
          { id: 'r_2', type: 'input', name: 'Команда (БД)', props: { label: 'Состав команды', inputType: 'text', bindingType: 'system_db', systemField: 'team_members' }, style: { backgroundColor: '#ffffff', color: '#1e293b', borderRadius: 6, padding: 10, fontSize: 14, fontWeight: '400' }, customCss: '' },
          { id: 'r_3', type: 'input', name: 'Телефон (БД)', props: { label: 'Контактный телефон', inputType: 'tel', bindingType: 'system_db', systemField: 'phone' }, style: { backgroundColor: '#ffffff', color: '#1e293b', borderRadius: 6, padding: 10, fontSize: 14, fontWeight: '400' }, customCss: '' },
          { id: 'r_4', type: 'button', name: 'Отправка', props: { text: 'Подать заявку' }, style: { backgroundColor: '#19468D', color: '#ffffff', borderRadius: 6, padding: 12, fontSize: 14, fontWeight: '600' }, customCss: '' }
        ]
      }
    ]
  } else if (preset === 'declaration') {
    currentTab.value.title = 'Декларация'
    currentTab.value.elements = [
      {
        id: 'd_box',
        type: 'block',
        name: 'Паспорт проекта',
        props: { text: 'Опишите архитектуру и пользовательские сценарии вашего решения', direction: 'column', gap: 12 },
        style: { backgroundColor: '#ffffff', color: '#1e293b', borderRadius: 8, padding: 20, fontSize: 14, fontWeight: '400' },
        customCss: 'border: 1px solid #cbd5e1;',
        children: [
          { id: 'd_1', type: 'input', name: 'User Cases', props: { label: 'User Cases и критерии приёмки', inputType: 'textarea', bindingType: 'custom_json', jsonKey: 'user_cases' }, style: { backgroundColor: '#f8fafc', color: '#1e293b', borderRadius: 6, padding: 10, fontSize: 14, fontWeight: '400' }, customCss: '' },
          { id: 'd_2', type: 'button', name: 'Сохранить', props: { text: 'Сохранить декларацию' }, style: { backgroundColor: '#19468D', color: '#ffffff', borderRadius: 6, padding: 10, fontSize: 14, fontWeight: '600' }, customCss: '' }
        ]
      }
    ]
  }
  selectedId.value = null
}

const insertBlockTemplate = (tpl) => {
  if (!currentTab.value) return
  if (tpl === 'two_cols_info') {
    currentTab.value.elements.push({
      id: 'tpl_' + Date.now(),
      type: 'block',
      name: 'Блок в 2 колонки',
      props: { text: '', direction: 'row', gap: 16 },
      style: { backgroundColor: '#f8fafc', color: '#1e293b', borderRadius: 8, padding: 16, fontSize: 14, fontWeight: '400' },
      customCss: 'border: 1px solid #e2e8f0;',
      children: [
        { id: 'c1_' + Date.now(), type: 'text', name: 'Колонка 1', props: { text: 'Условия участия: команды от 2 до 5 студентов.' }, style: { backgroundColor: '#ffffff', color: '#1e293b', borderRadius: 6, padding: 14, fontSize: 14, fontWeight: '400' }, customCss: 'flex: 1;' },
        { id: 'c2_' + Date.now(), type: 'text', name: 'Колонка 2', props: { text: 'Призовой фонд и сертификаты в портфолио СДО.' }, style: { backgroundColor: '#ffffff', color: '#1e293b', borderRadius: 6, padding: 14, fontSize: 14, fontWeight: '400' }, customCss: 'flex: 1;' }
      ]
    })
  } else if (tpl === 'solution_submit') {
    currentTab.value.elements.push({
      id: 'tpl_' + Date.now(),
      type: 'block',
      name: 'Блок сдачи решения',
      props: { text: 'Прикрепите ссылку на репозиторий с исходным кодом', direction: 'column', gap: 10 },
      style: { backgroundColor: '#f8fafc', color: '#1e293b', borderRadius: 8, padding: 16, fontSize: 14, fontWeight: '400' },
      customCss: 'border: 1px solid #cbd5e1;',
      children: [
        { id: 's1_' + Date.now(), type: 'input', name: 'GitHub URL', props: { label: 'Ссылка на GitHub / Демо', placeholder: 'https://github.com...', inputType: 'url', bindingType: 'custom_json', jsonKey: 'repo_url' }, style: { backgroundColor: '#ffffff', color: '#1e293b', borderRadius: 6, padding: 10, fontSize: 14, fontWeight: '400' }, customCss: '' }
      ]
    })
  }
}

const parseCustomCss = (cssString) => {
  if (!cssString) return {}
  const styleObj = {}
  String(cssString).split(';').forEach((rule) => {
    const colonIdx = rule.indexOf(':')
    if (colonIdx === -1) return
    const prop = rule.slice(0, colonIdx).trim().toLowerCase()
    const val = rule.slice(colonIdx + 1).trim()
    if (!ALLOWED_CSS_PROPS.has(prop) || !val) return
    if (/url\s*\(|expression\s*\(|javascript:|@import/i.test(val)) return
    styleObj[prop] = val
  })
  return styleObj
}

const computePageStyle = computed(() => {
  const ps = structure.value.pageStyle
  return {
    backgroundColor: ps.backgroundColor,
    backgroundImage: ps.backgroundImage ? `url(${sanitizeUrl(ps.backgroundImage)})` : 'none',
    backgroundSize: 'cover',
    backgroundPosition: 'center',
    ...parseCustomCss(ps.customCss)
  }
})

const computeElementStyle = (el) => {
  const base = el.type === 'button'
    ? { padding: '4px 0', backgroundColor: 'transparent' }
    : {
        backgroundColor: el.style.backgroundColor,
        color: el.style.color,
        borderRadius: el.style.borderRadius + 'px',
        padding: el.style.padding + 'px',
        fontSize: el.style.fontSize + 'px',
        fontWeight: el.style.fontWeight
      }
  return {
    ...base,
    ...parseCustomCss(el.customCss)
  }
}

const generateElementStyleWithAI = () => {
  if (!selectedElement.value) return
  const promptText = aiStylePrompt.value.toLowerCase()
  if (promptText.includes('темн') || promptText.includes('dark')) {
    selectedElement.value.style.backgroundColor = '#0f172a'
    selectedElement.value.style.color = '#f8fafc'
    selectedElement.value.customCss = 'border: 1px solid #334155; box-shadow: 0 8px 20px rgba(0,0,0,0.25);'
  } else if (promptText.includes('акцент') || promptText.includes('ярк')) {
    selectedElement.value.style.backgroundColor = '#19468D'
    selectedElement.value.style.color = '#ffffff'
    selectedElement.value.customCss = 'box-shadow: 0 6px 16px rgba(25, 70, 141, 0.2);'
  } else {
    selectedElement.value.style.backgroundColor = '#f8fafc'
    selectedElement.value.style.color = '#1e293b'
    selectedElement.value.customCss = 'border: 1px solid #cbd5e1; box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);'
  }
  selectedElement.value.style.borderRadius = 10
  selectedElement.value.style.padding = 20
  aiStylePrompt.value = ''
}

const titleError = ref(false)

const emitSave = (targetStatus) => {
  if (!eventTitle.value.trim()) {
    titleError.value = true
    return
  }
  titleError.value = false
  emit('publish', {
    title: eventTitle.value.trim(),
    structure_json: structure.value,
    status: targetStatus
  })
}


</script>


<style scoped>
.builder-root {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  color: #1e293b;
  background-color: #f1f5f9;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* Верхняя панель редактора */
.builder-topbar {
  background: #ffffff;
  border-bottom: 1px solid #cbd5e1;
  padding: 12px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.topbar-left {
  flex: 1;
  min-width: 260px;
}

.event-title-input {
  width: 100%;
  max-width: 480px;
  font-size: 16px;
  font-weight: 600;
  color: #0f172a;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 8px 12px;
}

.event-title-input:focus {
  outline: none;
  border-color: #19468D;
}

.topbar-actions {
  display: flex;
  gap: 10px;
}

.btn-primary {
  background: #19468D;
  color: #ffffff;
  border: 1px solid #19468D;
  border-radius: 6px;
  padding: 8px 16px;
  font-size: 13.5px;
  font-weight: 500;
  cursor: pointer;
}

.btn-primary:hover {
  background: #12356E;
}

.btn-outline {
  background: #ffffff;
  color: #1e293b;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 8px 14px;
  font-size: 13.5px;
  font-weight: 500;
  cursor: pointer;
}

.btn-outline:hover {
  background: #f8fafc;
  border-color: #19468D;
  color: #19468D;
}

/* Рабочая сетка 3 колонки */
.builder-workspace {
  display: grid;
  grid-template-columns: 265px minmax(400px, 1fr) 295px;
  gap: 16px;
  padding: 16px 20px;
  flex: 1;
  align-items: start;
}

.builder-workspace.is-preview {
  grid-template-columns: 1fr;
  max-width: 1140px;
  width: 100%;
  margin: 0 auto;
}

.panel-card {
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  overflow: hidden;
}

/* Левая навигация */
.seg-tabs {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  background: #f8fafc;
  border-bottom: 1px solid #cbd5e1;
}

.seg-tabs button {
  background: transparent;
  border: none;
  border-bottom: 2px solid transparent;
  padding: 10px 4px;
  font-size: 12.5px;
  font-weight: 500;
  color: #64748b;
  cursor: pointer;
}

.seg-tabs button.active {
  background: #ffffff;
  color: #19468D;
  font-weight: 600;
  border-bottom-color: #19468D;
}

.panel-body {
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.subhead {
  font-size: 11.5px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: #64748b;
}

.target-hint {
  background: #eef3fa;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 7px 10px;
  font-size: 12px;
  color: #19468D;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.link-reset {
  background: transparent;
  border: none;
  color: #1d56b3;
  text-decoration: underline;
  font-size: 11.5px;
  cursor: pointer;
  padding: 0;
}

.tools-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
}

.tool-btn {
  display: flex;
  align-items: center;
  gap: 7px;
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 7px 9px;
  font-size: 12.5px;
  color: #1e293b;
  cursor: pointer;
  text-align: left;
}

.tool-btn:hover {
  border-color: #19468D;
  background: #f8fafc;
}

.tool-btn img {
  width: 15px;
  height: 15px;
  object-fit: contain;
  filter: brightness(0) saturate(100%) invert(21%) sepia(67%) saturate(2258%) hue-rotate(205deg) brightness(91%) contrast(93%);
}

.ico-aa {
  font-size: 12px;
  font-weight: 700;
  color: #19468D;
  width: 15px;
  text-align: center;
}

.divider {
  height: 1px;
  background: #e2e8f0;
  margin: 2px 0;
}

/* Дерево слоёв */
.layers-tree {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.layer-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 7px 9px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 12.5px;
  cursor: pointer;
  background: #ffffff;
}

.layer-item.is-child {
  margin-left: 16px;
  background: #f8fafc;
}

.layer-item.active {
  border-color: #19468D;
  background: #eef3fa;
  font-weight: 600;
  color: #19468D;
}

.child-arrow {
  color: #94a3b8;
  font-size: 12px;
}

.layer-name {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.layer-btns {
  display: flex;
  gap: 2px;
}

.layer-btns button {
  background: transparent;
  border: none;
  color: #64748b;
  font-size: 11px;
  padding: 2px 4px;
  cursor: pointer;
}

.layer-btns button.danger:hover,
.danger-icon:hover {
  color: #dc2626;
}

.danger-icon {
  background: transparent;
  border: none;
  color: #94a3b8;
  cursor: pointer;
  font-size: 11px;
}

.btn-pair {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
}

.inline-tab-edit {
  border: none;
  background: transparent;
  font-size: 12.5px;
  width: 100%;
  outline: none;
  color: inherit;
  font-weight: inherit;
}

.group-pill {
  font-size: 10px;
  background: #e2e8f0;
  padding: 2px 5px;
  border-radius: 4px;
}

.presets-stack {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.preset-card {
  display: flex;
  flex-direction: column;
  gap: 2px;
  text-align: left;
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-left: 3px solid #19468D;
  border-radius: 6px;
  padding: 8px 10px;
  cursor: pointer;
}

.preset-card:hover {
  background: #f8fafc;
}

.preset-card strong {
  font-size: 12.5px;
  color: #19468D;
}

.preset-card span {
  font-size: 11px;
  color: #64748b;
}

/* Центральный холст микросайта */
.canvas-col {
  min-width: 0;
}

.microsite-canvas {
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  min-height: 540px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
}

.microsite-canvas.nav-left {
  flex-direction: row;
}

.microsite-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 22px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.08);
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(6px);
  gap: 16px;
  flex-wrap: wrap;
}

.microsite-nav.pos-center {
  flex-direction: column;
  justify-content: center;
  text-align: center;
}

.microsite-nav.pos-left {
  flex-direction: column;
  align-items: flex-start;
  justify-content: flex-start;
  width: 210px;
  border-bottom: none;
  border-right: 1px solid rgba(0, 0, 0, 0.08);
  flex-shrink: 0;
}

.site-brand-label {
  font-size: 16px;
  font-weight: 700;
}

.site-nav-links {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.microsite-nav.pos-left .site-nav-links {
  flex-direction: column;
  width: 100%;
}

.site-nav-btn {
  background: transparent;
  border: 1px solid transparent;
  padding: 6px 14px;
  border-radius: 6px;
  font-size: 13.5px;
  font-weight: 500;
  color: inherit;
  cursor: pointer;
  text-align: left;
}

.site-nav-btn:hover {
  background: rgba(0, 0, 0, 0.05);
}

.microsite-content {
  flex: 1;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

/* Элементы на холсте */
.site-el {
  position: relative;
  cursor: pointer;
  transition: outline 0.1s;
}

.site-el.selected {
  outline: 2px solid #2563eb;
  outline-offset: 2px;
}

.el-tag {
  position: absolute;
  top: -10px;
  right: 10px;
  background: #2563eb;
  color: #ffffff;
  font-size: 10.5px;
  font-weight: 600;
  padding: 1px 7px;
  border-radius: 4px;
  z-index: 2;
}

.block-lead,
.el-text {
  margin: 0 0 8px 0;
  line-height: 1.5;
}

.el-text:last-child {
  margin-bottom: 0;
}

.empty-div-hint,
.empty-page-hint {
  border: 1px dashed #94a3b8;
  border-radius: 6px;
  padding: 24px;
  text-align: center;
  font-size: 13px;
  color: #64748b;
}

.el-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.el-field label {
  font-size: 13.5px;
  font-weight: 600;
}

.bind-pill {
  font-size: 11px;
  background: #eef3fa;
  color: #19468D;
  padding: 2px 6px;
  border-radius: 4px;
}

.el-field input,
.el-field textarea,
.el-field select {
  width: 100%;
  box-sizing: border-box;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 8px 10px;
  font-size: 13.5px;
  background: #ffffff;
  font-family: inherit;
}

.el-btn {
  display: inline-block;
  border: none;
  padding: 9px 18px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}

.el-doc {
  font-size: 13.5px;
  font-weight: 500;
  color: #1d56b3;
}

.el-img-box img {
  max-width: 100%;
  border-radius: 6px;
  display: block;
}

.el-link {
  color: #1d56b3;
  text-decoration: underline;
}

/* Правый инспектор */
.inspector-head {
  padding: 12px 14px;
  background: #f8fafc;
  border-bottom: 1px solid #cbd5e1;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.inspector-head h4 {
  margin: 0;
  font-size: 13.5px;
  color: #0f172a;
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: #475569;
}

.box-light {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  padding: 10px;
  border-radius: 6px;
}

.ctrl-input {
  width: 100%;
  box-sizing: border-box;
  border: 1px solid #cbd5e1;
  border-radius: 5px;
  padding: 6px 8px;
  font-size: 12.5px;
  background: #ffffff;
}

.code-font {
  font-family: monospace;
  font-size: 11.5px;
}

.ctrl-range {
  width: 100%;
  accent-color: #19468D;
}

.row-between {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12.5px;
}

.mt-6 { margin-top: 6px; }
.full-w { width: 100%; }

@media (max-width: 1024px) {
  .builder-workspace {
    grid-template-columns: 1fr;
  }
  .microsite-canvas.nav-left {
    flex-direction: column;
  }
  .microsite-nav.pos-left {
    width: 100%;
    border-right: none;
    border-bottom: 1px solid rgba(0, 0, 0, 0.08);
  }
}
</style>
