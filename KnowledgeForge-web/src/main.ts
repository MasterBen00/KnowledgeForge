import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'
import { useAppStore } from './stores/app'

const app = createApp(App)

const pinia = createPinia()
app.use(pinia)
app.use(router)

useAppStore().bootstrap()

app.mount('#app')
