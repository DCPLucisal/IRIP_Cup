
<template>
  <div class="sdo-shell">
    <header class="topbar">
      <div class="brand">
        <img src="@/assets/logo.svg" alt="" />
        <span>
          Дистанционное обучение<br />
          <small>РТУ МИРЭА</small>
        </span>
      </div>

      <nav class="top-links">
        <RouterLink :to="homeLink">В начало</RouterLink>
        <RouterLink to="/student/courses">Мои курсы</RouterLink>
        <a href="#">Все дисциплины</a>
        <a href="#">Телефоны уч. отд.</a>
        <a href="#">Пересдачи</a>
      </nav>

      <div class="user-chip">
        ИИ <span>Иванов Иван Иванович</span>
      </div>
    </header>

    <div class="layout-body">
      <aside class="sidebar">
        <div class="side-caption">Навигация</div>

        <RouterLink :to="homeLink">
          ⌂ <span>В начало</span>
        </RouterLink>

        <RouterLink to="/student/courses">
          ▤ <span>Мои курсы</span>
        </RouterLink>

        <RouterLink :to="profileLink">
          ◉ <span>Профиль</span>
        </RouterLink>

        <div class="side-caption">Рабочие пространства</div>

        <RouterLink to="/teacher">
          Преподаватель
        </RouterLink>

        <RouterLink to="/organizer">
          Организатор
        </RouterLink>
      </aside>

      <main class="main-area">
        <slot />
      </main>
    </div>

    <footer class="footer">
      Дистанционное обучение РТУ МИРЭА
    </footer>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import '@/assets/sdo.css'

const route = useRoute()

const currentRole = computed(() => {
  if (route.path.startsWith('/teacher')) return 'teacher'
  if (route.path.startsWith('/organizer')) return 'organizer'
  return 'student'
})

const homeLink = computed(() => {
  const routes = {
    student: '/student/home',
    teacher: '/teacher',
    organizer: '/organizer'
  }

  return routes[currentRole.value]
})

const profileLink = computed(() => {
  const routes = {
    student: '/student/profile',
    teacher: '/teacher/profile',
    organizer: '/organizer/profile'
  }

  return routes[currentRole.value]
})
</script>
