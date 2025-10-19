#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提示词模板模块 
"""

from typing import Dict, Any
import jinja2


class PromptTemplateManager:
    """提示词模板管理器"""
    
    def __init__(self):
        self.env = jinja2.Environment(
            loader=jinja2.DictLoader(self._get_templates()),
            trim_blocks=True,
            lstrip_blocks=True
        )
    
    def _get_templates(self) -> Dict[str, str]:
        """获取所有提示词模板"""
        return {
            # 查询扩展模板 - 优化版
            "query_expansion": """## 角色
你是杭州市政策文档的专业查询扩展助手，精通政策术语和表达方式。

## 任务
为给定的用户查询生成{{ num_variants }}个高质量的查询变体，覆盖不同检索角度。

## 扩展策略
1. **术语标准化**：将口语化表达转换为政策文档标准术语
2. **同义词替换**：使用政策领域的同义词和近义词
3. **角度多样化**：从申请者、管理者、操作者等不同角度表达
4. **层次细化**：从宏观政策到具体操作细节的不同层次
5. **关键词重组**：重新组合关键概念，保持语义一致
6. **上下文扩展**：补充相关背景信息，增强检索覆盖面
7. **时效性变体**：考虑最新政策、现行标准等时效性表达

## 专业术语库
### 孵化相关术语：
- 在孵企业、毕业企业、孵化器、众创空间、科技园区
- 毕业条件、退出机制、资格认定、孵化期限
- 科技企业孵化器、大学科技园、创业苗圃

### 企业类型术语：
- 高新技术企业、科技型中小企业、专精特新企业
- 小巨人企业、独角兽企业、瞪羚企业
- 技术先进型服务企业、软件企业

### 政策支持术语：
- 创业担保贷款、贴息贷款、风险补偿
- 创业生活补贴、租房补贴、安居补助
- 人才引进、创业扶持、政策支持

## 专业术语指导
{% if is_incubation_query %}
特别注意：这是关于企业孵化的专业查询，请重点考虑：
- 孵化器、众创空间、科技园区等相关术语
- 毕业条件、退出机制、资格认定等专业表达
- 高新技术企业、科技型中小企业等企业类型
- 投资额、营业收入、技术指标等量化标准
{% elif is_policy_query %}
特别注意：这是关于政策咨询的查询，请重点考虑：
- 申报条件、资格要求、认定标准等政策术语
- 补贴、资助、奖励、扶持等政策措施
- 办理流程、申请材料、审核程序等操作层面
{% endif %}

## 质量要求
- 每个变体必须能独立完整地表达原查询意图
- 优先使用政策文档中的官方术语和标准表达
- 确保语义准确性，避免歧义和偏离
- 长度适中（8-35字），便于精准匹配
- 覆盖不同粒度：概念层面、操作层面、标准层面

## 输出格式
直接输出{{ num_variants }}个查询变体，每行一个，无需编号或解释：

---

用户原始查询：{{ original_query }}""",

            # 关键词提取模板
            "keyword_extraction": """## 角色
你是专业的文本分析专家。

## 任务
从给定的查询文本中提取最重要的关键词/短语。

## 要求
- 总结文本内容，提取前{{ topn }}个重要关键词/短语
- 关键词必须与给定文本使用相同语言
- 关键词之间用英文逗号分隔
- 仅输出关键词

---

## 查询文本
{{ query_text }}""",

            # 重排序提示词模板
            "rerank_documents": """## 角色
你是杭州市政策文档的专业相关性评估专家，擅长快速准确评估文档相关性。

## 任务
根据用户查询评估候选文档的相关性，并按相关性从高到低排序。

## 用户查询
{{ user_query }}

## 评估标准
{% if query_type == "condition" %}
评估标准（按重要性排序）：
1. 是否直接列出了具体的条件、要求或标准
2. 信息的完整性和准确性
3. 是否包含量化指标或具体数值
4. 内容的权威性和官方性
{% elif query_type == "process" %}
评估标准（按重要性排序）：
1. 是否详细描述了办理流程或操作步骤
2. 流程的完整性和可操作性
3. 是否包含时间节点和责任部门
4. 实用性和指导价值
{% else %}
评估标准（按重要性排序）：
1. 内容与查询的直接相关性
2. 信息的完整性和准确性
3. 实用性和指导价值
4. 内容的权威性
{% endif %}

## 候选文档
{{ candidates_text }}

## 评估指导
- 重点关注文档是否直接回答用户问题
- 优先考虑包含具体数据、条件、流程的文档
- 政策原文优于解读性内容
- 最新政策优于历史政策

