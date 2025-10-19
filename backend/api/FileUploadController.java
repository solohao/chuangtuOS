package com.startup.api;

import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.http.ResponseEntity;
import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.text.PDFTextStripper;
import org.apache.poi.xwpf.usermodel.XWPFDocument;
import org.apache.poi.xwpf.extractor.XWPFWordExtractor;
import org.apache.poi.hwpf.HWPFDocument;
import org.apache.poi.hwpf.extractor.WordExtractor;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.HashMap;

/**
 * 文件上传和文本提取控制器
 */
@RestController
@RequestMapping("/api")
@CrossOrigin(origins = "*")
public class FileUploadController {

    /**
     * 提取PDF文本内容
     */
    @PostMapping("/extract-pdf-text")
    public ResponseEntity<?> extractPdfText(@RequestParam("file") MultipartFile file) {
        try {
            if (file.isEmpty()) {
                return ResponseEntity.badRequest().body(Map.of(
                    "success", false,
                    "error", "文件为空"
                ));
            }

            // 验证文件类型
            String contentType = file.getContentType();
            if (contentType == null || !contentType.equals("application/pdf")) {
                return ResponseEntity.badRequest().body(Map.of(
                    "success", false,
                    "error", "文件类型不正确，请上传PDF文件"
                ));
            }

            // 提取PDF文本
            String text = extractTextFromPdf(file.getInputStream());
            
            return ResponseEntity.ok(Map.of(
                "success", true,
                "text", text,
                "filename", file.getOriginalFilename(),
                "size", file.getSize()
            ));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of(
                "success", false,
                "error", "PDF文本提取失败: " + e.getMessage()
            ));
        }
    }

    /**
     * 提取Word文档文本内容
     */
    @PostMapping("/extract-word-text")
    public ResponseEntity<?> extractWordText(@RequestParam("file") MultipartFile file) {
        try {
            if (file.isEmpty()) {
                return ResponseEntity.badRequest().body(Map.of(
                    "success", false,
                    "error", "文件为空"
                ));
            }

            // 验证文件类型
            String contentType = file.getContentType();
            String filename = file.getOriginalFilename();
            
            if (filename == null || (!filename.toLowerCase().endsWith(".doc") && 
                !filename.toLowerCase().endsWith(".docx") &&
                !contentType.contains("msword") &&
                !contentType.contains("wordprocessingml"))) {
                return ResponseEntity.badRequest().body(Map.of(
                    "success", false,
                    "error", "文件类型不正确，请上传Word文档"
                ));
            }

            // 提取Word文本
            String text = extractTextFromWord(file.getInputStream(), filename);
            
            return ResponseEntity.ok(Map.of(
                "success", true,
                "text", text,
                "filename", file.getOriginalFilename(),
                "size", file.getSize()
            ));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of(
                "success", false,
                "error", "Word文档文本提取失败: " + e.getMessage()
            ));
        }
    }

    /**
     * 通用文件上传和文本提取
     */
    @PostMapping("/upload-document")
    public ResponseEntity<?> uploadDocument(@RequestParam("file") MultipartFile file) {
        try {
            if (file.isEmpty()) {
                return ResponseEntity.badRequest().body(Map.of(
                    "success", false,
                    "error", "文件为空"
                ));
            }

            String filename = file.getOriginalFilename();
            if (filename == null) {
                return ResponseEntity.badRequest().body(Map.of(
                    "success", false,
                    "error", "文件名无效"
                ));
            }

            String text = "";
            String lowerFilename = filename.toLowerCase();

            // 根据文件类型提取文本
            if (lowerFilename.endsWith(".pdf")) {
                text = extractTextFromPdf(file.getInputStream());
            } else if (lowerFilename.endsWith(".docx") || lowerFilename.endsWith(".doc")) {
                text = extractTextFromWord(file.getInputStream(), filename);
            } else if (lowerFilename.endsWith(".txt") || lowerFilename.endsWith(".md")) {
                text = new String(file.getBytes(), StandardCharsets.UTF_8);
            } else if (lowerFilename.endsWith(".json")) {
                text = new String(file.getBytes(), StandardCharsets.UTF_8);
            } else {
                return ResponseEntity.badRequest().body(Map.of(
                    "success", false,
                    "error", "不支持的文件类型。支持的格式：PDF、Word、TXT、Markdown、JSON"
                ));
            }

            return ResponseEntity.ok(Map.of(
                "success", true,
                "text", text,
                "filename", filename,
                "size", file.getSize(),
                "type", file.getContentType()
            ));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of(
                "success", false,
                "error", "文档处理失败: " + e.getMessage()
            ));
        }
    }

    /**
     * 从PDF文件提取文本
     */
    private String extractTextFromPdf(InputStream inputStream) throws IOException {
        try (PDDocument document = PDDocument.load(inputStream)) {
            PDFTextStripper stripper = new PDFTextStripper();
            return stripper.getText(document);
        }
    }

    /**
     * 从Word文档提取文本
     */
    private String extractTextFromWord(InputStream inputStream, String filename) throws IOException {
        if (filename.toLowerCase().endsWith(".docx")) {
            // 处理.docx文件
            try (XWPFDocument document = new XWPFDocument(inputStream);
                 XWPFWordExtractor extractor = new XWPFWordExtractor(document)) {
                return extractor.getText();
            }
        } else {
            // 处理.doc文件
            try (HWPFDocument document = new HWPFDocument(inputStream);
                 WordExtractor extractor = new WordExtractor(document)) {
                return extractor.getText();
            }
        }
    }
}