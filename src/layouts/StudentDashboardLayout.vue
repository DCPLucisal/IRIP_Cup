
<script setup>
import MoodleTemplatePage from '@/components/MoodleTemplatePage.vue'

const props = defineProps({
  page: {
    type: String,
    default: 'courses'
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
</script>

<template>
  <MoodleTemplatePage
    :page="props.page"
    :role="props.role"
    :user="props.user"
    :courses="props.courses"
  />
</template>
