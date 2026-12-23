import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import './assets/main.css'
import '@fortawesome/fontawesome-free/css/all.min.css'
import { initializeStores } from './store'

const pinia = createPinia()

const app = createApp(App)
app.use(pinia)
initializeStores()
app.mount('#app')
