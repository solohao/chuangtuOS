import React from 'react';
import { FileText, Upload, Zap, Shield } from 'lucide-react';

const DocumentUploadGuide: React.FC = () => {
  return (
    <div className="bg-gradient-to-br from-blue-50 to-indigo-100 rounded-lg p-4 border border-blue-200">
      <div className="flex items-center gap-2 mb-3">
        <Upload className="w-5 h-5 text-blue-600" />
        <h3 className="font-semibold text-gray-900">文档上传功能</h3>
      </div>
      
      <div className="space-y-3 text-sm">
        <div className="flex items-start gap-2">
          <FileText className="w-4 h-4 text-blue-500 mt-0.5 flex-shrink-0" />
          <div>
            <p className="font-medium text-gray-800">支持多种文档格式</p>
            <p className="text-gray-600">PDF、Word文档(.doc/.docx)、纯文本(.txt)、Markdown(.md)、JSON数据文件</p>
          </div>
        </div>
        
        <div className="flex items-start gap-2">
          <Zap className="w-4 h-4 text-green-500 mt-0.5 flex-shrink-0" />
          <div>
            <p className="font-medium text-gray-800">智能文本提取</p>
            <p className="text-gray-600">自动提取文档内容，AI将基于文档内容提供专业分析和建议</p>
          </div>
        </div>
        
        <div className="flex items-start gap-2">
          <Shield className="w-4 h-4 text-purple-500 mt-0.5 flex-shrink-0" />
          <div>
            <p className="font-medium text-gray-800">安全可靠</p>
            <p className="text-gray-600">文档仅用于当前会话分析，不会永久存储，最大支持10MB文件</p>
          </div>
        </div>
      </div>
      
      <div className="mt-3 p-2 bg-white rounded border border-blue-200">
        <p className="text-xs text-gray-600">
          💡 <strong>使用提示：</strong>点击输入框右侧的📎按钮上传文档，或直接将文档拖拽到上传区域
        </p>
      </div>
    </div>
  );
};

export default DocumentUploadGuide;