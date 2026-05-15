import { createApp } from 'vue'
import { useAppState } from './composables/useAppState.js'
import { useTheme } from './composables/useTheme.js'
import { useCharts } from './composables/useCharts.js'
import { useEvaluationTask } from './composables/useEvaluationTask.js'
import App from './App.vue'
import './style.css'

const app = createApp(App)

const appState = useAppState()
app.provide('appState', appState)
app.provide('theme', useTheme())
app.provide('charts', useCharts())
app.provide('evalTask', useEvaluationTask())

app.mount('#app')
