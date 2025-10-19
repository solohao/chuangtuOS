// 应用配置文件
interface Config {
  // 基础配置
  appEnv: string;
  baseUrl: string;
  apiBaseUrl: string;
  
  // 认证系统配置
  authCallbackUrl: string;
  emailVerifyUrl: string;
  passwordResetUrl: string;
  
  // 第三方服务配置
  oauthRedirectUri: string;
  wechatCallbackUrl: string;
  
  // 文件服务配置
  fileUploadUrl: string;
  fileDownloadUrl: string;
  
  // WebSocket 配置
  wsUrl: string;
  
  // Supabase 配置
  supabaseUrl: string;
  supabaseAnonKey: string;
  
  // 高德地图配置
  amapKey: string;
}

const config: Config = {
  // 基础配置
  appEnv: import.meta.env.VITE_APP_ENV || 'development',
  baseUrl: import.meta.env.VITE_BASE_URL || 'http://localhost:3000',
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080',
  
  // 认证系统配置
  authCallbackUrl: import.meta.env.VITE_AUTH_CALLBACK_URL || 'http://localhost:3000/auth/callback',
  emailVerifyUrl: import.meta.env.VITE_EMAIL_VERIFY_URL || 'http://localhost:3000/verify-email',
  passwordResetUrl: import.meta.env.VITE_PASSWORD_RESET_URL || 'http://localhost:3000/reset-password',
  
  // 第三方服务配置
  oauthRedirectUri: import.meta.env.VITE_OAUTH_REDIRECT_URI || 'http://localhost:3000/oauth/callback',
  wechatCallbackUrl: import.meta.env.VITE_WECHAT_CALLBACK_URL || 'http://localhost:3000/auth/wechat/callback',
  
  // 文件服务配置
  fileUploadUrl: import.meta.env.VITE_FILE_UPLOAD_URL || 'http://localhost:8080/api/upload',
  fileDownloadUrl: import.meta.env.VITE_FILE_DOWNLOAD_URL || 'http://localhost:8080/api/files',
  
  // WebSocket 配置
  wsUrl: import.meta.env.VITE_WS_URL || 'ws://localhost:8080/ws',
  
  // Supabase 配置
  supabaseUrl: import.meta.env.VITE_SUPABASE_URL || '',
  supabaseAnonKey: import.meta.env.VITE_SUPABASE_ANON_KEY || '',
  
  // 高德地图配置
  amapKey: import.meta.env.VITE_AMAP_KEY || '',
};

// 开发环境下打印配置信息
if (config.appEnv === 'development') {
  console.log('🔧 应用配置:', {
    appEnv: config.appEnv,
    baseUrl: config.baseUrl,
    apiBaseUrl: config.apiBaseUrl,
    wsUrl: config.wsUrl,
  });
}

export default config;