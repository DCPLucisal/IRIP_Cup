// Настройки, которые страница плагина кладёт в data-config контейнера приложения
export const root = document.getElementById('iripcup-app')

export default JSON.parse(root.dataset.config)
