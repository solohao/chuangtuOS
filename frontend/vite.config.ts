import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

// https://vitejs.dev/config/
export default defineConfig(({ mode }) => {
  // 从config目录加载环境变量
  const configDir = path.resolve(__dirname, '..', 'config')
  const env = loadEnv(mode, configDir, '')

  // 根据环境变量决定 base 路径
  const isProduction = mode === 'production' || process.env.NODE_ENV === 'production'
  const baseUrl = isProduction ? '/' : '/'

  return {
    plugins: [react()],
    base: baseUrl,

    // 指定环境变量文件的目录为config目录
    envDir: configDir,
    
    // 指定要暴露给客户端的环境变量（包括非VITE_前缀的）
    define: {
      'import.meta.env.MODELSCOPE_ACCESS_TOKEN': JSON.stringify(env.MODELSCOPE_ACCESS_TOKEN),
    },

    resolve: {
      alias: {
        '@': path.resolve(__dirname, './src'),
      },
    },
    server: {
      port: parseInt(env.FRONTEND_PORT) || 3000,
      host: '0.0.0.0', // 允许外部访问
      open: false, // Docker 环境中不自动打开浏览器
      watch: {
        // 配置文件监听选项
        ignored: ['**/node_modules/**', '**/dist/**'],
        usePolling: false,
      },
      proxy: {
        '/api': {
          target: env.VITE_API_BASE_URL || process.env.API_BASE_URL || 'http://localhost:8080',
          changeOrigin: true,
          secure: false,
          // 不要重写路径，保留/api前缀
          // rewrite: (path) => path.replace(/^\/api/, '')
        },
        '/ws': {
          target: env.VITE_WS_URL || process.env.WS_URL || 'ws://localhost:8080',
          ws: true,
          changeOrigin: true,
        }
      }
    },
    build: {
      outDir: 'dist',
      assetsDir: 'assets',
      sourcemap: false,
      rollupOptions: {
        output: {
          manualChunks: {
            vendor: ['react', 'react-dom'],
            router: ['react-router-dom'],
            ui: ['lucide-react', 'framer-motion'],
          },
        },
      },
    },
    // 确保public目录下的文件能被正确访问
    publicDir: path.resolve(__dirname, 'public'),
  }
}) 