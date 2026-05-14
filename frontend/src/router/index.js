import { createRouter, createWebHashHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Login', component: () => import('../views/Login.vue') },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('../views/Dashboard.vue'),
    children: [
      { path: '', name: 'Home', component: () => import('../views/Home.vue') },
      { path: 'questions', name: 'Questions', component: () => import('../views/Questions.vue') },
      { path: 'papers', name: 'Papers', component: () => import('../views/Papers.vue') },
      { path: 'papers/create', name: 'CreatePaper', component: () => import('../views/CreatePaper.vue') },
      { path: 'exams', name: 'Exams', component: () => import('../views/Exams.vue') },
      { path: 'stats', name: 'Stats', component: () => import('../views/Stats.vue') }
    ]
  },
  { path: '/exam/:id', name: 'ExamPage', component: () => import('../views/ExamPage.vue') },
  { path: '/exam-result/:id', name: 'ExamResult', component: () => import('../views/ExamResult.vue') }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

export default router
