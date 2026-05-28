import { createRouter, createWebHistory } from 'vue-router'

import ChatPage from '@/pages/ChatPage.vue'
import RetrieveDebugPage from '@/pages/RetrieveDebugPage.vue'
import BatchPage from '@/pages/BatchPage.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'chat', component: ChatPage },
    { path: '/retrieve', name: 'retrieve', component: RetrieveDebugPage },
    { path: '/batch', name: 'batch', component: BatchPage },
  ],
})

export default router
