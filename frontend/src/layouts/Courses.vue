<script setup>
import { ref, computed } from 'vue'
import coursesData from '../data/coursesData.json'

const props = defineProps({
  role: {
    type: String,
    default: 'student'
  }
})

const filterMode = ref('all')
const searchQuery = ref('')
const sortBy = ref('title')

const currentCourses = computed(() => {
  const key = props.role === 'teacher' ? 'teacher' : 'student'
  return coursesData[key] || []
})

const filteredCourses = computed(() => {
  let list = [...currentCourses.value]

  if (filterMode.value === 'visible') {
    list = list.filter(c => !c.hidden)
  }

  if (searchQuery.value.trim()) {
    const q = searchQuery.value.toLowerCase()
    list = list.filter(
      c =>
        c.title.toLowerCase().includes(q) ||
        c.department.toLowerCase().includes(q)
    )
  }

  if (sortBy.value === 'title') {
    list.sort((a, b) => a.title.localeCompare(b.title))
  } else if (sortBy.value === 'department') {
    list.sort((a, b) => a.department.localeCompare(b.department))
  }

  return list
})
</script>

<template>
  <div class="courses-page">
    <h1 class="page-heading">Мои курсы</h1>

    <div class="courses-card">
      <h2 class="section-title">Обзор курсов</h2>

      <!-- Панель фильтров -->
      <div class="toolbar">
        <select v-model="filterMode" class="sdo-control">
          <option value="visible">Все (кроме скрытых)</option>
          <option value="all">Все курсы</option>
        </select>

        <input
          v-model="searchQuery"
          type="text"
          class="sdo-control sdo-search"
          placeholder="Найти"
        />

        <select v-model="sortBy" class="sdo-control">
          <option value="title">Упорядочить по названию курса</option>
          <option value="department">Упорядочить по кафедре</option>
        </select>
      </div>

      <!-- Список курсов -->
      <div class="course-list">
        <div
          v-for="course in filteredCourses"
          :key="course.id"
          class="course-row"
        >
          <div class="course-thumb" :class="course.theme"></div>

          <div class="course-info">
            <a href="#" class="course-title" @click.prevent>
              {{ course.title }}
            </a>
            <div class="course-dept">{{ course.department }}</div>
          </div>

          <button type="button" class="course-more" title="Действия">
            ⋮
          </button>
        </div>

        <div v-if="!filteredCourses.length" class="empty-msg">
          Курсы по вашему запросу не найдены
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page-heading {
  font-size: 28px;
  font-weight: 700;
  color: #1d2125;
  margin: 0 0 20px 0;
}

.courses-card {
  background: #ffffff;
  border: 1px solid #dee2e6;
  border-radius: 6px;
  padding: 20px 24px;
}

.section-title {
  font-size: 18px;
  font-weight: 700;
  margin: 0 0 16px 0;
  padding-bottom: 14px;
  border-bottom: 1px solid #dee2e6;
}

.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 16px;
}

.sdo-control {
  height: 36px;
  padding: 0 12px;
  border: 1px solid #ced4da;
  border-radius: 6px;
  background-color: #ffffff;
  font-size: 14px;
  color: #495057;
  outline: none;
}

.sdo-control:focus {
  border-color: #1f559e;
}

.sdo-search {
  width: 220px;
}

.course-list {
  display: flex;
  flex-direction: column;
}

.course-row {
  display: flex;
  align-items: center;
  gap: 18px;
  padding: 14px 0;
  border-top: 1px solid #dee2e6;
}

/* Геометрические заглушки обложек как в Moodle */
.course-thumb {
  width: 168px;
  height: 78px;
  border-radius: 8px;
  flex-shrink: 0;
}

.pink-poly {
  background: linear-gradient(135deg, #f48fb1 0%, #f06292 50%, #ec407a 100%);
}

.pink-circles {
  background: radial-gradient(circle at 25% 30%, #f8bbd0 0%, #e57399 55%, #d81b60 100%);
}

.blue-grid {
  background:
    linear-gradient(90deg, rgba(255,255,255,0.2) 1px, transparent 1px),
    linear-gradient(rgba(255,255,255,0.2) 1px, transparent 1px),
    linear-gradient(135deg, #90caf9, #42a5f5);
  background-size: 18px 18px, 18px 18px, 100% 100%;
}

.blue-hex {
  background: radial-gradient(circle at 70% 40%, #bbdefb 0%, #64b5f6 60%, #1e88e5 100%);
}

.course-info {
  flex: 1;
  min-width: 0;
}

.course-title {
  display: inline-block;
  font-size: 15px;
  color: #1f559e;
  text-decoration: none;
  margin-bottom: 4px;
  line-height: 1.35;
}

.course-title:hover {
  text-decoration: underline;
}

.course-dept {
  font-size: 14px;
  color: #212529;
}

.course-more {
  background: transparent;
  border: none;
  font-size: 18px;
  color: #495057;
  cursor: pointer;
  padding: 6px 10px;
  border-radius: 4px;
}

.course-more:hover {
  background-color: #f1f3f5;
}

.empty-msg {
  padding: 24px 0;
  text-align: center;
  color: #6c757d;
  font-size: 14px;
}
</style>