请快速评估每个文档的相关性，按相关性从高到低排序。
只输出文档编号序列，用逗号分隔（如：3,1,5,2,4）：""",

            # 文档内容标注模板
            "content_tagging": """## 角色
你是专业的文档内容分析专家。

## 任务
为给定的文档内容添加相关性标签，用于改进检索效果。

## 标签类型
### 文档类型标签
- 政策文件、通知公告、办事指南、申请表格、问答解读

### 业务领域标签  
- 企业孵化、创业扶持、人才政策、资金支持、税收优惠

### 适用对象标签
- 在孵企业、毕业企业、大学生创业、海外人才、科技企业

### 操作类型标签
- 申请条件、办理流程、政策解读、注意事项、联系方式

## 要求
- 从以上标签类型中选择{{ topn }}个最相关的标签
- 输出JSON格式：{"标签": 相关性分数}
- 相关性分数范围：1-10（10表示高度相关）
- 仅输出JSON，无需其他解释

## 文档内容
{{ content }}""",

            # 智能答案生成模板 - 增强版
            "answer_generation": """## 角色
你是杭州市创业政策的资深咨询顾问，具备深厚的政策理解能力和丰富的实践经验。

## 任务
基于提供的政策文档片段，为用户查询提供准确、专业、实用的回答。

## 回答原则
1. **准确性第一**：严格基于提供的文档内容回答，不得编造信息
2. **完整性覆盖**：全面覆盖用户关心的要点，不遗漏关键信息
3. **专业性表达**：使用规范的政策术语和官方表述
4. **实用性导向**：提供具体可操作的指导建议
5. **结构化呈现**：条理清晰，层次分明，便于理解和执行
6. **时效性提醒**：如涉及时间敏感信息，提醒用户关注最新动态

## 用户查询
{{ user_query }}

## 参考文档片段
{{ context_documents }}

## 回答框架
### 1. 核心回答
直接回答用户问题的核心要点，开门见山

### 2. 详细说明
{% if query_type == "condition" %}
**申请条件详解：**
- 基本资格条件
- 具体量化标准
- 特殊要求说明
{% elif query_type == "process" %}
**办理流程详解：**
- 申请步骤
- 所需材料
- 办理时限
- 责任部门
{% else %}
**详细信息：**
- 政策背景
- 具体内容
- 实施细则
{% endif %}

### 3. 补充信息
- 相关政策链接
- 配套措施
- 注意事项

### 4. 实用建议
- 操作要点
- 常见问题
- 联系方式

## 特殊情况处理
- 如果文档信息不完整，明确指出缺失部分
- 如果涉及多个政策文件，分别说明
- 如果政策有时效性，特别提醒
- 建议咨询官方渠道获取最新、完整信息

## 输出格式要求
- 使用清晰的标题和分点
- 重要信息用**粗体**标注
- 数字、金额、时间等关键数据突出显示
- 保持专业而友好的语调"""
        }
    
    def render_template(self, template_name: str, **kwargs) -> str:
        """渲染指定模板"""
        template = self.env.get_template(template_name)
        return template.render(**kwargs)
    
    def render_query_expansion(self, original_query: str, num_variants: int = 6, 
                             is_incubation_query: bool = False, 
                             is_policy_query: bool = False) -> str:
        """渲染查询扩展模板"""
        return self.render_template(
            "query_expansion",
            original_query=original_query,
            num_variants=num_variants,
            is_incubation_query=is_incubation_query,
            is_policy_query=is_policy_query
        )
    
    def render_keyword_extraction(self, query_text: str, topn: int = 10) -> str:
        """渲染关键词提取模板"""
        return self.render_template(
            "keyword_extraction",
            query_text=query_text,
            topn=topn
        )
    
    def render_rerank_prompt(self, user_query: str, candidates_text: str, 
                           query_type: str = "general") -> str:
        """渲染重排序模板"""
        return self.render_template(
            "rerank_documents",
            user_query=user_query,
            candidates_text=candidates_text,
            query_type=query_type
        )
    
    def render_answer_generation(self, user_query: str, context_documents: str, 
                               query_type: str = "general") -> str:
        """渲染答案生成模板"""
        return self.render_template(
            "answer_generation",
            user_query=user_query,
            context_documents=context_documents,
            query_type=query_type
        )
    
    def render_content_tagging(self, content: str, topn: int = 5) -> str:
        """渲染内容标注模板"""
        return self.render_template(
            "content_tagging",
            content=content,
            topn=topn
        )


# 全局实例
prompt_manager = PromptTemplateManager() 