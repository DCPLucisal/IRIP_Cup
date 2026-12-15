<template>
 <div class="mirea-lms-page">
   <div class="mirea-container">

     <div class="mirea-page-header">
       <div class="mirea-title-row">
         <div class="mirea-title-edit">
           <input
             v-model="eventTitle"
             class="mirea-h1-input"
             placeholder="Введите название мероприятия..."
             aria-label="Название мероприятия"
           />
         </div>
         <div class="mirea-header-actions">
           <button type="button" class="mirea-btn-secondary" @click="previewMode = !previewMode">
             {{ previewMode ? 'Вернуться в редактор' : 'Предпросмотр' }}
           </button>
           <button type="button" class="mirea-btn-primary" @click="emitPublish">
             Сохранить и опубликовать
           </button>
         </div>
       </div>

       <div class="mirea-course-tabs">
         <div class="mirea-tabs-list">
           <button
             v-for="(tab, idx) in structure.tabs"
             :key="tab.id"
             type="button"
             :class="['mirea-course-tab', { active: activeTabIndex === idx }]"
             @click="selectTab(idx)"
           >
             <span>{{ tab.title }}</span>
             <span v-if="tab.groupName" class="mirea-tab-group-pill">{{ tab.groupName }}</span>
           </button>
           <button
             v-if="!previewMode"
             type="button"
             class="mirea-course-tab mirea-tab-add"
             @click="createTab"
           >
             + Добавить вкладку
           </button>
         </div>
       </div>
     </div>

     <!-- Основная 3-колоночная рабочая область -->
     <div :class="['mirea-workspace', { 'is-preview': previewMode }]">
       <!-- ЛЕВАЯ КОЛОНКА: Палитра элементов и структура (как левое меню курса МИРЭА) -->
       <aside v-if="!previewMode" class="mirea-sidebar-left">
         <div class="mirea-card">
           <div class="mirea-seg-control">
             <button
               type="button"
               :class="{ active: leftPanelTab === 'constructor' }"
               @click="leftPanelTab = 'constructor'"
             >
               Блоки
             </button>
             <button
               type="button"
               :class="{ active: leftPanelTab === 'tabs' }"
               @click="leftPanelTab = 'tabs'"
             >
               Вкладки
             </button>
             <button
               type="button"
               :class="{ active: leftPanelTab === 'presets' }"
               @click="leftPanelTab = 'presets'"
             >
               Шаблоны
             </button>
           </div>

           <div v-if="leftPanelTab === 'constructor'" class="mirea-sidebar-body">
             <div class="mirea-subhead">Библиотека элементов</div>
             <div class="mirea-tool-grid">
               <button type="button" class="mirea-tool-card" @click="addElement('block')">
                 <span class="mirea-tool-ico">
                   <img v-if="elementIcons.block" :src="elementIcons.block" alt="" />
                   <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#19468D" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/></svg>
                 </span>
                 <span>Блок</span>
               </button>

               <button type="button" class="mirea-tool-card" @click="addElement('text')">
                 <span class="mirea-tool-ico mirea-ico-aa">Aa</span>
                 <span>Текст</span>
               </button>

               <button type="button" class="mirea-tool-card" @click="addElement('input')">
                 <span class="mirea-tool-ico">
                   <img v-if="elementIcons.input" :src="elementIcons.input" alt="" />
                   <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#19468D" stroke-width="2"><rect x="3" y="6" width="18" height="12" rx="2"/><line x1="7" y1="12" x2="13" y2="12"/></svg>
                 </span>
                 <span>Поле формы</span>
               </button>

               <button type="button" class="mirea-tool-card" @click="addElement('button')">
                 <span class="mirea-tool-ico">
                   <img v-if="elementIcons.button" :src="elementIcons.button" alt="" />
                   <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#19468D" stroke-width="2"><rect x="3" y="7" width="18" height="10" rx="5"/><line x1="8" y1="12" x2="16" y2="12"/></svg>
                 </span>
                 <span>Кнопка</span>
               </button>

               <button type="button" class="mirea-tool-card" @click="addElement('document')">
                 <span class="mirea-tool-ico">
                   <img v-if="elementIcons.document" :src="elementIcons.document" alt="" />
                   <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#19468D" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
                 </span>
                 <span>Документ</span>
               </button>

               <button type="button" class="mirea-tool-card" @click="addElement('img')">
                 <span class="mirea-tool-ico">
                   <img v-if="elementIcons.img" :src="elementIcons.img" alt="" />
                   <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#19468D" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>
                 </span>
                 <span>Картинка</span>
               </button>

               <button type="button" class="mirea-tool-card" @click="addElement('link')">
                 <span class="mirea-tool-ico">
                   <img v-if="elementIcons.link" :src="elementIcons.link" alt="" />
                   <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#19468D" stroke-width="2"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>
                 </span>
                 <span>Ссылка</span>
               </button>
             </div>

             <div class="mirea-divider"></div>

             <div class="mirea-subhead">
               Структура: «{{ currentTab?.title }}»
             </div>
             <div class="mirea-tree-list" v-if="currentTab">
               <div
                 v-for="(el, elIdx) in currentTab.elements"
                 :key="el.id"
                 :class="['mirea-tree-item', { active: selectedElementIndex === elIdx }]"
                 @click="selectedElementIndex = elIdx"
               >
                 <span class="mirea-tree-chevron">›</span>
                 <span class="mirea-tree-name">{{ el.name }}</span>
                 <div class="mirea-tree-actions" @click.stop>
                   <button
                     type="button"
                     class="mirea-icon-mini"
                     :disabled="elIdx === 0"
                     @click="moveElement(elIdx, -1)"
                     title="Вверх"
                   >↑</button>
                   <button
                     type="button"
                     class="mirea-icon-mini"
                     :disabled="elIdx === currentTab.elements.length - 1"
                     @click="moveElement(elIdx, 1)"
                     title="Вниз"
                   >↓</button>
                   <button
                     type="button"
                     class="mirea-icon-mini danger"
                     @click="removeElement(elIdx)"
                     title="Удалить"
                   >✕</button>
                 </div>
               </div>
             </div>
           </div>

           <!-- Вкладка 2: Управление вкладками -->
           <div v-if="leftPanelTab === 'tabs'" class="mirea-sidebar-body">
             <div class="mirea-btn-pair">
               <button type="button" class="mirea-btn-outline" @click="createTab">+ Вкладка</button>
               <button type="button" class="mirea-btn-outline" @click="groupSelectedTabs">В группу</button>
             </div>
             <div class="mirea-tree-list">
               <div
                 v-for="(tab, idx) in structure.tabs"
                 :key="tab.id"
                 :class="['mirea-tree-item', { active: activeTabIndex === idx }]"
                 @click="selectTab(idx)"
               >
                 <input type="checkbox" v-model="tab.selectedForGroup" @click.stop class="mirea-checkbox" />
                 <input v-model="tab.title" class="mirea-inline-edit" @click.stop />
                 <button
                   v-if="structure.tabs.length > 1"
                   type="button"
                   class="mirea-icon-mini danger"
                   @click.stop="removeTab(idx)"
                   title="Удалить вкладку"
                 >✕</button>
               </div>
             </div>
           </div>

           <!-- Вкладка 3: Готовые шаблоны МИРЭА -->
           <div v-if="leftPanelTab === 'presets'" class="mirea-sidebar-body">
             <div class="mirea-subhead">Пресеты страниц</div>
             <div class="mirea-preset-list">
               <button type="button" class="mirea-preset-card" @click="applyPagePreset('description')">
                 <strong>Описание мероприятия</strong>
                 <span>Инфоблок, регламент и прикреплённые PDF</span>
               </button>
               <button type="button" class="mirea-preset-card" @click="applyPagePreset('registration')">
                 <strong>Регистрация участников</strong>
                 <span>Автополя ФИО, группа СДО, команда и телефон</span>
               </button>
               <button type="button" class="mirea-preset-card" @click="applyPagePreset('desc_and_reg')">
                 <strong>Главная страница курса</strong>
                 <span>Анонс события + быстрая запись</span>
               </button>
               <button type="button" class="mirea-preset-card" @click="applyPagePreset('declaration')">
                 <strong>Вкладка «Декларация»</strong>
                 <span>Паспорт проекта, User Cases и критерии</span>
               </button>
             </div>

             <div class="mirea-divider"></div>

             <div class="mirea-subhead">Быстрые блоки</div>
             <div class="mirea-preset-list">
               <button type="button" class="mirea-preset-card" @click="insertBlockTemplate('team_reg')">
                 <strong>+ Командная регистрация</strong>
                 <span>Поиск студентов по базе МИРЭА + внешние</span>
               </button>
               <button type="button" class="mirea-preset-card" @click="insertBlockTemplate('solution_submit')">
                 <strong>+ Сдача решения</strong>
                 <span>Ссылка на GitHub / репозиторий и архив</span>
               </button>
             </div>
           </div>
         </div>
       </aside>

       <!-- ЦЕНТРАЛЬНАЯ КОЛОНКА: Рабочий холст в стиле карточек Moodle МИРЭА -->
       <main class="mirea-canvas-col">
         <div class="mirea-section-card">
           <!-- Заголовок секции с фирменным синим аккордеоном из скриншота МИРЭА -->
           <div class="mirea-section-header">
             <div class="mirea-section-title-group">
               <button
                 type="button"
                 class="mirea-accordion-circle"
                 @click="sectionCollapsed = !sectionCollapsed"
                 :aria-expanded="!sectionCollapsed"
               >
                 <svg
                   width="14"
                   height="14"
                   viewBox="0 0 24 24"
                   fill="none"
                   stroke="#19468D"
                   stroke-width="2.5"
                   stroke-linecap="round"
                   stroke-linejoin="round"
                   :style="{ transform: sectionCollapsed ? 'rotate(-90deg)' : 'rotate(0deg)', transition: 'transform 0.2s' }"
                 >
                   <polyline points="6 9 12 15 18 9"></polyline>
                 </svg>
               </button>
               <h2 class="mirea-section-heading">{{ currentTab?.title || 'Общее' }}</h2>
             </div>

             <button
               type="button"
               class="mirea-collapse-link"
               @click="sectionCollapsed = !sectionCollapsed"
             >
               {{ sectionCollapsed ? 'Развернуть всё' : 'Свернуть всё' }}
             </button>
           </div>

           <!-- Содержимое секции -->
           <div v-show="!sectionCollapsed" class="mirea-section-body">
             <div
               v-for="(el, elIdx) in currentTab?.elements || []"
               :key="el.id"
               :class="['mirea-element-wrapper', { selected: !previewMode && selectedElementIndex === elIdx, preview: previewMode }]"
               :style="computeElementStyle(el)"
               @click="!previewMode && (selectedElementIndex = elIdx)"
             >
               <!-- Бейдж выделения при редактировании -->
               <div v-if="!previewMode && selectedElementIndex === elIdx" class="mirea-selected-pill">
                 {{ el.name }}
               </div>

               <!-- 1. Контейнер / Блок -->
               <div v-if="el.type === 'block'" class="mirea-render-block">
                 <div class="mirea-block-title">{{ el.name }}</div>
                 <p class="mirea-block-desc">{{ el.props.text || 'Информационный блок раздела мероприятия' }}</p>
               </div>

               <!-- 2. Текст -->
               <p v-else-if="el.type === 'text'" class="mirea-render-text">
                 {{ el.props.text }}
               </p>

               <!-- 3. Поле формы -->
               <div v-else-if="el.type === 'input'" class="mirea-render-field">
                 <div class="mirea-field-header">
                   <label class="mirea-field-label">{{ el.props.label }}</label>
                   <span v-if="!previewMode && el.props.bindingType === 'system_db'" class="mirea-data-tag db">
                     БД СДО: {{ el.props.systemField }}
                   </span>
                   <span v-else-if="!previewMode" class="mirea-data-tag json">
                     JSON: {{ el.props.jsonKey }}
                   </span>
                 </div>

                 <textarea
                   v-if="el.props.inputType === 'textarea'"
                   class="mirea-form-control"
                   rows="3"
                   :placeholder="el.props.placeholder"
                   :disabled="!previewMode"
                 ></textarea>

                 <select
                   v-else-if="el.props.inputType === 'select'"
                   class="mirea-form-control"
                   :disabled="!previewMode"
                 >
                   <option>{{ el.props.placeholder || 'Выберите вариант из списка...' }}</option>
                 </select>

                 <input
                   v-else
                   class="mirea-form-control"
                   :type="el.props.inputType"
                   :placeholder="el.props.placeholder"
                   :disabled="!previewMode"
                 />
               </div>

               <!-- 4. Кнопка -->
               <div v-else-if="el.type === 'button'" class="mirea-render-btn-wrap">
                 <button
                   type="button"
                   class="mirea-render-btn"
                   :style="{
                     backgroundColor: el.style.backgroundColor,
                     color: el.style.color,
                     borderRadius: el.style.borderRadius + 'px'
                   }"
                 >
                   {{ el.props.text }}
                 </button>
               </div>

               <!-- 5. Документ (в стиле ресурсов Moodle) -->
               <div v-else-if="el.type === 'document'" class="mirea-render-resource">
                 <span class="mirea-resource-badge">PDF</span>
                 <a href="#" @click.prevent class="mirea-resource-link">
                   {{ el.props.text || 'Положение_о_проведении_мероприятия.pdf' }}
                 </a>
               </div>

               <!-- 6. Баннер / Картинка -->
               <div v-else-if="el.type === 'img'" class="mirea-render-banner">
                 <img v-if="el.props.url" :src="el.props.url" alt="Баннер мероприятия" class="mirea-banner-img" />
                 <div v-else class="mirea-banner-placeholder">
                   <span>Баннер / Изображение мероприятия</span>
                   <small>Укажите ссылку на изображение в настройках справа</small>
                 </div>
               </div>

               <!-- 7. Ссылка -->
               <div v-else-if="el.type === 'link'" class="mirea-render-resource">
                 <span class="mirea-resource-badge link">URL</span>
                 <a :href="el.props.url || '#'" @click.prevent class="mirea-resource-link">
                   {{ el.props.text || el.props.url || 'Перейти к материалам' }}
                 </a>
               </div>
             </div>

             <!-- Пустое состояние -->
             <div v-if="!currentTab?.elements?.length" class="mirea-empty-state">
               <p>В разделе «{{ currentTab?.title }}» пока нет элементов</p>
               <span>Выберите нужный блок в левой панели, чтобы добавить его на страницу</span>
             </div>

             <!-- Кнопка быстрого добавления поля внизу секции -->
             <button
               v-if="!previewMode"
               type="button"
               class="mirea-quick-add-btn"
               @click="addElement('input')"
             >
               + Добавить поле в раздел
             </button>
           </div>
         </div>
       </main>

       <!-- ПРАВАЯ КОЛОНКА: Инспектор свойств элемента -->
       <aside v-if="!previewMode && selectedElement" class="mirea-sidebar-right">
         <div class="mirea-card">
           <div class="mirea-inspector-header">
             <h3>Настройки элемента</h3>
             <span class="mirea-type-pill">{{ typeLabels[selectedElement.type] || selectedElement.type }}</span>
           </div>

           <div class="mirea-sidebar-body">
             <div class="mirea-field-group">
               <label>Название в структуре</label>
               <input v-model="selectedElement.name" class="mirea-input" />
             </div>

             <div
               v-if="['text', 'block', 'button', 'link', 'document'].includes(selectedElement.type)"
               class="mirea-field-group"
             >
               <label>Текст / Подпись</label>
               <textarea v-model="selectedElement.props.text" rows="2" class="mirea-input"></textarea>
             </div>

             <div
               v-if="['link', 'img', 'document'].includes(selectedElement.type)"
               class="mirea-field-group"
             >
               <label>Ссылка (URL)</label>
               <input v-model="selectedElement.props.url" class="mirea-input" placeholder="https://online-edu.mirea.ru/..." />
             </div>

             <!-- Настройки текста -->
             <div v-if="selectedElement.type === 'text'" class="mirea-field-group">
               <div class="mirea-range-header">
                 <label>Размер шрифта</label>
                 <span>{{ selectedElement.style.fontSize }} px</span>
               </div>
               <input type="range" min="12" max="28" v-model="selectedElement.style.fontSize" class="mirea-slider" />

               <label class="mt-8">Начертание</label>
               <select v-model="selectedElement.style.fontWeight" class="mirea-input">
                 <option value="400">Обычный (400)</option>
                 <option value="600">Полужирный (600)</option>
                 <option value="700">Жирный (700)</option>
               </select>
             </div>

             <!-- Настройки поля ввода -->
             <div v-if="selectedElement.type === 'input'" class="mirea-field-group">
               <label>Заголовок поля</label>
               <input v-model="selectedElement.props.label" class="mirea-input" />

               <label class="mt-8">Подсказка (placeholder)</label>
               <input v-model="selectedElement.props.placeholder" class="mirea-input" />

               <label class="mt-8">Тип поля</label>
               <select v-model="selectedElement.props.inputType" class="mirea-input">
                 <option value="text">Строка текста</option>
                 <option value="textarea">Многострочный текст</option>
                 <option value="tel">Номер телефона</option>
                 <option value="email">Электронная почта</option>
                 <option value="select">Выпадающий список</option>
                 <option value="file">Прикрепление файла</option>
                 <option value="url">Ссылка (URL)</option>
               </select>

               <label class="mt-8">Источник данных</label>
               <select v-model="selectedElement.props.bindingType" class="mirea-input">
                 <option value="system_db">Профиль СДО МИРЭА (БД)</option>
                 <option value="custom_json">Дополнительное поле (JSON)</option>
               </select>

               <template v-if="selectedElement.props.bindingType === 'system_db'">
                 <label class="mt-8">Поле профиля студента</label>
                 <select v-model="selectedElement.props.systemField" class="mirea-input">
                   <option value="full_name">ФИО участника (авто)</option>
                   <option value="group_or_dept">Учебная группа (авто)</option>
                   <option value="team_members">Состав команды (поиск в СДО)</option>
                   <option value="team_name">Название команды</option>
                   <option value="phone">Телефон</option>
                   <option value="email">Email</option>
                 </select>
               </template>
               <template v-else>
                 <label class="mt-8">Ключ параметра (JSON)</label>
                 <input v-model="selectedElement.props.jsonKey" class="mirea-input" placeholder="user_cases" />
               </template>
             </div>

             <div class="mirea-divider"></div>

             <!-- Визуальные параметры -->
             <div class="mirea-subhead">Внешний вид</div>

             <div class="mirea-color-picker-row">
               <span>Заливка фона</span>
               <div class="mirea-swatches">
                 <button
                   v-for="color in bgSwatches"
                   :key="color"
                   type="button"
                   :class="['mirea-swatch', { active: selectedElement.style.backgroundColor === color }]"
                   :style="{ backgroundColor: color }"
                   @click="selectedElement.style.backgroundColor = color"
                 ></button>
                 <input type="color" v-model="selectedElement.style.backgroundColor" class="mirea-color-native" />
               </div>
             </div>

             <div class="mirea-color-picker-row">
               <span>Цвет текста</span>
               <input type="color" v-model="selectedElement.style.color" class="mirea-color-native" />
             </div>

             <div class="mirea-field-group">
               <div class="mirea-range-header">
                 <label>Скругление углов</label>
                 <span>{{ selectedElement.style.borderRadius }} px</span>
               </div>
               <input type="range" min="0" max="16" v-model="selectedElement.style.borderRadius" class="mirea-slider" />
             </div>

             <div class="mirea-field-group">
               <div class="mirea-range-header">
                 <label>Внутренние отступы</label>
                 <span>{{ selectedElement.style.padding }} px</span>
               </div>
               <input type="range" min="4" max="28" v-model="selectedElement.style.padding" class="mirea-slider" />
             </div>

             <div class="mirea-divider"></div>

             <!-- Академический ИИ-помощник -->
             <div class="mirea-ai-box">
               <div class="mirea-ai-title">Автооформление по стилю СДО</div>
               <input
                 v-model="aiStylePrompt"
                 class="mirea-input"
                 placeholder="Например: выделить как важное..."
               />
               <button type="button" class="mirea-btn-ai" @click="generateElementStyleWithAI">
                 Применить фирменный стиль
               </button>
             </div>
           </div>
         </div>
       </aside>
     </div>
   </div>
 </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import blockIcon from '../assets/block_element.png'
