// Сборка интерфейса для плагина Moodle: npm run build:moodle
// Результат (dist-moodle) копируется в папку app плагина local_iripcup.
import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

const moodleClient = fileURLToPath(new URL('./src/moodle/client.js', import.meta.url))

// Компоненты импортируют '../api/client'. В Moodle запросы идут не на сервер проекта напрямую,
// а через плагин, поэтому на время этой сборки подменяем клиент.
const useMoodleClient = {
  name: 'use-moodle-client',
  enforce: 'pre',
  resolveId(source) {
    return /\/api\/client(\.js)?$/.test(source) ? moodleClient : null
  }
}

export default defineConfig({
  plugins: [useMoodleClient, vue()],
  base: './',
  publicDir: false,
  build: {
    outDir: 'dist-moodle',
    cssCodeSplit: false,
    rollupOptions: {
      input: fileURLToPath(new URL('./src/moodle/main.js', import.meta.url)),
      output: {
        format: 'iife',
        entryFileNames: 'iripcup.js',
        assetFileNames: (asset) =>
          asset.names?.[0]?.endsWith('.css') ? 'iripcup.css' : 'img/[name]-[hash][extname]'
      }
    }
  }
})
