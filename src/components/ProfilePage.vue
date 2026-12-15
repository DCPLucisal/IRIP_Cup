
<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const props = defineProps({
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

const roleNames = {
  student: 'Студент',
  teacher: 'Преподаватель',
  organizer: 'Организатор'
}

const roleSections = {
  student: 'Информация о курсах',
  teacher: 'Преподавательская деятельность',
  organizer: 'Организационная деятельность'
}

const roleName = computed(() => {
  return roleNames[props.role] || 'Пользователь'
})

const sectionName = computed(() => {
  return roleSections[props.role] || 'Информация'
})

const fullName = computed(() => {
  return props.user.fullName || 'Иванов Иван Иванович'
})

const initials = computed(() => {
  return fullName.value
    .split(' ')
    .filter(Boolean)
    .map(word => word[0])
    .slice(0, 2)
    .join('')
    .toUpperCase()
})

const profileFields = computed(() => [
  {
    label: 'Адрес электронной почты',
    value: props.user.email || 'Не указан'
  },
  {
    label: 'Страна',
    value: props.user.country || 'Россия'
  },
  {
    label: 'Город',
    value: props.user.city || 'Не указан'
  },
  {
    label: 'Часовой пояс',
    value: props.user.timezone || 'Europe/Moscow'
  },
  {
    label: 'Согласие на обработку персональных данных',
    value: props.user.consent || 'Не указано'
  }
])

function goHome() {
  router.push(`/${props.role}/home`)
}

function goCourses() {
  router.push(`/${props.role}/courses`)
}
</script>

<template>
  <div class="profile-page">

    <div class="profile-navigation">
      <button
        class="profile-back-button"
        type="button"
        title="Вернуться на главную"
        @click="goHome"
      >
        <span>←</span>
        <span>На главную</span>
      </button>

      <button
        class="profile-courses-button"
        type="button"
        @click="goCourses"
      >
        Мои курсы
      </button>
    </div>

    <div class="profile-header">
      <div class="profile-avatar">
        {{ initials }}
      </div>

      <div class="profile-heading">
        <h2>{{ fullName }}</h2>
        <p>{{ roleName }}</p>
      </div>
    </div>

    <section class="profile-section">
      <h3>Подробная информация о пользователе</h3>

      <div class="profile-fields">
        <div
          v-for="field in profileFields"
          :key="field.label"
          class="profile-field"
        >
          <div class="field-label">
            {{ field.label }}
          </div>

          <div class="field-value">
            {{ field.value }}
          </div>
        </div>
      </div>
    </section>

    <section class="profile-section">
      <h3>{{ sectionName }}</h3>

      <div
        v-if="courses.length"
        class="profile-courses"
      >
        <button
          v-for="(course, index) in courses"
          :key="index"
          type="button"
          class="profile-course"
          @click="goCourses"
        >
          {{ course.name || course }}
          <span>→</span>
        </button>
      </div>

      <p
        v-else
        class="empty-message"
      >
        Информация пока отсутствует.
      </p>
    </section>

  </div>
</template>

<style scoped>
.profile-page {
  position: relative;
  width: 100%;
  color: #333;
}

.profile-navigation {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 20px;
}

.profile-back-button,
.profile-courses-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 38px;
  padding: 8px 14px;
  border: 1px solid #dee2e6;
  border-radius: 4px;
  background: #fff;
  color: #333;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.2s, color 0.2s;
}

.profile-back-button span:first-child {
  font-size: 21px;
}

.profile-back-button:hover,
.profile-courses-button:hover {
  background: #0f6cbf;
  color: #fff;
}

.profile-header {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 20px 24px;
  margin-bottom: 24px;
  background: #fff;
  border: 1px solid #dee2e6;
  border-radius: 4px;
}

.profile-avatar {
  width: 80px;
  height: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border-radius: 50%;
  background: #0f6cbf;
  color: white;
  font-size: 26px;
  font-weight: 600;
}

.profile-heading h2 {
  margin: 0 0 6px;
  font-size: 24px;
  font-weight: 500;
}

.profile-heading p {
  margin: 0;
  color: #6c757d;
}

.profile-section {
  margin-bottom: 24px;
  padding: 24px;
  background: #fff;
  border: 1px solid #dee2e6;
  border-radius: 4px;
}

.profile-section h3 {
  margin: 0 0 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid #dee2e6;
  font-size: 20px;
  font-weight: 500;
}

.profile-field {
  display: grid;
  grid-template-columns: minmax(220px, 30%) 1fr;
  gap: 16px;
  padding: 12px 0;
  border-bottom: 1px solid #eee;
}

.profile-field:last-child {
  border-bottom: none;
}

.field-label {
  color: #555;
  font-weight: 500;
}

.field-value {
  color: #333;
  overflow-wrap: anywhere;
}

.profile-course {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  padding: 14px 0;
  border: none;
  border-bottom: 1px solid #eee;
  background: transparent;
  color: #0f6cbf;
  text-align: left;
  cursor: pointer;
  font-size: 15px;
}

.profile-course:hover {
  color: #084d89;
  background: #f7f9fb;
}

.empty-message {
  color: #777;
}

@media (max-width: 600px) {
  .profile-field {
    grid-template-columns: 1fr;
    gap: 5px;
  }

  .profile-header {
    padding: 16px;
  }

  .profile-avatar {
    width: 60px;
    height: 60px;
  }

  .profile-section {
    padding: 16px;
  }
}
</style>