import buttonIcon from '../assets/button_element.png'
import documentIcon from '../assets/document_element.png'
import imgIcon from '../assets/img_element.png'
import inputIcon from '../assets/input_element.png'
import linkIcon from '../assets/link_element.png'

const emit = defineEmits(['publish'])

const elementIcons = {
 block: blockIcon,
 button: buttonIcon,
 document: documentIcon,
 img: imgIcon,
 input: inputIcon,
 link: linkIcon
}

const typeLabels = {
 block: 'Блок',
 text: 'Текст',
 input: 'Поле',
 button: 'Кнопка',
 document: 'Файл',
 img: 'Баннер',
 link: 'Ссылка'
}

const bgSwatches = ['#ffffff', '#f8fafc', '#f0f4fa', '#fef3c7', '#19468D']

const showAlertBanner = ref(true)
const previewMode = ref(false)
const sectionCollapsed = ref(false)
const leftPanelTab = ref('constructor')
const eventTitle = ref('Чемпионат «Кубок ИРИП»')
const aiStylePrompt = ref('')

const structure = ref({
 tabs: [
   {
     id: 'tab_main',
     title: 'Курс',
     groupName: '',
     selectedForGroup: false,
     elements: [
       {
         id: 'el_1',
         type: 'block',
         name: '1. Описание мероприятия',
         props: {
           text: 'Приглашаем студентов РТУ МИРЭА принять участие в чемпионате по продуктовому программированию и разработке.'
         },
         style: {
           backgroundColor: '#f8fafc',
           color: '#1e293b',
           borderRadius: 8,
           padding: 16,
           fontSize: 14,
           fontWeight: '400'
         }
       },
       {
         id: 'el_2',
         type: 'input',
         name: '2. Регистрация команды',
         props: {
           label: 'Состав команды (поиск студентов по СДО или внешние участники)',
           placeholder: 'Введите ФИО участника или выберите из базы...',
           inputType: 'text',
           bindingType: 'system_db',
           systemField: 'team_members',
           jsonKey: ''
         },
         style: {
           backgroundColor: '#ffffff',
           color: '#1e293b',
           borderRadius: 8,
           padding: 16,
           fontSize: 14,
           fontWeight: '400'
         }
       },
       {
         id: 'el_doc',
         type: 'document',
         name: '3. Положение о чемпионате',
         props: {
           text: 'Положение_о_чемпионате_Кубок_ИРИП.pdf',
           url: ''
         },
         style: {
           backgroundColor: '#ffffff',
           color: '#19468D',
           borderRadius: 8,
           padding: 14,
           fontSize: 14,
           fontWeight: '500'
         }
       }
     ]
   },
   {
     id: 'tab_participants',
     title: 'Участники',
     groupName: '',
     selectedForGroup: false,
     elements: []
   },
   {
     id: 'tab_decl',
     title: 'Декларация',
     groupName: '',
     selectedForGroup: false,
     elements: [
       {
         id: 'el_3',
         type: 'input',
         name: 'User Cases проекта',
         props: {
           label: 'Пользовательские сценарии и критерии приёмки',
           placeholder: 'Опишите основные сценарии работы системы...',
           inputType: 'textarea',
           bindingType: 'custom_json',
           systemField: '',
           jsonKey: 'user_cases'
         },
         style: {
           backgroundColor: '#ffffff',
           color: '#1e293b',
           borderRadius: 8,
           padding: 16,
           fontSize: 14,
           fontWeight: '400'
         }
       }
     ]
   }
 ]
})

