#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件上传控制器
提供文档上传和文本提取功能
"""

import os
import tempfile
from typing import Dict, Any
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import PyPDF2
import pdfplumber
import docx
from docx import Document
import docx2txt
from pptx import Presentation
import openpyxl
import json
from loguru import logger

router = APIRouter()


class FileUploadResponse(BaseModel):
    """文件上传响应模型"""
    success: bool
    text: str = ""
    filename: str = ""
    size: int = 0
    type: str = ""
    error: str = ""


class FileUploadController:
    """文件上传控制器类"""
    
    def __init__(self):
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        self.supported_types = {
            'application/pdf': 'pdf',
            'application/msword': 'doc',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'docx',
            'application/vnd.openxmlformats-officedocument.presentationml.presentation': 'pptx',
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': 'xlsx',
            'application/vnd.ms-excel': 'xls',
            'text/plain': 'txt',
            'text/markdown': 'md',
            'application/json': 'json'
        }
    
    def is_valid_file_type(self, content_type: str, filename: str) -> bool:
        """验证文件类型"""
        if content_type in self.supported_types:
            return True
        
        # 检查文件扩展名
        if filename:
            ext = filename.lower().split('.')[-1]
            return ext in ['pdf', 'doc', 'docx', 'pptx', 'xlsx', 'xls', 'txt', 'md', 'json']
        
        return False
    
    def extract_pdf_text(self, file_content: bytes) -> str:
        """提取PDF文本"""
        try:
            # 创建临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
                temp_file.write(file_content)
                temp_file_path = temp_file.name
            
            try:
                # 使用PyPDF2提取文本
                with open(temp_file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    text = ""
                    
                    for page_num in range(len(pdf_reader.pages)):
                        page = pdf_reader.pages[page_num]
                        text += page.extract_text() + "\n"
                    
                    return text.strip()
            finally:
                # 清理临时文件
                os.unlink(temp_file_path)
                
        except Exception as e:
            logger.error(f"PDF文本提取失败: {e}")
            raise Exception(f"PDF文本提取失败: {str(e)}")
    
    def extract_docx_text(self, file_content: bytes) -> str:
        """提取DOCX文本"""
        try:
            # 创建临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as temp_file:
                temp_file.write(file_content)
                temp_file_path = temp_file.name
            
            try:
                # 使用python-docx提取文本
                doc = Document(temp_file_path)
                text = ""
                
                for paragraph in doc.paragraphs:
                    text += paragraph.text + "\n"
                
                # 提取表格内容
                for table in doc.tables:
                    text += "\n[表格内容]\n"
                    for row in table.rows:
                        row_text = []
                        for cell in row.cells:
                            row_text.append(cell.text.strip())
                        text += " | ".join(row_text) + "\n"
                    text += "\n"
                
                return text.strip()
            finally:
                # 清理临时文件
                os.unlink(temp_file_path)
                
        except Exception as e:
            logger.error(f"DOCX文本提取失败: {e}")
            raise Exception(f"DOCX文本提取失败: {str(e)}")
    
    def extract_pptx_text(self, file_content: bytes) -> str:
        """提取PPTX文本"""
        try:
            # 创建临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pptx') as temp_file:
                temp_file.write(file_content)
                temp_file_path = temp_file.name
            
            try:
                # 使用python-pptx提取文本
                prs = Presentation(temp_file_path)
                text = ""
                
                for slide_num, slide in enumerate(prs.slides, 1):
                    text += f"\n=== 幻灯片 {slide_num} ===\n"
                    
                    for shape in slide.shapes:
                        if hasattr(shape, "text") and shape.text:
                            text += shape.text + "\n"
                        
                        # 处理表格
                        if shape.has_table:
                            text += "\n[表格内容]\n"
                            table = shape.table
                            for row in table.rows:
                                row_text = []
                                for cell in row.cells:
                                    row_text.append(cell.text.strip())
                                text += " | ".join(row_text) + "\n"
                            text += "\n"
                    
                    text += "\n"
                
                return text.strip()
            finally:
                # 清理临时文件
                os.unlink(temp_file_path)
                
        except Exception as e:
            logger.error(f"PPTX文本提取失败: {e}")
            raise Exception(f"PPTX文本提取失败: {str(e)}")
    
    def extract_xlsx_text(self, file_content: bytes) -> str:
        """提取XLSX文本"""
        try:
            # 创建临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as temp_file:
                temp_file.write(file_content)
                temp_file_path = temp_file.name
            
            try:
                # 使用openpyxl提取文本
                workbook = openpyxl.load_workbook(temp_file_path, data_only=True)
                text = ""
                
                for sheet_name in workbook.sheetnames:
                    sheet = workbook[sheet_name]
                    text += f"\n=== 工作表: {sheet_name} ===\n"
                    
                    # 获取有数据的区域
                    max_row = sheet.max_row
                    max_col = sheet.max_column
                    
                    if max_row > 0 and max_col > 0:
                        for row in range(1, min(max_row + 1, 101)):  # 限制最多100行
                            row_data = []
                            has_data = False
                            
                            for col in range(1, min(max_col + 1, 21)):  # 限制最多20列
                                cell_value = sheet.cell(row=row, column=col).value
                                if cell_value is not None:
                                    row_data.append(str(cell_value))
                                    has_data = True
                                else:
                                    row_data.append("")
                            
                            if has_data:
                                text += " | ".join(row_data) + "\n"
                    
                    text += "\n"
                
                return text.strip()
            finally:
                # 清理临时文件
                os.unlink(temp_file_path)
                
        except Exception as e:
            logger.error(f"XLSX文本提取失败: {e}")
            raise Exception(f"XLSX文本提取失败: {str(e)}")
    
    def extract_text_content(self, file_content: bytes, content_type: str, filename: str) -> str:
        """根据文件类型提取文本内容"""
        try:
            # PDF文件
            if content_type == 'application/pdf' or filename.lower().endswith('.pdf'):
                return self.extract_pdf_text(file_content)
            
            # DOCX文件
            elif (content_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' or 
                  filename.lower().endswith('.docx')):
                return self.extract_docx_text(file_content)
            
            # DOC文件 (简化处理，转换为文本)
            elif content_type == 'application/msword' or filename.lower().endswith('.doc'):
                # 对于老版本的DOC文件，返回提示信息
                return f"[Word文档: {filename}]\n注意: 暂不支持.doc格式的文本提取，请转换为.docx格式后重新上传。"
            
            # PPTX文件
            elif (content_type == 'application/vnd.openxmlformats-officedocument.presentationml.presentation' or 
                  filename.lower().endswith('.pptx')):
                return self.extract_pptx_text(file_content)
            
            # XLSX文件
            elif (content_type == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' or 
                  filename.lower().endswith('.xlsx')):
                return self.extract_xlsx_text(file_content)
            
            # XLS文件
            elif content_type == 'application/vnd.ms-excel' or filename.lower().endswith('.xls'):
                return f"[Excel文档: {filename}]\n注意: 暂不支持.xls格式的文本提取，请转换为.xlsx格式后重新上传。"
            
            # 纯文本文件
            elif (content_type == 'text/plain' or 
                  filename.lower().endswith('.txt') or 
                  filename.lower().endswith('.md')):
                return file_content.decode('utf-8', errors='ignore')
            
            # JSON文件
            elif content_type == 'application/json' or filename.lower().endswith('.json'):
                text = file_content.decode('utf-8', errors='ignore')
                try:
                    # 验证JSON格式并格式化
                    json_data = json.loads(text)
                    return json.dumps(json_data, indent=2, ensure_ascii=False)
                except json.JSONDecodeError:
                    return text
            
            else:
                raise Exception(f"不支持的文件类型: {content_type}")
                
        except Exception as e:
            logger.error(f"文本提取失败: {e}")
            raise


# 创建控制器实例
file_controller = FileUploadController()


@router.post("/extract-pdf-text")
async def extract_pdf_text(file: UploadFile = File(...)):
    """提取PDF文本内容"""
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="文件名无效")
        
        # 验证文件类型
        if not (file.content_type == 'application/pdf' or file.filename.lower().endswith('.pdf')):
            raise HTTPException(status_code=400, detail="文件类型不正确，请上传PDF文件")
        
        # 验证文件大小
        file_content = await file.read()
        if len(file_content) > file_controller.max_file_size:
            raise HTTPException(status_code=400, detail="文件大小不能超过10MB")
        
        # 提取文本
        text = file_controller.extract_pdf_text(file_content)
        
        return JSONResponse(content={
            "success": True,
            "text": text,
            "filename": file.filename,
            "size": len(file_content)
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PDF文本提取失败: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": f"PDF文本提取失败: {str(e)}"
            }
        )


@router.post("/extract-word-text")
async def extract_word_text(file: UploadFile = File(...)):
    """提取Word文档文本内容"""
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="文件名无效")
        
        # 验证文件类型
        filename_lower = file.filename.lower()
        if not (filename_lower.endswith('.doc') or filename_lower.endswith('.docx') or
                file.content_type in ['application/msword', 
                                    'application/vnd.openxmlformats-officedocument.wordprocessingml.document']):
            raise HTTPException(status_code=400, detail="文件类型不正确，请上传Word文档")
        
        # 验证文件大小
        file_content = await file.read()
        if len(file_content) > file_controller.max_file_size:
            raise HTTPException(status_code=400, detail="文件大小不能超过10MB")
        
        # 提取文本
        text = file_controller.extract_text_content(file_content, file.content_type or "", file.filename)
        
        return JSONResponse(content={
            "success": True,
            "text": text,
            "filename": file.filename,
            "size": len(file_content)
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Word文档文本提取失败: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": f"Word文档文本提取失败: {str(e)}"
            }
        )


@router.post("/extract-pptx-text")
async def extract_pptx_text(file: UploadFile = File(...)):
    """提取PowerPoint文档文本内容"""
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="文件名无效")
        
        # 验证文件类型
        if not (file.filename.lower().endswith('.pptx') or
                file.content_type == 'application/vnd.openxmlformats-officedocument.presentationml.presentation'):
            raise HTTPException(status_code=400, detail="文件类型不正确，请上传PowerPoint文档(.pptx)")
        
        # 验证文件大小
        file_content = await file.read()
        if len(file_content) > file_controller.max_file_size:
            raise HTTPException(status_code=400, detail="文件大小不能超过10MB")
        
        # 提取文本
        text = file_controller.extract_pptx_text(file_content)
        
        return JSONResponse(content={
            "success": True,
            "text": text,
            "filename": file.filename,
            "size": len(file_content)
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PowerPoint文档文本提取失败: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": f"PowerPoint文档文本提取失败: {str(e)}"
            }
        )


@router.post("/extract-xlsx-text")
async def extract_xlsx_text(file: UploadFile = File(...)):
    """提取Excel文档文本内容"""
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="文件名无效")
        
        # 验证文件类型
        filename_lower = file.filename.lower()
        if not (filename_lower.endswith('.xlsx') or filename_lower.endswith('.xls') or
                file.content_type in ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                                    'application/vnd.ms-excel']):
            raise HTTPException(status_code=400, detail="文件类型不正确，请上传Excel文档")
        
        # 验证文件大小
        file_content = await file.read()
        if len(file_content) > file_controller.max_file_size:
            raise HTTPException(status_code=400, detail="文件大小不能超过10MB")
        
        # 提取文本
        text = file_controller.extract_text_content(file_content, file.content_type or "", file.filename)
        
        return JSONResponse(content={
            "success": True,
            "text": text,
            "filename": file.filename,
            "size": len(file_content)
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Excel文档文本提取失败: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": f"Excel文档文本提取失败: {str(e)}"
            }
        )


@router.post("/upload-document")
async def upload_document(file: UploadFile = File(...)):
    """通用文档上传和文本提取"""
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="文件名无效")
        
        # 验证文件类型
        if not file_controller.is_valid_file_type(file.content_type or "", file.filename):
            raise HTTPException(
                status_code=400, 
                detail="不支持的文件类型。支持的格式：PDF、Word、PowerPoint、Excel、TXT、Markdown、JSON"
            )
        
        # 验证文件大小
        file_content = await file.read()
        if len(file_content) > file_controller.max_file_size:
            raise HTTPException(status_code=400, detail="文件大小不能超过10MB")
        
        # 提取文本
        text = file_controller.extract_text_content(file_content, file.content_type or "", file.filename)
        
        return JSONResponse(content={
            "success": True,
            "text": text,
            "filename": file.filename,
            "size": len(file_content),
            "type": file.content_type
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"文档处理失败: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": f"文档处理失败: {str(e)}"
            }
        )


# 健康检查端点
@router.get("/upload/health")
async def upload_health():
    """文件上传服务健康检查"""
    return JSONResponse(content={
        "status": "healthy",
        "service": "file-upload",
        "supported_formats": ["PDF", "DOCX", "DOC", "PPTX", "XLSX", "XLS", "TXT", "MD", "JSON"],
        "max_file_size": "10MB"
    })