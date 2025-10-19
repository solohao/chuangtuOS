/**
 * 文件上传服务
 * 处理文档上传和文本提取功能
 */

export interface UploadedFile {
  id: string;
  name: string;
  size: number;
  type: string;
  content: string;
  uploadTime: Date;
}

export interface FileUploadResult {
  success: boolean;
  file?: UploadedFile;
  error?: string;
}

export class FileUploadService {
  private static instance: FileUploadService;
  private baseUrl: string;

  constructor() {
    this.baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080';
  }

  static getInstance(): FileUploadService {
    if (!FileUploadService.instance) {
      FileUploadService.instance = new FileUploadService();
    }
    return FileUploadService.instance;
  }

  /**
   * 上传文件并提取文本内容
   */
  async uploadFile(file: File): Promise<FileUploadResult> {
    try {
      // 验证文件类型
      if (!this.isValidFileType(file)) {
        return {
          success: false,
          error: '不支持的文件类型。支持的格式：PDF、Word、PowerPoint、Excel、TXT、Markdown、JSON'
        };
      }

      // 验证文件大小 (10MB限制)
      if (file.size > 10 * 1024 * 1024) {
        return {
          success: false,
          error: '文件大小不能超过10MB'
        };
      }

      // 优先尝试使用后端API进行文档处理
      let content: string;
      try {
        content = await this.uploadToBackend(file);
      } catch (backendError) {
        console.warn('后端文档处理失败，使用前端处理:', backendError);
        // 后端失败时，使用前端本地处理
        content = await this.extractTextContent(file);
      }
      
      const uploadedFile: UploadedFile = {
        id: `file_${Date.now()}_${Math.random().toString(36).substring(2, 11)}`,
        name: file.name,
        size: file.size,
        type: file.type,
        content: content,
        uploadTime: new Date()
      };

      return {
        success: true,
        file: uploadedFile
      };

    } catch (error) {
      console.error('文件上传失败:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : '文件上传失败'
      };
    }
  }

  /**
   * 使用后端API上传和处理文档
   */
  private async uploadToBackend(file: File): Promise<string> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${this.baseUrl}/api/upload-document`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      const errorResult = await response.json().catch(() => ({}));
      throw new Error(errorResult.error || `HTTP ${response.status}: 文档上传失败`);
    }

    const result = await response.json();
    if (result.success && result.text !== undefined) {
      return result.text;
    } else {
      throw new Error(result.error || '文档处理失败');
    }
  }

  /**
   * 验证文件类型
   */
  private isValidFileType(file: File): boolean {
    const validTypes = [
      'text/plain',
      'text/markdown',
      'application/pdf',
      'application/msword',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
      'application/vnd.openxmlformats-officedocument.presentationml.presentation',
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      'application/vnd.ms-excel',
      'application/json'
    ];

    const validExtensions = ['.txt', '.md', '.pdf', '.doc', '.docx', '.pptx', '.xlsx', '.xls', '.json'];
    
    return validTypes.includes(file.type) || 
           validExtensions.some(ext => file.name.toLowerCase().endsWith(ext));
  }

  /**
   * 提取文本内容
   */
  private async extractTextContent(file: File): Promise<string> {
    const fileType = file.type;
    const fileName = file.name.toLowerCase();

    try {
      // 处理纯文本文件
      if (fileType === 'text/plain' || fileName.endsWith('.txt') || fileName.endsWith('.md')) {
        return await this.readTextFile(file);
      }

      // 处理JSON文件
      if (fileType === 'application/json' || fileName.endsWith('.json')) {
        const text = await this.readTextFile(file);
        try {
          const json = JSON.parse(text);
          return JSON.stringify(json, null, 2);
        } catch {
          return text;
        }
      }

      // 处理PDF文件
      if (fileType === 'application/pdf' || fileName.endsWith('.pdf')) {
        return await this.extractPDFText(file);
      }

      // 处理Word文档
      if (fileType === 'application/msword' || 
          fileType === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' ||
          fileName.endsWith('.doc') || fileName.endsWith('.docx')) {
        return await this.extractWordText(file);
      }

      // 默认尝试作为文本读取
      return await this.readTextFile(file);

    } catch (error) {
      console.error('文本提取失败:', error);
      throw new Error(`无法提取文件内容: ${error instanceof Error ? error.message : '未知错误'}`);
    }
  }

  /**
   * 读取纯文本文件
   */
  private async readTextFile(file: File): Promise<string> {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        const content = e.target?.result as string;
        resolve(content || '');
      };
      reader.onerror = () => reject(new Error('文件读取失败'));
      reader.readAsText(file, 'UTF-8');
    });
  }

  /**
   * 提取PDF文本
   */
  private async extractPDFText(file: File): Promise<string> {
    try {
      // 使用后端API提取PDF文本
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(`${this.baseUrl}/api/extract-pdf-text`, {
        method: 'POST',
        body: formData
      });

      if (response.ok) {
        const result = await response.json();
        if (result.success && result.text) {
          return result.text;
        } else {
          throw new Error(result.error || 'PDF文本提取失败');
        }
      } else {
        const errorResult = await response.json().catch(() => ({}));
        throw new Error(errorResult.error || `HTTP ${response.status}: PDF文本提取失败`);
      }
    } catch (error) {
      console.warn('PDF文本提取失败，使用备用方案:', error);
      // 如果后端API不可用，返回文件信息
      return `[PDF文档: ${file.name}]\n文件大小: ${(file.size / 1024).toFixed(2)} KB\n\n注意: 无法提取PDF文本内容，请手动输入文档要点。\n错误信息: ${error instanceof Error ? error.message : '未知错误'}`;
    }
  }

  /**
   * 提取Word文档文本
   */
  private async extractWordText(file: File): Promise<string> {
    try {
      // 使用后端API提取Word文本
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(`${this.baseUrl}/api/extract-word-text`, {
        method: 'POST',
        body: formData
      });

      if (response.ok) {
        const result = await response.json();
        if (result.success && result.text) {
          return result.text;
        } else {
          throw new Error(result.error || 'Word文档文本提取失败');
        }
      } else {
        const errorResult = await response.json().catch(() => ({}));
        throw new Error(errorResult.error || `HTTP ${response.status}: Word文档文本提取失败`);
      }
    } catch (error) {
      console.warn('Word文档文本提取失败，使用备用方案:', error);
      // 如果后端API不可用，返回文件信息
      return `[Word文档: ${file.name}]\n文件大小: ${(file.size / 1024).toFixed(2)} KB\n\n注意: 无法提取Word文档文本内容，请手动输入文档要点。\n错误信息: ${error instanceof Error ? error.message : '未知错误'}`;
    }
  }

  /**
   * 格式化文件内容用于AI分析
   */
  formatFileContentForAI(file: UploadedFile): string {
    const header = `📄 **上传文档分析**\n\n`;
    const fileInfo = `**文件信息：**\n- 文件名：${file.name}\n- 文件大小：${(file.size / 1024).toFixed(2)} KB\n- 上传时间：${file.uploadTime.toLocaleString()}\n\n`;
    const contentHeader = `**文档内容：**\n`;
    
    // 限制内容长度，避免过长
    const maxLength = 8000;
    let content = file.content;
    
    if (content.length > maxLength) {
      content = content.substring(0, maxLength) + '\n\n[文档内容过长，已截取前8000字符]';
    }

    return header + fileInfo + contentHeader + content;
  }
}

export const fileUploadService = FileUploadService.getInstance();