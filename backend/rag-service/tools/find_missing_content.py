#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
查找缺失的内容分块
"""

import chromadb
from chromadb.config import Settings

def find_missing_content():
    """查找包含特定内容的分块"""
    
    # 连接到ChromaDB
    client = chromadb.PersistentClient(
        path="./storage/chroma",
        settings=Settings(
            anonymized_telemetry=False,
            allow_reset=True
        )
    )
    
    collection = client.get_collection("startup_knowledge")
    
    # 获取所有文档
    all_docs = collection.get(include=["documents", "metadatas"])
    
    print(f"📊 总分块数: {len(all_docs['documents'])}")
    
    # 查找包含特定关键词的分块
    target_keywords = [
        "申请条件：在法定劳动年龄段内",
        "无不良信用记录",
        "法定代表人",
        "最高50万元",
        "企业吸纳就业创业担保贷款",
        "小微企业提出申请之日前12个月内招用重点人群",
        "15%以上",
        "20万元",
        "300万元"
    ]
    
    for keyword in target_keywords:
        print(f"\n🔍 查找包含 '{keyword}' 的分块:")
        found = False
        
        for i, (doc, metadata) in enumerate(zip(all_docs['documents'], all_docs['metadatas'])):
            if keyword in doc:
                found = True
                print(f"  ✅ 找到在分块 {i}")
                print(f"     ID: {all_docs['ids'][i]}")
                print(f"     来源: {metadata.get('source', 'Unknown')}")
                print(f"     标题: {metadata.get('title', 'Unknown')}")
                print(f"     内容: {doc[:200]}...")
                
                # 找到关键词的上下文
                start = doc.find(keyword)
                if start >= 0:
                    context = doc[max(0, start-50):start+len(keyword)+100]
                    print(f"     🎯 上下文: ...{context}...")
                print()
        
        if not found:
            print(f"  ❌ 未找到包含 '{keyword}' 的分块")

if __name__ == "__main__":
    find_missing_content()