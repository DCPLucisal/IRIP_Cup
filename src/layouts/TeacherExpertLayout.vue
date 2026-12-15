
<script setup>
import MoodleTemplatePage from '@/components/MoodleTemplatePage.vue'

const props = defineProps({
  page: {
    type: String,
    default: 'home'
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
    role="teacher"
    :user="props.user"
    :courses="props.courses"
  />
</template>
