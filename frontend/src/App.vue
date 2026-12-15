<template>
  <div style="padding: 20px; width: 100%; margin: 0 auto;">
    <EventConstructor @publish="(data) => console.log('Собранный JSON:', data)" />
  </div>
</template>

<script setup>
import EventConstructor from '@/templates/EventConstructor.vue'
</script>
