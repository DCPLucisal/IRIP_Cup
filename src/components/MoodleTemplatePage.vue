<script setup>
import {
  computed,
  onMounted,
  onBeforeUnmount,
  watch,
  ref,
  nextTick
} from 'vue'

import { useRouter } from 'vue-router'
import ProfilePage from '@/components/ProfilePage.vue'

import coursesHtml from '@/templates/moodle/courses.html?raw'
import homeHtml from '@/templates/moodle/home.html?raw'

const props = defineProps({
  page: {
    type: String,
    required: true
  },
  role: {
    type: String,
    default: 'student'
  },
  user: {
    type: Object,
    default: () => ({})
  },
  courses: {
    type: Array,
    default: () => []
  }
})

const router = useRouter()
const isUserMenuOpen = ref(false)

const roleBase = computed(() => `/${props.role}`)

const templates = {
  courses: coursesHtml,
  home: homeHtml
}

const template = computed(() => {
  return templates[props.page] || homeHtml
})

const bodyClasses = {
  courses: 'limitedwidth page-mycourses format-site path-my chrome dir-ltr lang-ru pagelayout-mycourses course-1 context-1 theme uses-drawers',
  home: 'limitedwidth format-site course path-site chrome dir-ltr lang-ru pagelayout-frontpage course-1 context-2 theme uses-drawers',
  profile: 'limitedwidth format-site path-user chrome dir-ltr lang-ru pagelayout-mypublic course-1 context-1778675 theme uses-drawers'
}

function applyBodyClass() {
  document.body.className = bodyClasses[props.page] || bodyClasses.home
}

function navigateTo(page) {
  isUserMenuOpen.value = false

  if (props.role === 'organizer' && page === 'courses') {
    router.push('/organizer/home')
    return
  }

  router.push(`${roleBase.value}/${page}`)
}

function hideOrganizerCourses() {
  if (props.role !== 'organizer') return

  nextTick(() => {
    const links = document.querySelectorAll(
      '.moodle-source-page a[href]'
    )

    links.forEach(link => {
      const href = link.getAttribute('href') || ''
      const text = link.textContent.trim().toLowerCase()

      if (
        href.includes('/my/courses.php') ||
        text === 'мои курсы'
      ) {
        link.style.display = 'none'
      }
    })
  })
}

function handleTemplateClick(event) {
  const avatar = event.target.closest('#user-menu-toggle')

  if (avatar) {
    event.preventDefault()
    isUserMenuOpen.value = !isUserMenuOpen.value
    return
  }

  const link = event.target.closest('a[href]')

  if (!link) return

  const href = link.getAttribute('href') || ''

  if (href.includes('/my/courses.php')) {
    event.preventDefault()

    if (props.role === 'organizer') {
      navigateTo('home')
    } else {
      navigateTo('courses')
    }

    return
  }

  if (href.includes('/user/profile.php')) {
    event.preventDefault()
    navigateTo('profile')
    return
  }

  if (
    href.includes('/?redirect=0') ||
    href.includes('/my/') ||
    href === 'https://online-edu.mirea.ru/'
  ) {
    event.preventDefault()
    navigateTo('home')
    return
  }

  if (href.includes('online-edu.mirea.ru')) {
    event.preventDefault()
  }
}

function handleOutsideClick(event) {
  if (
    !event.target.closest('#user-menu-toggle') &&
    !event.target.closest('.custom-user-menu')
  ) {
    isUserMenuOpen.value = false
  }
}

watch(
  () => props.page,
  () => {
    applyBodyClass()
    isUserMenuOpen.value = false
    hideOrganizerCourses()
  },
  { immediate: true }
)

watch(
  () => props.role,
  () => {
    isUserMenuOpen.value = false
    hideOrganizerCourses()
  }
)

onMounted(() => {
  document.addEventListener('click', handleTemplateClick)
  document.addEventListener('click', handleOutsideClick)

  hideOrganizerCourses()
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleTemplateClick)
  document.removeEventListener('click', handleOutsideClick)

  document.body.className = ''
})
</script>

<template>
  <div class="moodle-source-page">
    <ProfilePage
      v-if="page === 'profile'"
      :role="role"
      :user="user"
      :courses="courses"
    />

    <div
      v-else
      v-html="template"
    ></div>

    <div
      v-if="isUserMenuOpen"
      class="custom-user-menu"
    >
      <div class="custom-user-menu-header">
        <strong>Меню пользователя</strong>
      </div>

      <button
        type="button"
        @click="navigateTo('profile')"
      >
        Профиль
      </button>

      <button
        type="button"
        @click="navigateTo('home')"
      >
        В начало
      </button>

      <button
        v-if="role !== 'organizer'"
        type="button"
        @click="navigateTo('courses')"
      >
        Мои курсы
      </button>
    </div>
  </div>
</template>

<style>
.moodle-source-page {
  position: relative;
  min-height: 100%;
}

.custom-user-menu {
  position: fixed;
  z-index: 9999;
  top: 65px;
  right: 20px;
  width: 240px;
  padding: 8px 0;
  background: #fff;
  border: 1px solid #dee2e6;
  border-radius: 4px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, .15);
}

.custom-user-menu-header {
  padding: 12px 16px;
  border-bottom: 1px solid #eee;
  color: #333;
}

.custom-user-menu button {
  display: block;
  width: 100%;
  padding: 11px 16px;
  border: none;
  background: transparent;
  color: #333;
  text-align: left;
  cursor: pointer;
  font-size: 14px;
}

.custom-user-menu button:hover {
  background: #f2f4f6;
  color: #0f6cbf;
}
</style>