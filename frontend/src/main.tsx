import React from 'react'
import ReactDOM from 'react-dom/client'
import { HashRouter } from 'react-router-dom'
import App from './App.tsx'
import './index.css'
import { AuthProvider } from './contexts/AuthContext'

// 数据库测试工具可用（如需测试可手动导入）
// import './utils/database-test'

// RAG服务测试工具可用（如需测试可手动导入）
// import './utils/testRAGConnection'
// import './utils/quickRAGTest'
// import './utils/testPolicyConsultation'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <HashRouter>
      <AuthProvider>
        <App />
      </AuthProvider>
    </HashRouter>
  </React.StrictMode>,
) 