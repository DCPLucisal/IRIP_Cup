
import { createRouter, createWebHistory } from 'vue-router'

import StudentDashboardLayout from '../layouts/StudentDashboardLayout.vue'
import TeacherExpertLayout from '../layouts/TeacherExpertLayout.vue'
import OrganizerWorkspaceLayout from '../layouts/OrganizerWorkspaceLayout.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),

  routes: [
    {
      path: '/',
      redirect: '/student/home'
    },

    {
      path: '/student',
      redirect: '/student/home'
    },
    {
      path: '/student/:page(home|courses|profile)',
      component: StudentDashboardLayout,
      props: route => ({
        page: route.params.page,
        role: 'student'
      })
    },

    {
      path: '/teacher',
      redirect: '/teacher/home'
    },
    {
      path: '/teacher/:page(home|courses|profile)',
      component: TeacherExpertLayout,
      props: route => ({
        page: route.params.page
      })
    },

    {
      path: '/organizer',
      redirect: '/organizer/home'
    },
    {
      path: '/organizer/:page(home|courses|profile)',
      component: OrganizerWorkspaceLayout,
      props: route => ({
        page: route.params.page
      })
    },

    {
      path: '/:pathMatch(.*)*',
      redirect: '/student/home'
    }
  ]
})

export default router
