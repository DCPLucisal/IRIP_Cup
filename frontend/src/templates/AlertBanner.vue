<!-- Шаблон баннера с оповещениями на основной странице -->
<template>
  <aside class="announcments_container" v-if="filter_events && filter_events.length">
    <div 
      class="announcment" 
      v-for="event in filter_events.slice(0, 3)" 
      :key="event.id"
    >
      <div class="img_wrapper">
        <div class="icon_circle">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
            <line x1="16" y1="2" x2="16" y2="6"></line>
            <line x1="8" y1="2" x2="8" y2="6"></line>
            <line x1="3" y1="10" x2="21" y2="10"></line>
          </svg>
        </div>
      </div>

      <div class="text_content" style="cursor: pointer;" @click="$emit('open-event', event.id)">
        <div class="title_row">
          <h3 class="announce_title">{{ event.title }}</h3>
          <span class="deadline_badge" v-if="event.deadline">до {{ event.deadline }}</span>
        </div>
        <p class="announce_desc">{{ event.description }}</p>
      </div>

      <div class="banner_actions">
        <button
          type="button"
          class="open_btn"
          @click="$emit('open-event', event.id)"
        >
          Открыть 
        </button>
        <button 
          type="button"
          class="dismiss_btn" 
          @click="$emit('dismiss', event.id)"
          title="Скрыть объявление"
        >
          Понятно 
        </button>
      </div>
    </div>
  </aside>
</template>

<script setup>
defineProps({
  filter_events: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['dismiss', 'open-event'])
</script>

<style lang="css" scoped>
.announcments_container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
  gap: 14px;
  margin-bottom: 20px;
}

.announcment {
  position: relative;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 18px;
  border-radius: 10px;
  background: linear-gradient(90deg, #f8faff 0%, #eef2ff 60%, #e0e7ff 100%);
  border: 1px solid #a5b4fc;
  border-left: 5px solid #2b4acb;
  box-shadow: 0 3px 12px rgba(37, 65, 178, 0.08);
  overflow: hidden;
  min-width: 0;
}

.announcment::after {
  content: "";
  position: absolute;
  right: 25px;
  top: -35px;
  width: 130px;
  height: 130px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.55);
  pointer-events: none;
}

.img_wrapper {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.icon_circle {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: linear-gradient(135deg, #19468D 0%, #4f46e5 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 0 0 5px rgba(79, 70, 229, 0.16);
}

.text_content {
  flex: 1;
  z-index: 1;
}

.title_row {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 4px;
}

.announce_title {
  margin: 0;
  font-size: 15px;
  font-weight: 700;
  color: #1e2952;
  line-height: 1.3;
}

.banner_actions {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.open_btn {
  background: #19468D;
  border: 1px solid #19468D;
  color: #ffffff;
  font-size: 12px;
  font-weight: 600;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.open_btn:hover {
  background: #12356E;
}


.deadline_badge {
  font-size: 11.5px;
  font-weight: 600;
  color: #3730a3;
  background: rgba(99, 102, 241, 0.14);
  padding: 2px 8px;
  border-radius: 12px;
}

.announce_desc {
  margin: 0;
  font-size: 13.5px;
  color: #3b4875;
  line-height: 1.45;
}

.dismiss_btn {
  position: relative;
  z-index: 2;
  flex-shrink: 0;
  background: rgba(255, 255, 255, 0.8);
  border: 1px solid #a5b4fc;
  color: #2b4acb;
  font-size: 12px;
  font-weight: 600;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.dismiss_btn:hover {
  background: #2b4acb;
  color: #ffffff;
  border-color: #2b4acb;
}

@media (max-width: 600px) {
  .announcment {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
    padding: 14px 16px;
  }
  .dismiss_btn {
    align-self: flex-end;
  }
}
</style>
