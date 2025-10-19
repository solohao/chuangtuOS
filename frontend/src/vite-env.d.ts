/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_SUPABASE_URL: string
  readonly VITE_SUPABASE_ANON_KEY: string
  readonly VITE_AMAP_KEY: string
  readonly VITE_JOYAGENT_API_URL: string
  readonly VITE_API_BASE_URL: string
  readonly VITE_GENIE_TOOL_URL: string
  readonly VITE_RAG_SERVICE_URL: string
  readonly MODELSCOPE_ACCESS_TOKEN: string
  readonly VITE_APP_ENV: string
  readonly VITE_BASE_URL: string
  readonly VITE_WS_URL: string
  readonly DEV: boolean
  readonly FRONTEND_PORT: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}