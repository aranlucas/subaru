import { createRoot } from 'react-dom/client'
import '@fontsource-variable/inter/wght.css'
import '@fontsource-variable/inter/wght-italic.css'
import App from './App'
import './app.css'
import './screens.css'
import './components/plan.css'

createRoot(document.getElementById('root')!).render(<App/>)