const activeTabIndex = ref(0)
const selectedElementIndex = ref(0)

const currentTab = computed(() => structure.value.tabs[activeTabIndex.value])
const selectedElement = computed(() => currentTab.value?.elements[selectedElementIndex.value])

const selectTab = (idx) => {
 activeTabIndex.value = idx
 selectedElementIndex.value = 0
 sectionCollapsed.value = false
}

const createTab = () => {
 structure.value.tabs.push({
   id: 'tab_' + Date.now(),
   title: 'Новый раздел',
   groupName: '',
   selectedForGroup: false,
   elements: []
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
   alert('Отметьте галочками минимум 2 вкладки для объединения.')
   return
 }
 const groupName = prompt('Название группы вкладок:', 'Документы')
 if (groupName) {
   selected.forEach((t) => {
     t.groupName = groupName
     t.selectedForGroup = false
   })
 }
}

const defaultNames = {
 block: 'Информационный блок',
 text: 'Текстовый абзац',
 input: 'Поле регистрации',
 button: 'Кнопка действия',
 document: 'Прикреплённый документ',
 img: 'Баннер мероприятия',
 link: 'Внешняя ссылка'
}

const addElement = (type) => {
 if (!currentTab.value) return
 const newEl = {
   id: 'el_' + Date.now(),
   type,
   name: defaultNames[type] || 'Элемент',
   props: {
     text: type === 'button' ? 'Зарегистрироваться' : 'Текст раздела мероприятия',
     label: 'Новое поле формы',
     placeholder: 'Введите данные...',
     url: '',
     inputType: 'text',
     bindingType: 'custom_json',
     systemField: 'phone',
     jsonKey: 'field_' + (currentTab.value.elements.length + 1)
   },
   style: {
     backgroundColor: type === 'button' ? '#19468D' : '#ffffff',
     color: type === 'button' ? '#ffffff' : '#1e293b',
     borderRadius: 8,
     padding: 14,
     fontSize: 14,
     fontWeight: type === 'button' ? '600' : '400'
   }
 }
 currentTab.value.elements.push(newEl)
 selectedElementIndex.value = currentTab.value.elements.length - 1
}

const moveElement = (idx, dir) => {
 const list = currentTab.value?.elements
 if (!list) return
 const target = idx + dir
 if (target < 0 || target >= list.length) return
 const [item] = list.splice(idx, 1)
 list.splice(target, 0, item)
 selectedElementIndex.value = target
}

const removeElement = (idx) => {
 currentTab.value.elements.splice(idx, 1)
 selectedElementIndex.value = Math.max(0, idx - 1)
}

const applyPagePreset = (preset) => {
 if (!currentTab.value) return
 if (preset === 'description') {
   currentTab.value.title = 'Общее'
   currentTab.value.elements = [
     {
       id: 'desc_1',
       type: 'block',
       name: 'Официальная информация',
       props: { text: 'Регламент, этапы проведения и требования к участникам мероприятия РТУ МИРЭА.' },
       style: { backgroundColor: '#f8fafc', color: '#1e293b', borderRadius: 8, padding: 16, fontSize: 14, fontWeight: '400' }
     },
     {
       id: 'desc_2',
       type: 'document',
       name: 'Положение о чемпионате',
       props: { text: 'Положение_о_мероприятии.pdf', url: '' },
       style: { backgroundColor: '#ffffff', color: '#19468D', borderRadius: 8, padding: 14, fontSize: 14, fontWeight: '500' }
     }
   ]
 } else if (preset === 'registration') {
   currentTab.value.title = 'Регистрация'
   currentTab.value.elements = [
     {
       id: 'p_1',
       type: 'input',
       name: 'ФИО участника',
       props: { label: 'ФИО участника (из профиля СДО)', placeholder: 'Иванов Иван Иванович', inputType: 'text', bindingType: 'system_db', systemField: 'full_name' },
       style: { backgroundColor: '#f8fafc', color: '#1e293b', borderRadius: 8, padding: 14, fontSize: 14, fontWeight: '400' }
     },
     {
       id: 'p_2',
       type: 'input',
       name: 'Учебная группа',
       props: { label: 'Учебная группа (из профиля СДО)', placeholder: 'ИКБО-01-23', inputType: 'text', bindingType: 'system_db', systemField: 'group_or_dept' },
       style: { backgroundColor: '#f8fafc', color: '#1e293b', borderRadius: 8, padding: 14, fontSize: 14, fontWeight: '400' }
     },
     {
       id: 'p_3',
       type: 'input',
       name: 'Контактный телефон',
       props: { label: 'Контактный телефон', placeholder: '+7 (___) ___-__-__', inputType: 'tel', bindingType: 'system_db', systemField: 'phone' },
       style: { backgroundColor: '#ffffff', color: '#1e293b', borderRadius: 8, padding: 14, fontSize: 14, fontWeight: '400' }
     },
     {
       id: 'p_4',
       type: 'button',
       name: 'Кнопка отправки',
       props: { text: 'Подать заявку на участие' },
       style: { backgroundColor: '#19468D', color: '#ffffff', borderRadius: 6, padding: 12, fontSize: 14, fontWeight: '600' }
     }
   ]
 } else if (preset === 'desc_and_reg') {
   currentTab.value.title = 'Курс'
   currentTab.value.elements = [
     {
       id: 'dr_1',
       type: 'block',
       name: 'Условия участия',
       props: { text: 'Краткое описание формата, ключевых дат и правил регистрации команд.' },
       style: { backgroundColor: '#f8fafc', color: '#1e293b', borderRadius: 8, padding: 16, fontSize: 14, fontWeight: '400' }
     },
     {
       id: 'dr_2',
       type: 'input',
       name: 'Команда',
       props: { label: 'Состав команды', placeholder: 'Поиск студентов МИРЭА...', inputType: 'text', bindingType: 'system_db', systemField: 'team_members' },
       style: { backgroundColor: '#ffffff', color: '#1e293b', borderRadius: 8, padding: 14, fontSize: 14, fontWeight: '400' }
     },
     {
       id: 'dr_3',
       type: 'button',
       name: 'Кнопка записи',
       props: { text: 'Зарегистрироваться' },
       style: { backgroundColor: '#19468D', color: '#ffffff', borderRadius: 6, padding: 12, fontSize: 14, fontWeight: '600' }
     }
   ]
 } else if (preset === 'declaration') {
   currentTab.value.title = 'Декларация'
   currentTab.value.elements = [
     {
       id: 'd_1',
       type: 'text',
       name: 'Заголовок раздела',
       props: { text: 'Паспорт проекта и пользовательские сценарии' },
       style: { backgroundColor: 'transparent', color: '#19468D', borderRadius: 0, padding: 4, fontSize: 16, fontWeight: '600' }
     },
     {
       id: 'd_2',
       type: 'input',
       name: 'User Cases (JSON)',
       props: { label: 'User Cases и критерии приёмки', placeholder: 'Опишите функционал...', inputType: 'textarea', bindingType: 'custom_json', jsonKey: 'user_cases' },
       style: { backgroundColor: '#ffffff', color: '#1e293b', borderRadius: 8, padding: 14, fontSize: 14, fontWeight: '400' }
     },
     {
       id: 'd_3',
       type: 'button',
       name: 'Сохранение',
       props: { text: 'Сохранить декларацию' },
       style: { backgroundColor: '#19468D', color: '#ffffff', borderRadius: 6, padding: 12, fontSize: 14, fontWeight: '600' }
     }
   ]
 }
 selectedElementIndex.value = 0
}

const insertBlockTemplate = (tpl) => {
 if (!currentTab.value) return
 if (tpl === 'team_reg') {
   currentTab.value.elements.push({
     id: 'tpl_' + Date.now(),
     type: 'input',
     name: 'Командная запись (СДО + внешние)',
     props: {
       label: 'Участники команды',
       placeholder: 'Начните вводить ФИО студента из СДО...',
       inputType: 'text',
       bindingType: 'system_db',
       systemField: 'team_members'
     },
     style: { backgroundColor: '#f8fafc', color: '#1e293b', borderRadius: 8, padding: 14, fontSize: 14, fontWeight: '400' }
   })
 } else if (tpl === 'solution_submit') {
   currentTab.value.elements.push({
     id: 'tpl_' + Date.now(),
     type: 'input',
     name: 'Сдача решения (GitHub / Демо)',
     props: {
       label: 'Ссылка на репозиторий или архив с решением',
       placeholder: 'https://github.com/...',
       inputType: 'url',
       bindingType: 'custom_json',
       jsonKey: 'repo_url'
     },
     style: { backgroundColor: '#f8fafc', color: '#1e293b', borderRadius: 8, padding: 14, fontSize: 14, fontWeight: '400' }
   })
 }
}

const computeElementStyle = (el) => {
 if (el.type === 'button') {
   return {
     padding: '4px 0',
     backgroundColor: 'transparent'
   }
 }
 return {
   backgroundColor: el.style.backgroundColor,
   color: el.style.color,
   borderRadius: el.style.borderRadius + 'px',
   padding: el.style.padding + 'px',
   fontSize: el.style.fontSize + 'px',
   fontWeight: el.style.fontWeight
 }
}

const generateElementStyleWithAI = () => {
 if (!selectedElement.value) return
 if (aiStylePrompt.value.toLowerCase().includes('важн')) {
   selectedElement.value.style.backgroundColor = '#FEF3C7'
   selectedElement.value.style.color = '#78350F'
 } else {
   selectedElement.value.style.backgroundColor = '#F0F4FA'
   selectedElement.value.style.color = '#19468D'
 }
 selectedElement.value.style.borderRadius = 8
 selectedElement.value.style.padding = 16
 aiStylePrompt.value = ''
}

const emitPublish = () => {
 emit('publish', {
   title: eventTitle.value,
   structure_json: structure.value
 })
}
</script>

<style scoped>
/* Дизайн-система СДО РТУ МИРЭА (Moodle Boost UI) */
.mirea-lms-page {
 --mirea-blue: #19468D;
 --mirea-blue-hover: #12356E;
 --mirea-blue-soft: #EEF3FA;
 --mirea-link: #1D56B3;
 --mirea-bg: #F8F9FA;
 --mirea-surface: #FFFFFF;
 --mirea-border: #DEE2E6;
 --mirea-text: #1E293B;
 --mirea-muted: #64748B;

 font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
 color: var(--mirea-text);
 background-color: var(--mirea-bg);
 min-height: 100vh;
}

/* Верхний синий навбар #19468D */
.mirea-navbar {
 background-color: var(--mirea-blue);
 color: #ffffff;
 height: 60px;
 box-shadow: 0 1px 3px rgba(0, 0, 0, 0.12);
}

.mirea-navbar-inner {
 max-width: 1400px;
 height: 100%;
 margin: 0 auto;
 padding: 0 24px;
 display: flex;
 align-items: center;
 justify-content: space-between;
 gap: 20px;
}

.mirea-brand {
 display: flex;
 align-items: center;
 gap: 12px;
}

.mirea-crest {
 width: 34px;
 height: 34px;
 flex-shrink: 0;
}

.mirea-brand-title {
 font-size: 17px;
 font-weight: 700;
 letter-spacing: -0.01em;
 white-space: nowrap;
}

.mirea-top-links {
 display: flex;
 align-items: center;
 gap: 6px;
 height: 100%;
}

.mirea-top-links a {
 color: rgba(255, 255, 255, 0.9);
 text-decoration: none;
 font-size: 14px;
 padding: 0 12px;
 height: 100%;
 display: flex;
 align-items: center;
 border-bottom: 3px solid transparent;
 transition: background-color 0.15s, color 0.15s;
}

.mirea-top-links a:hover {
 background-color: rgba(255, 255, 255, 0.08);
 color: #ffffff;
}

.mirea-top-links a.active {
 color: #ffffff;
 font-weight: 500;
 border-bottom-color: #ffffff;
}

.mirea-user-controls {
 display: flex;
 align-items: center;
 gap: 14px;
}

.mirea-notif-btn {
 position: relative;
 background: transparent;
 border: none;
 color: #ffffff;
 cursor: pointer;
 padding: 4px;
 display: flex;
 align-items: center;
}

.mirea-notif-badge {
 position: absolute;
 top: -3px;
 right: -5px;
 background: #DC2626;
 color: #ffffff;
 font-size: 10px;
 font-weight: 700;
 padding: 1px 4px;
 border-radius: 4px;
 line-height: 1.2;
}

.mirea-avatar {
 width: 34px;
 height: 34px;
 border-radius: 50%;
 background: #E2E8F0;
 color: var(--mirea-blue);
 font-size: 13px;
 font-weight: 600;
 display: flex;
 align-items: center;
 justify-content: center;
}

/* Основной контейнер */
.mirea-container {
 max-width: 1400px;
 margin: 0 auto;
 padding: 20px 24px 40px;
}

/* Фирменный жёлто-оранжевый баннер оповещения СДО МИРЭА */
.mirea-alert-banner {
 display: flex;
 align-items: center;
 gap: 18px;
 background: linear-gradient(90deg, #FFF8E6 0%, #FDECC8 100%);
 border: 1px solid #E5A93B;
 border-radius: 12px;
 padding: 16px 22px;
 margin-bottom: 24px;
 box-shadow: 0 2px 6px rgba(180, 110, 15, 0.08);
}

.mirea-alert-icon-wrap {
 width: 52px;
 height: 52px;
 border-radius: 50%;
 background: rgba(200, 108, 12, 0.2);
 display: flex;
 align-items: center;
 justify-content: center;
 flex-shrink: 0;
}

.mirea-alert-icon-inner {
 width: 40px;
 height: 40px;
 border-radius: 50%;
 background: #C86C0C;
 display: flex;
 align-items: center;
 justify-content: center;
}

.mirea-alert-content {
 flex: 1;
}

.mirea-alert-title {
 font-size: 15px;
 font-weight: 700;
 color: #78350F;
 margin-bottom: 4px;
}

.mirea-alert-text {
 margin: 0;
 font-size: 13.5px;
 line-height: 1.45;
 color: #78350F;
}

.mirea-alert-close {
 background: transparent;
 border: none;
 color: #92400E;
 font-size: 16px;
 cursor: pointer;
 padding: 4px;
 align-self: flex-start;
}

/* Заголовок страницы и хлебные крошки */
.mirea-page-header {
 margin-bottom: 20px;
}

.mirea-breadcrumbs {
 display: flex;
 align-items: center;
 gap: 8px;
 font-size: 13px;
 color: var(--mirea-muted);
 margin-bottom: 10px;
}

.mirea-breadcrumbs a {
 color: var(--mirea-link);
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

.mirea-title-edit {
 flex: 1;
 min-width: 280px;
}

.mirea-h1-input {
 width: 100%;
 max-width: 560px;
 font-size: 26px;
 font-weight: 700;
 color: #111827;
 background: transparent;
 border: 1px solid transparent;
 border-radius: 6px;
 padding: 4px 8px;
 margin-left: -8px;
 transition: border-color 0.15s, background-color 0.15s;
}

.mirea-h1-input:hover,
.mirea-h1-input:focus {
 background: #ffffff;
 border-color: #CBD5E1;
 outline: none;
}

.mirea-header-actions {
 display: flex;
 align-items: center;
 gap: 10px;
}

.mirea-btn-primary {
 background: var(--mirea-blue);
 color: #ffffff;
 border: 1px solid var(--mirea-blue);
 border-radius: 6px;
 padding: 9px 18px;
 font-size: 14px;
 font-weight: 500;
 cursor: pointer;
 transition: background-color 0.15s;
}

.mirea-btn-primary:hover {
 background: var(--mirea-blue-hover);
}

.mirea-btn-secondary {
 background: #ffffff;
 color: var(--mirea-text);
 border: 1px solid var(--mirea-border);
 border-radius: 6px;
 padding: 9px 16px;
 font-size: 14px;
 font-weight: 500;
 cursor: pointer;
}

.mirea-btn-secondary:hover {
 background: #F1F5F9;
}

/* Вкладки курса Moodle */
.mirea-course-tabs {
 border-bottom: 1px solid var(--mirea-border);
}

.mirea-tabs-list {
 display: flex;
 align-items: center;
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
 display: flex;
 align-items: center;
 gap: 8px;
 white-space: nowrap;
 transition: color 0.15s, border-color 0.15s;
}

.mirea-course-tab:hover {
 color: var(--mirea-blue);
 background: rgba(25, 70, 141, 0.04);
}

.mirea-course-tab.active {
 color: var(--mirea-blue);
 font-weight: 600;
 border-bottom-color: var(--mirea-blue);
}

.mirea-tab-group-pill {
 font-size: 11px;
 background: var(--mirea-blue-soft);
 color: var(--mirea-blue);
 padding: 2px 6px;
 border-radius: 4px;
}

.mirea-tab-add {
 color: var(--mirea-link);
 font-size: 13.5px;
}

/* Рабочая сетка 3 колонки */
.mirea-workspace {
 display: grid;
 grid-template-columns: 270px minmax(0, 1fr) 295px;
 gap: 20px;
 align-items: start;
}

.mirea-workspace.is-preview {
 grid-template-columns: 1fr;
 max-width: 960px;
 margin: 0 auto;
}

.mirea-card {
 background: var(--mirea-surface);
 border: 1px solid var(--mirea-border);
 border-radius: 10px;
 overflow: hidden;
 box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
}

/* Левая панель */
.mirea-seg-control {
 display: grid;
 grid-template-columns: repeat(3, 1fr);
 background: #F1F5F9;
 border-bottom: 1px solid var(--mirea-border);
}

.mirea-seg-control button {
 background: transparent;
 border: none;
 border-bottom: 2px solid transparent;
 padding: 11px 6px;
 font-size: 13px;
 font-weight: 500;
 color: #475569;
 cursor: pointer;
}

.mirea-seg-control button.active {
 background: #ffffff;
 color: var(--mirea-blue);
 font-weight: 600;
 border-bottom-color: var(--mirea-blue);
}

.mirea-sidebar-body {
 padding: 16px;
 display: flex;
 flex-direction: column;
 gap: 12px;
}

.mirea-subhead {
 font-size: 12px;
 font-weight: 700;
 text-transform: uppercase;
 letter-spacing: 0.04em;
 color: var(--mirea-muted);
}

.mirea-tool-grid {
 display: grid;
 grid-template-columns: 1fr 1fr;
 gap: 8px;
}

.mirea-tool-card {
 display: flex;
 align-items: center;
 gap: 8px;
 background: #ffffff;
 border: 1px solid var(--mirea-border);
 border-radius: 7px;
 padding: 9px 10px;
 font-size: 13px;
 font-weight: 500;
 color: var(--mirea-text);
 cursor: pointer;
 text-align: left;
 transition: all 0.15s;
}

.mirea-tool-card:hover {
 border-color: var(--mirea-blue);
 background: var(--mirea-blue-soft);
 color: var(--mirea-blue);
}

.mirea-tool-ico {
 width: 22px;
 height: 22px;
 border-radius: 5px;
 background: var(--mirea-blue-soft);
 display: flex;
 align-items: center;
 justify-content: center;
 flex-shrink: 0;
}

.mirea-tool-ico img {
 width: 14px;
 height: 14px;
 object-fit: contain;
 object-fit: contain;
 filter: brightness(0) saturate(100%) invert(21%) sepia(67%) saturate(2258%) hue-rotate(205deg) brightness(91%) contrast(93%);
}

.mirea-ico-aa {
 font-size: 12px;
 font-weight: 700;
 color: var(--mirea-blue);
}

.mirea-divider {
 height: 1px;
 background: #E2E8F0;
 margin: 2px 0;
}

/* Дерево структуры (в стиле навигации курса МИРЭА) */
.mirea-tree-list {
 display: flex;
 flex-direction: column;
 gap: 4px;
}

.mirea-tree-item {
 display: flex;
 align-items: center;
 gap: 8px;
 padding: 8px 10px;
 border-radius: 6px;
 font-size: 13.5px;
 color: #334155;
 cursor: pointer;
 border: 1px solid transparent;
 transition: background-color 0.12s;
}

.mirea-tree-item:hover {
 background: #F1F5F9;
}

.mirea-tree-item.active {
 background: var(--mirea-blue-soft);
 color: var(--mirea-blue);
 font-weight: 600;
 border-color: #CBD5E1;
}

.mirea-tree-chevron {
 font-size: 15px;
 color: var(--mirea-muted);
 line-height: 1;
}

.mirea-tree-name {
 flex: 1;
 white-space: nowrap;
 overflow: hidden;
 text-overflow: ellipsis;
}

.mirea-tree-actions {
 display: flex;
 align-items: center;
 gap: 2px;
}

.mirea-icon-mini {
 background: transparent;
 border: none;
 color: #64748B;
 font-size: 12px;
 padding: 2px 5px;
 border-radius: 4px;
 cursor: pointer;
}

.mirea-icon-mini:hover:not(:disabled) {
 background: #E2E8F0;
 color: #0F172A;
}

.mirea-icon-mini.danger:hover {
 background: #FEE2E2;
 color: #DC2626;
}

.mirea-icon-mini:disabled {
 opacity: 0.3;
 cursor: default;
}

.mirea-btn-pair {
 display: grid;
 grid-template-columns: 1fr 1fr;
 gap: 8px;
}

.mirea-btn-outline {
 background: #ffffff;
 color: var(--mirea-blue);
 border: 1px solid #CBD5E1;
 border-radius: 6px;
 padding: 7px 10px;
 font-size: 13px;
 font-weight: 500;
 cursor: pointer;
}

.mirea-btn-outline:hover {
 background: var(--mirea-blue-soft);
 border-color: var(--mirea-blue);
}

.mirea-inline-edit {
 flex: 1;
 border: none;
 background: transparent;
 font-size: 13.5px;
 color: inherit;
 font-weight: inherit;
 outline: none;
 width: 100%;
}

.mirea-preset-list {
 display: flex;
 flex-direction: column;
 gap: 8px;
}

.mirea-preset-card {
 display: flex;
 flex-direction: column;
 gap: 3px;
 background: #ffffff;
 border: 1px solid var(--mirea-border);
 border-left: 3px solid var(--mirea-blue);
 border-radius: 7px;
 padding: 10px 12px;
 text-align: left;
 cursor: pointer;
 transition: background-color 0.15s;
}

.mirea-preset-card:hover {
 background: var(--mirea-blue-soft);
}

.mirea-preset-card strong {
 font-size: 13.5px;
 color: var(--mirea-blue);
}

.mirea-preset-card span {
 font-size: 12px;
 color: var(--mirea-muted);
}

/* Центральная карточка секции (как блок «Общее» в Moodle МИРЭА) */
.mirea-section-card {
 background: #ffffff;
 border: 1px solid var(--mirea-border);
 border-radius: 12px;
 padding: 20px 24px;
 box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
}

.mirea-section-header {
 display: flex;
 align-items: center;
 justify-content: space-between;
 margin-bottom: 18px;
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
 background: var(--mirea-blue-soft);
 border: none;
 display: flex;
 align-items: center;
 justify-content: center;
 cursor: pointer;
}

.mirea-accordion-circle:hover {
 background: #DCE6F7;
}

.mirea-section-heading {
 margin: 0;
 font-size: 20px;
 font-weight: 700;
 color: #111827;
}

.mirea-collapse-link {
 background: transparent;
 border: none;
 color: var(--mirea-link);
 font-size: 14px;
 font-weight: 500;
 cursor: pointer;
}

.mirea-collapse-link:hover {
 text-decoration: underline;
}

.mirea-section-body {
 display: flex;
 flex-direction: column;
 gap: 14px;
}

.mirea-element-wrapper {
 position: relative;
 border: 1px solid #E2E8F0;
 transition: border-color 0.15s, box-shadow 0.15s;
 cursor: pointer;
}

.mirea-element-wrapper.preview {
 cursor: default;
 border-color: transparent;
}

.mirea-element-wrapper:not(.preview):hover {
 border-color: #93C5FD;
}

.mirea-element-wrapper.selected {
 border: 1.5px solid var(--mirea-blue);
 box-shadow: 0 0 0 3px rgba(25, 70, 141, 0.1);
}

.mirea-selected-pill {
 position: absolute;
 top: -10px;
 right: 12px;
 background: var(--mirea-blue);
 color: #ffffff;
 font-size: 11px;
 font-weight: 600;
 padding: 2px 8px;
 border-radius: 4px;
}

.mirea-block-title {
 font-size: 15px;
 font-weight: 600;
 color: var(--mirea-blue);
 margin-bottom: 6px;
}

.mirea-block-desc,
.mirea-render-text {
 margin: 0;
 line-height: 1.55;
}

.mirea-render-field {
 display: flex;
 flex-direction: column;
 gap: 8px;
}

.mirea-field-header {
 display: flex;
 justify-content: space-between;
 align-items: center;
 gap: 8px;
}

.mirea-field-label {
 font-size: 14px;
 font-weight: 600;
 color: #1E293B;
}

.mirea-data-tag {
 font-size: 11px;
 font-weight: 600;
 padding: 2px 8px;
 border-radius: 4px;
}

.mirea-data-tag.db {
 background: var(--mirea-blue-soft);
 color: var(--mirea-blue);
}

.mirea-data-tag.json {
 background: #F1F5F9;
 color: #475569;
}

.mirea-form-control {
 width: 100%;
 box-sizing: border-box;
 border: 1px solid #CBD5E1;
 border-radius: 6px;
 padding: 9px 12px;
 font-size: 14px;
 color: #1E293B;
 background: #F8FAFC;
 font-family: inherit;
}

.mirea-form-control:not(:disabled) {
 background: #ffffff;
}

.mirea-form-control:focus {
 outline: none;
 border-color: var(--mirea-blue);
 box-shadow: 0 0 0 3px rgba(25, 70, 141, 0.12);
}

.mirea-render-btn {
 border: none;
 padding: 10px 20px;
 font-size: 14px;
 font-weight: 600;
 cursor: pointer;
}

.mirea-render-resource {
 display: flex;
 align-items: center;
 gap: 10px;
}

.mirea-resource-badge {
 background: #DC2626;
 color: #ffffff;
 font-size: 11px;
 font-weight: 700;
 padding: 3px 7px;
 border-radius: 4px;
}

.mirea-resource-badge.link {
 background: var(--mirea-blue);
}

.mirea-resource-link {
 color: var(--mirea-link);
 text-decoration: none;
 font-weight: 500;
}

.mirea-resource-link:hover {
 text-decoration: underline;
}

.mirea-banner-img {
 width: 100%;
 border-radius: 8px;
 display: block;
}

.mirea-banner-placeholder {
 background: linear-gradient(135deg, #0F172A 0%, #19468D 100%);
 color: #ffffff;
 border-radius: 8px;
 padding: 28px 20px;
 text-align: center;
 display: flex;
 flex-direction: column;
 gap: 4px;
}

.mirea-banner-placeholder span {
 font-size: 16px;
 font-weight: 600;
}

.mirea-banner-placeholder small {
 color: rgba(255, 255, 255, 0.75);
 font-size: 12.5px;
}

.mirea-empty-state {
 border: 1.5px dashed #CBD5E1;
 border-radius: 10px;
 padding: 36px 20px;
 text-align: center;
 background: #F8FAFC;
}

.mirea-empty-state p {
 margin: 0 0 4px;
 font-size: 15px;
 font-weight: 600;
 color: #334155;
}

.mirea-empty-state span {
 font-size: 13px;
 color: var(--mirea-muted);
}

.mirea-quick-add-btn {
 width: 100%;
 background: #F8FAFC;
 border: 1.5px dashed #93C5FD;
 border-radius: 8px;
 padding: 11px;
 font-size: 14px;
 font-weight: 500;
 color: var(--mirea-link);
 cursor: pointer;
 transition: background-color 0.15s, border-color 0.15s;
}

.mirea-quick-add-btn:hover {
 background: var(--mirea-blue-soft);
 border-color: var(--mirea-blue);
}

/* Правый инспектор */
.mirea-inspector-header {
 padding: 14px 16px;
 background: #F8FAFC;
 border-bottom: 1px solid var(--mirea-border);
 display: flex;
 align-items: center;
 justify-content: space-between;
}

.mirea-inspector-header h3 {
 margin: 0;
 font-size: 14.5px;
 font-weight: 600;
 color: #111827;
}

.mirea-type-pill {
 font-size: 11.5px;
 font-weight: 600;
 background: var(--mirea-blue-soft);
 color: var(--mirea-blue);
 padding: 2px 8px;
 border-radius: 4px;
}

.mirea-field-group {
 display: flex;
 flex-direction: column;
 gap: 5px;
}

.mirea-field-group label {
 font-size: 12.5px;
 font-weight: 500;
 color: #475569;
}

.mirea-input {
 width: 100%;
 box-sizing: border-box;
 border: 1px solid #CBD5E1;
 border-radius: 6px;
 padding: 7px 10px;
 font-size: 13.5px;
 color: #1E293B;
 background: #ffffff;
 font-family: inherit;
}

.mirea-input:focus {
 outline: none;
 border-color: var(--mirea-blue);
}

.mirea-range-header {
 display: flex;
 justify-content: space-between;
 align-items: center;
 font-size: 12.5px;
}

.mirea-range-header span {
 font-weight: 600;
 color: var(--mirea-blue);
}

.mirea-slider {
 width: 100%;
 accent-color: var(--mirea-blue);
}

.mirea-color-picker-row {
 display: flex;
 align-items: center;
 justify-content: space-between;
 font-size: 13px;
 color: #334155;
}

.mirea-swatches {
 display: flex;
 align-items: center;
 gap: 5px;
}

.mirea-swatch {
 width: 20px;
 height: 20px;
 border-radius: 50%;
 border: 1px solid #CBD5E1;
 cursor: pointer;
 padding: 0;
}

.mirea-swatch.active {
 outline: 2px solid var(--mirea-blue);
 outline-offset: 1px;
}

.mirea-color-native {
 width: 24px;
 height: 24px;
 border: none;
 background: transparent;
 padding: 0;
 cursor: pointer;
}

.mirea-ai-box {
 background: #F8FAFC;
 border: 1px solid #E2E8F0;
 border-radius: 8px;
 padding: 12px;
 display: flex;
 flex-direction: column;
 gap: 8px;
}

.mirea-ai-title {
 font-size: 12.5px;
 font-weight: 600;
 color: var(--mirea-blue);
}

.mirea-btn-ai {
 width: 100%;
 background: #ffffff;
 color: var(--mirea-blue);
 border: 1px solid var(--mirea-blue);
 border-radius: 6px;
 padding: 8px 12px;
 font-size: 13px;
 font-weight: 600;
 cursor: pointer;
 transition: all 0.15s;
}

.mirea-btn-ai:hover {
 background: var(--mirea-blue);
 color: #ffffff;
}

.mt-8 {
 margin-top: 8px;
}

@media (max-width: 1080px) {
 .mirea-workspace {
   grid-template-columns: 1fr;
 }
 .mirea-top-links {
   display: none;
 }
}
</style>


