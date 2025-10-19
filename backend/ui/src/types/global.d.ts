// 全局类型声明文件

declare global {
  interface Window {
    SERVICE_BASE_URL?: string;
  }
}

// Vite环境变量类型声明
interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string;
  readonly VITE_RAG_SERVICE_URL?: string;
  readonly VITE_GENIE_TOOL_URL?: string;
  readonly VITE_BASE_URL?: string;
  readonly VITE_WS_URL?: string;
  readonly VITE_APP_ENV?: string;
  readonly VITE_SUPABASE_URL?: string;
  readonly VITE_SUPABASE_ANON_KEY?: string;
  readonly VITE_AMAP_KEY?: string;
  readonly VITE_AUTH_CALLBACK_URL?: string;
  readonly VITE_EMAIL_VERIFY_URL?: string;
  readonly VITE_PASSWORD_RESET_URL?: string;
  readonly VITE_OAUTH_REDIRECT_URI?: string;
  readonly VITE_WECHAT_CALLBACK_URL?: string;
  readonly VITE_FILE_UPLOAD_URL?: string;
  readonly VITE_FILE_DOWNLOAD_URL?: string;
  readonly VITE_JOYAGENT_API_URL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}

export {};