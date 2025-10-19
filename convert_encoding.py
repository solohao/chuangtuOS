#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
将 GBK 编码的 CSV 文件转换为 UTF-8 编码
"""

def convert_gbk_to_utf8(input_file, output_file):
    """转换文件编码从 GBK 到 UTF-8"""
    try:
        # 用 GBK 编码读取
        with open(input_file, 'r', encoding='gbk') as f:
            content = f.read()
        
        # 用 UTF-8 编码写入
        with open(output_file, 'w', encoding='utf-8', newline='') as f:
            f.write(content)
        
        print(f"✅ 转换成功！")
        print(f"   原文件: {input_file} (GBK 编码)")
        print(f"   新文件: {output_file} (UTF-8 编码)")
        
        # 显示前几行预览
        lines = content.split('\n')[:5]
        print(f"\n📄 预览前 5 行:")
        for i, line in enumerate(lines, 1):
            if line.strip():
                print(f"   {i}. {line[:80]}{'...' if len(line) > 80 else ''}")
        
    except Exception as e:
        print(f"❌ 转换失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    input_file = "analysis_results.csv"
    output_file = "analysis_results_utf8.csv"
    convert_gbk_to_utf8(input_file, output_file)

