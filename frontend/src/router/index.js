import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user.js'

const routes = [
  { path: '/login', component: () => import('../views/Login.vue'), meta: { public: true } },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', component: () => import('../views/Dashboard.vue') },
      { path: 'customers', component: () => import('../views/Customers.vue') },
      { path: 'pets', component: () => import('../views/Pets.vue') },
      { path: 'health-records', component: () => import('../views/HealthRecords.vue') },
      { path: 'kennels', component: () => import('../views/Kennels.vue') },
      { path: 'boardings', component: () => import('../views/Boardings.vue') },
      { path: 'daily-cares', component: () => import('../views/DailyCares.vue') },
      { path: 'staff', component: () => import('../views/Staff.vue') },
      { path: 'training-courses', component: () => import('../views/TrainingCourses.vue') },
      { path: 'training-orders', component: () => import('../views/TrainingOrders.vue') },
      { path: 'training-sessions', component: () => import('../views/TrainingSessions.vue') },
      { path: 'products', component: () => import('../views/Products.vue') },
      { path: 'sale-orders', component: () => import('../views/SaleOrders.vue') },
      { path: 'wallets', component: () => import('../views/Wallets.vue') },
      { path: 'users', component: () => import('../views/Users.vue') },
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const store = useUserStore()
  if (!to.meta.public && !store.isLoggedIn) {
    return '/login'
  }
})

export default router
