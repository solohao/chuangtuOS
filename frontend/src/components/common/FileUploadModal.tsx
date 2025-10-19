import React, { useState, useRef } from 'react';
import { X, Upload, FileText, AlertCircle, CheckCircle } from 'lucide-react';
import { fileUploadService, type UploadedFile } from '../../services/fileUpload.service';

interface FileUploadModalProps {
    isOpen: boolean;
    onClose: () => void;
    onFileUploaded: (file: UploadedFile) => void;
}

const FileUploadModal: React.FC<FileUploadModalProps> = ({
    isOpen,
    onClose,
    onFileUploaded
}) => {
    const [dragActive, setDragActive] = useState(false);
    const [isUploading, setIsUploading] = useState(false);
    const [uploadStatus, setUploadStatus] = useState<{
        type: 'success' | 'error' | null;
        message: string;
    }>({ type: null, message: '' });

    const fileInputRef = useRef<HTMLInputElement>(null);

    if (!isOpen) return null;

    const handleDrag = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === 'dragenter' || e.type === 'dragover') {
            setDragActive(true);
        } else if (e.type === 'dragleave') {
            setDragActive(false);
        }
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);

        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            handleFileUpload(e.dataTransfer.files[0]);
        }
    };

    const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            handleFileUpload(e.target.files[0]);
        }
    };

    const handleFileUpload = async (file: File) => {
        setIsUploading(true);
        setUploadStatus({ type: null, message: '' });

        try {
            const result = await fileUploadService.uploadFile(file);

            if (result.success && result.file) {
                setUploadStatus({
                    type: 'success',
                    message: `文档上传成功：${result.file.name}`
                });

                // 延迟一下让用户看到成功消息
                setTimeout(() => {
                    onFileUploaded(result.file!);
                    onClose();
                }, 1000);
            } else {
                setUploadStatus({
                    type: 'error',
                    message: result.error || '上传失败'
                });
            }
        } catch (error) {
            setUploadStatus({
                type: 'error',
                message: error instanceof Error ? error.message : '上传异常'
            });
        } finally {
            setIsUploading(false);
        }
    };

    const supportedFormats = [
        { ext: 'PDF', desc: 'PDF文档 (增强支持)' },
        { ext: 'DOCX', desc: 'Word文档 (双重处理)' },
        { ext: 'PPTX', desc: 'PowerPoint演示文稿' },
        { ext: 'XLSX', desc: 'Excel电子表格' },
        { ext: 'TXT', desc: '纯文本文件' },
        { ext: 'MD', desc: 'Markdown文件' },
        { ext: 'JSON', desc: 'JSON数据文件' }
    ];

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg shadow-xl max-w-md w-full mx-4">
                {/* 头部 */}
                <div className="flex items-center justify-between p-4 border-b border-gray-200">
                    <h3 className="text-lg font-semibold text-gray-900">上传文档</h3>
                    <button
                        onClick={onClose}
                        className="text-gray-400 hover:text-gray-600 transition-colors"
                    >
                        <X className="w-5 h-5" />
                    </button>
                </div>

                {/* 内容 */}
                <div className="p-4">
                    {/* 上传区域 */}
                    <div
                        className={`border-2 border-dashed rounded-lg p-6 text-center transition-colors ${dragActive
                            ? 'border-blue-500 bg-blue-50'
                            : 'border-gray-300 hover:border-gray-400'
                            }`}
                        onDragEnter={handleDrag}
                        onDragLeave={handleDrag}
                        onDragOver={handleDrag}
                        onDrop={handleDrop}
                    >
                        {isUploading ? (
                            <div className="flex flex-col items-center">
                                <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin mb-2"></div>
                                <p className="text-sm text-gray-600">正在上传...</p>
                            </div>
                        ) : (
                            <div className="flex flex-col items-center">
                                <Upload className="w-8 h-8 text-gray-400 mb-2" />
                                <p className="text-sm text-gray-600 mb-2">
                                    拖拽文件到此处，或
                                    <button
                                        onClick={() => fileInputRef.current?.click()}
                                        className="text-blue-600 hover:text-blue-700 underline ml-1"
                                    >
                                        点击选择文件
                                    </button>
                                </p>
                                <p className="text-xs text-gray-500">最大文件大小：10MB</p>
                            </div>
                        )}
                    </div>

                    {/* 状态消息 */}
                    {uploadStatus.type && (
                        <div className={`mt-3 p-3 rounded-lg flex items-center gap-2 ${uploadStatus.type === 'success'
                            ? 'bg-green-50 text-green-700'
                            : 'bg-red-50 text-red-700'
                            }`}>
                            {uploadStatus.type === 'success' ? (
                                <CheckCircle className="w-4 h-4" />
                            ) : (
                                <AlertCircle className="w-4 h-4" />
                            )}
                            <span className="text-sm">{uploadStatus.message}</span>
                        </div>
                    )}

                    {/* 支持的格式 */}
                    <div className="mt-4">
                        <p className="text-sm font-medium text-gray-700 mb-2">支持的文件格式：</p>
                        <div className="grid grid-cols-2 gap-2">
                            {supportedFormats.map((format, index) => (
                                <div key={index} className="flex items-center gap-2 text-xs text-gray-600">
                                    <FileText className="w-3 h-3 text-blue-500" />
                                    <span className="font-medium">{format.ext}</span>
                                    <span>- {format.desc}</span>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>

                {/* 隐藏的文件输入 */}
                <input
                    ref={fileInputRef}
                    type="file"
                    accept=".pdf,.doc,.docx,.pptx,.xlsx,.xls,.txt,.md,.json"
                    onChange={handleFileSelect}
                    className="hidden"
                />
            </div>
        </div>
    );
};

export default FileUploadModal;