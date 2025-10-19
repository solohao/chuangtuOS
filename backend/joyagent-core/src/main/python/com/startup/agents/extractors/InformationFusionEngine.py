#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
信息融合引擎
智能融合新旧信息，解决冲突并补充缺失
"""

import json
from typing import Dict, Any, Optional, List
from datetime import datetime

# 尝试导入loguru，如果失败则使用标准logging
try:
    from loguru import logger
except ImportError:
    import logging
    logger = logging.getLogger(__name__)

from com.jd.genie.agent.llm.LLMService import llm_service


class InformationFusionEngine:
    """信息融合引擎"""
    
    def __init__(self):
        self.fusion_config = {
            "temperature": 0.2,
            "max_tokens": 1500,
            "strategy": "hypothesis_driven",  # 改为假设驱动
            "conflict_resolution_strategy": "simple_merge"  # 添加缺失的配置
        }
        
        # 四层假设结构
        self.hypothesis_layers = {
            "需求假设": {
                "痛点存在假设": {"score": 0, "evidence": [], "keywords": []},
                "痛点强度假设": {"score": 0, "evidence": [], "keywords": []},
                "解决方案有效假设": {"score": 0, "evidence": [], "keywords": []},
                "替代方案假设": {"score": 0, "evidence": [], "keywords": []}
            },
            "市场假设": {
                "市场规模假设": {"score": 0, "evidence": [], "keywords": []},
                "市场增长假设": {"score": 0, "evidence": [], "keywords": []},
                "用户获取假设": {"score": 0, "evidence": [], "keywords": []},
                "竞争定位假设": {"score": 0, "evidence": [], "keywords": []}
            },
            "商业假设": {
                "付费意愿假设": {"score": 0, "evidence": [], "keywords": []},
                "定价合理假设": {"score": 0, "evidence": [], "keywords": []},
                "收入模式假设": {"score": 0, "evidence": [], "keywords": []},
                "盈利能力假设": {"score": 0, "evidence": [], "keywords": []}
            },
            "执行假设": {
                "技术可行假设": {"score": 0, "evidence": [], "keywords": []},
                "团队能力假设": {"score": 0, "evidence": [], "keywords": []},
                "资源充足假设": {"score": 0, "evidence": [], "keywords": []},
                "时间窗口假设": {"score": 0, "evidence": [], "keywords": []}
            }
        }
        
        # 关键词提取和假设映射模板
        self.keyword_extraction_template = """
请从以下对话内容中提取关键词，并将其归类到对应的创业假设中：

对话内容：{conversation_content}

四层假设框架：
1. 需求假设层：痛点存在、痛点强度、解决方案有效、替代方案
2. 市场假设层：市场规模、市场增长、用户获取、竞争定位  
3. 商业假设层：付费意愿、定价合理、收入模式、盈利能力
4. 执行假设层：技术可行、团队能力、资源充足、时间窗口

请返回JSON格式：
{{
    "extracted_keywords": ["关键词1", "关键词2", ...],
    "hypothesis_mapping": {{
        "需求假设": {{
            "痛点存在假设": ["相关关键词"],
            "痛点强度假设": ["相关关键词"],
            "解决方案有效假设": ["相关关键词"],
            "替代方案假设": ["相关关键词"]
        }},
        "市场假设": {{
            "市场规模假设": ["相关关键词"],
            "市场增长假设": ["相关关键词"],
            "用户获取假设": ["相关关键词"],
            "竞争定位假设": ["相关关键词"]
        }},
        "商业假设": {{
            "付费意愿假设": ["相关关键词"],
            "定价合理假设": ["相关关键词"],
            "收入模式假设": ["相关关键词"],
            "盈利能力假设": ["相关关键词"]
        }},
        "执行假设": {{
            "技术可行假设": ["相关关键词"],
            "团队能力假设": ["相关关键词"],
            "资源充足假设": ["相关关键词"],
            "时间窗口假设": ["相关关键词"]
        }}
    }},
    "confidence_score": 0.85
}}
"""
        
        # 假设更新模板
        self.hypothesis_update_template = """
基于新的关键词和证据，请更新对应假设的评分和内容：

当前假设状态：
{current_hypothesis}

新增关键词：{new_keywords}
新增证据：{new_evidence}

请评估这些新信息对假设的影响，返回JSON格式：
{{
    "updated_score": 75,  // 0-100分
    "score_change": +10,  // 相对之前的变化
    "reasoning": "评分变化的原因",
    "updated_evidence": ["更新后的证据列表"],
    "confidence_level": "high"  // low/medium/high
}}
"""
    
    async def process_conversation_for_hypotheses(
        self, 
        conversation_content: str,
        current_hypotheses: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """基于假设驱动的对话内容处理"""
        
        try:
            # 第一步：提取关键词并映射到假设
            keyword_mapping = await self._extract_and_map_keywords(conversation_content)
            
            # 第二步：更新假设评分和内容
            updated_hypotheses = await self._update_hypotheses(
                keyword_mapping, 
                current_hypotheses or self.hypothesis_layers.copy()
            )
            
            # 第三步：保持原始信息不变，只更新假设层
            result = {
                "original_conversation": conversation_content,
                "extracted_keywords": keyword_mapping.get("extracted_keywords", []),
                "updated_hypotheses": updated_hypotheses,
                "processing_timestamp": datetime.now().isoformat(),
                "confidence_scores": {
                    "extraction_confidence": keyword_mapping.get("confidence_score", 0.8),
                    "hypothesis_completeness": self._calculate_hypothesis_completeness(updated_hypotheses),
                    "consistency_score": self._calculate_consistency_score(updated_hypotheses)
                }
            }
            
            logger.info(f"假设驱动处理完成，提取关键词: {len(keyword_mapping.get('extracted_keywords', []))}")
            return result
            
        except Exception as e:
            logger.error(f"假设驱动处理失败: {e}")
            # 降级处理：返回基础结构
            return self._create_fallback_result(conversation_content)
    
    async def fuse_information(
        self, 
        existing_info: Dict[str, Any], 
        new_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """兼容原有接口的信息融合（简化版）"""
        
        # 如果现有信息为空，直接返回新信息
        if not existing_info or not existing_info.get("confidence_scores", {}).get("extraction_confidence", 0):
            return new_info
        
        # 如果新信息为空或质量很低，返回现有信息
        if not new_info or new_info.get("confidence_scores", {}).get("extraction_confidence", 0) < 0.2:
            return existing_info
        
        try:
            # 使用AI进行智能融合
            if self.fusion_config["conflict_resolution_strategy"] == "ai_mediated":
                return await self._ai_mediated_fusion(existing_info, new_info)
            elif self.fusion_config["conflict_resolution_strategy"] == "newest_wins":
                return self._newest_wins_fusion(existing_info, new_info)
            elif self.fusion_config["conflict_resolution_strategy"] == "highest_confidence":
                return self._highest_confidence_fusion(existing_info, new_info)
            else:
                return self._simple_merge_fusion(existing_info, new_info)
                
        except Exception as e:
            logger.error(f"信息融合失败: {e}")
            # 降级到简单合并
            return self._simple_merge_fusion(existing_info, new_info)
    
    async def _ai_mediated_fusion(
        self, 
        existing_info: Dict[str, Any], 
        new_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """AI调解的信息融合"""
        
        try:
            prompt = self.fusion_template.format(
                existing_info=json.dumps(existing_info, ensure_ascii=False, indent=2),
                new_info=json.dumps(new_info, ensure_ascii=False, indent=2)
            )
            
            response = await llm_service.generate_response(
                prompt=prompt,
                system_prompt="你是一个专业的信息融合专家，能够智能地合并和解决信息冲突，确保数据的一致性和完整性。",
                temperature=self.fusion_config["temperature"],
                max_tokens=self.fusion_config["max_tokens"]
            )
            
            # 解析融合结果 - 处理markdown代码块包装
            json_content = self._extract_json_from_response(response)
            fused_info = json.loads(json_content)
            
            # 验证融合结果的结构
            if self._validate_structure(fused_info):
                logger.info("AI调解融合成功")
                return fused_info
            else:
                logger.warning("AI融合结果结构不正确，降级到简单合并")
                return self._simple_merge_fusion(existing_info, new_info)
                
        except Exception as e:
            logger.error(f"AI调解融合失败: {e}")
            return self._simple_merge_fusion(existing_info, new_info)
    
    async def _extract_and_map_keywords(self, conversation_content: str) -> Dict[str, Any]:
        """提取关键词并映射到假设"""
        
        try:
            prompt = self.keyword_extraction_template.format(
                conversation_content=conversation_content
            )
            
            response = await llm_service.generate_response(
                prompt=prompt,
                system_prompt="你是一个专业的创业分析师，擅长从对话中提取关键信息并归类到创业假设框架中。",
                temperature=0.1,
                max_tokens=2000
            )
            
            # 解析响应
            json_content = self._extract_json_from_response(response)
            keyword_mapping = json.loads(json_content)
            
            logger.debug(f"关键词提取成功，提取到 {len(keyword_mapping.get('extracted_keywords', []))} 个关键词")
            return keyword_mapping
            
        except Exception as e:
            logger.error(f"关键词提取失败: {e}")
            # 返回空结构
            return {
                "extracted_keywords": [],
                "hypothesis_mapping": {layer: {hyp: [] for hyp in hypotheses.keys()} 
                                    for layer, hypotheses in self.hypothesis_layers.items()},
                "confidence_score": 0.1
            }
    
    async def _update_hypotheses(
        self, 
        keyword_mapping: Dict[str, Any], 
        current_hypotheses: Dict[str, Any]
    ) -> Dict[str, Any]:
        """基于关键词映射更新假设"""
        
        updated_hypotheses = current_hypotheses.copy()
        hypothesis_mapping = keyword_mapping.get("hypothesis_mapping", {})
        
        # 遍历每个假设层
        for layer_name, layer_hypotheses in hypothesis_mapping.items():
            if layer_name not in updated_hypotheses:
                continue
                
            # 遍历该层的每个假设
            for hypothesis_name, keywords in layer_hypotheses.items():
                if hypothesis_name not in updated_hypotheses[layer_name] or not keywords:
                    continue
                
                # 更新假设的关键词和证据
                current_hypothesis = updated_hypotheses[layer_name][hypothesis_name]
                
                # 添加新关键词（去重）
                existing_keywords = set(current_hypothesis.get("keywords", []))
                new_keywords = [kw for kw in keywords if kw not in existing_keywords]
                current_hypothesis["keywords"].extend(new_keywords)
                
                # 将关键词作为证据添加
                if new_keywords:
                    evidence_text = f"从对话中提取: {', '.join(new_keywords)}"
                    current_hypothesis["evidence"].append(evidence_text)
                    
                    # 简单评分逻辑：有新关键词就提升评分
                    current_score = current_hypothesis.get("score", 0)
                    score_boost = min(len(new_keywords) * 5, 20)  # 每个关键词+5分，最多+20分
                    new_score = min(current_score + score_boost, 100)
                    current_hypothesis["score"] = new_score
                    
                    logger.debug(f"更新假设 {hypothesis_name}: 评分 {current_score} -> {new_score}")
        
        return updated_hypotheses
    
    def _newest_wins_fusion(
        self, 
        existing_info: Dict[str, Any], 
        new_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """新信息优先的融合策略"""
        
        fused = existing_info.copy()
        
        # 遍历新信息的每个部分
        for section, section_data in new_info.items():
            if section == "confidence_scores":
                continue
                
            if isinstance(section_data, dict):
                if section not in fused:
                    fused[section] = {}
                
                for field, value in section_data.items():
                    # 如果新值不为空，则使用新值
                    if value and value != "" and value != []:
                        fused[section][field] = value
        
        # 更新置信度分数
        fused["confidence_scores"] = self._calculate_fusion_confidence(existing_info, new_info)
        
        return fused 
   
    def _highest_confidence_fusion(
        self, 
        existing_info: Dict[str, Any], 
        new_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """高置信度优先的融合策略"""
        
        existing_confidence = existing_info.get("confidence_scores", {}).get("extraction_confidence", 0)
        new_confidence = new_info.get("confidence_scores", {}).get("extraction_confidence", 0)
        
        # 如果新信息置信度更高，使用新信息优先策略
        if new_confidence > existing_confidence:
            return self._newest_wins_fusion(existing_info, new_info)
        else:
            # 否则保持现有信息，只补充缺失部分
            return self._complement_missing_info(existing_info, new_info)
    
    def _simple_merge_fusion(
        self, 
        existing_info: Dict[str, Any], 
        new_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """简单合并融合策略"""
        
        fused = existing_info.copy()
        
        for section, section_data in new_info.items():
            if section == "confidence_scores":
                continue
                
            if isinstance(section_data, dict):
                if section not in fused:
                    fused[section] = {}
                
                for field, value in section_data.items():
                    existing_value = fused[section].get(field)
                    
                    # 合并逻辑
                    if not existing_value or existing_value == "" or existing_value == []:
                        # 现有值为空，使用新值
                        fused[section][field] = value
                    elif isinstance(value, list) and isinstance(existing_value, list):
                        # 列表类型，合并去重
                        combined = list(set(existing_value + value))
                        fused[section][field] = combined
                    elif value and value != "" and value != []:
                        # 新值不为空且现有值也不为空，保持现有值（可以根据需要调整策略）
                        pass
        
        # 更新置信度分数
        fused["confidence_scores"] = self._calculate_fusion_confidence(existing_info, new_info)
        
        return fused
    
    def _complement_missing_info(
        self, 
        existing_info: Dict[str, Any], 
        new_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """补充缺失信息"""
        
        fused = existing_info.copy()
        
        for section, section_data in new_info.items():
            if section == "confidence_scores":
                continue
                
            if isinstance(section_data, dict):
                if section not in fused:
                    fused[section] = {}
                
                for field, value in section_data.items():
                    existing_value = fused[section].get(field)
                    
                    # 只补充缺失的信息
                    if not existing_value or existing_value == "" or existing_value == []:
                        fused[section][field] = value
        
        # 保持原有置信度，但可能略微提升完整性
        existing_scores = existing_info.get("confidence_scores", {})
        new_scores = new_info.get("confidence_scores", {})
        
        fused["confidence_scores"] = {
            "extraction_confidence": existing_scores.get("extraction_confidence", 0.5),
            "information_completeness": min(1.0, existing_scores.get("information_completeness", 0.5) + 0.1),
            "consistency_score": max(existing_scores.get("consistency_score", 0.5), new_scores.get("consistency_score", 0.5))
        }
        
        return fused
    
    def _calculate_fusion_confidence(
        self, 
        existing_info: Dict[str, Any], 
        new_info: Dict[str, Any]
    ) -> Dict[str, float]:
        """计算融合后的置信度分数"""
        
        existing_scores = existing_info.get("confidence_scores", {})
        new_scores = new_info.get("confidence_scores", {})
        
        # 提取置信度
        existing_confidence = existing_scores.get("extraction_confidence", 0.5)
        new_confidence = new_scores.get("extraction_confidence", 0.5)
        
        # 提取完整性
        existing_completeness = existing_scores.get("information_completeness", 0.5)
        new_completeness = new_scores.get("information_completeness", 0.5)
        
        # 一致性
        existing_consistency = existing_scores.get("consistency_score", 0.5)
        new_consistency = new_scores.get("consistency_score", 0.5)
        
        # 融合后的置信度计算
        fused_confidence = (existing_confidence + new_confidence) / 2
        fused_completeness = max(existing_completeness, new_completeness)  # 完整性取最高
        fused_consistency = (existing_consistency + new_consistency) / 2
        
        return {
            "extraction_confidence": min(1.0, fused_confidence),
            "information_completeness": min(1.0, fused_completeness),
            "consistency_score": min(1.0, fused_consistency)
        }
    
    def _validate_structure(self, info: Dict[str, Any]) -> bool:
        """验证信息结构的完整性"""
        
        required_sections = [
            "project_overview", "problem_solution", "market_info",
            "product_details", "business_model", "team_resources", "confidence_scores"
        ]
        
        for section in required_sections:
            if section not in info:
                return False
            
            if section == "confidence_scores":
                required_scores = ["extraction_confidence", "information_completeness", "consistency_score"]
                for score in required_scores:
                    if score not in info[section]:
                        return False
        
        return True   
 
    def _extract_json_from_response(self, response: str) -> str:
        """从LLM响应中提取JSON内容，处理markdown代码块包装"""
        
        # 去除首尾空白
        response = response.strip()
        
        # 如果响应以```json开头，提取代码块中的内容
        if response.startswith('```json'):
            start_index = response.find('\n') + 1
            end_index = response.rfind('```')
            
            if start_index > 0 and end_index > start_index:
                json_content = response[start_index:end_index].strip()
                logger.debug(f"从markdown代码块中提取JSON: {len(json_content)}字符")
                return self._clean_json_content(json_content)
        
        # 如果响应以```开头，也尝试提取
        elif response.startswith('```'):
            lines = response.split('\n')
            if len(lines) > 1:
                start_line = 1
                end_line = len(lines)
                for i in range(len(lines) - 1, 0, -1):
                    if lines[i].strip() == '```':
                        end_line = i
                        break
                
                json_content = '\n'.join(lines[start_line:end_line]).strip()
                logger.debug(f"从代码块中提取JSON: {len(json_content)}字符")
                return self._clean_json_content(json_content)
        
        # 查找JSON结构
        json_start = response.find('{')
        json_end = response.rfind('}') + 1
        
        if json_start != -1 and json_end > json_start:
            json_content = response[json_start:json_end].strip()
            logger.debug(f"从响应中提取JSON结构: {len(json_content)}字符")
            return self._clean_json_content(json_content)
        
        # 返回原始响应
        logger.warning("未找到有效的JSON结构，返回原始响应")
        return response
    
    def _clean_json_content(self, json_content: str) -> str:
        """清理JSON内容，修复常见格式问题"""
        try:
            # 先尝试直接解析
            json.loads(json_content)
            return json_content
        except json.JSONDecodeError:
            # 修复常见问题
            cleaned = json_content
            
            # 修复单引号问题
            import re
            # 将属性名的单引号替换为双引号
            cleaned = re.sub(r"'([^']+)':", r'"\1":', cleaned)
            # 将字符串值的单引号替换为双引号（但要避免撇号）
            cleaned = re.sub(r":\s*'([^']*)'", r': "\1"', cleaned)
            
            # 修复尾随逗号
            cleaned = re.sub(r',(\s*[}\]])', r'\1', cleaned)
            
            # 修复缺少逗号的问题
            cleaned = re.sub(r'"\s*\n\s*"', '",\n"', cleaned)
            
            # 修复属性名没有引号的问题
            cleaned = re.sub(r'(\w+):', r'"\1":', cleaned)
            
            logger.debug(f"JSON清理完成，原长度: {len(json_content)}, 新长度: {len(cleaned)}")
            return cleaned
    
    def _calculate_hypothesis_completeness(self, hypotheses: Dict[str, Any]) -> float:
        """计算假设完整度"""
        total_hypotheses = 0
        completed_hypotheses = 0
        
        for layer_name, layer_hypotheses in hypotheses.items():
            for hypothesis_name, hypothesis_data in layer_hypotheses.items():
                total_hypotheses += 1
                # 如果有关键词或评分>0，认为已开始验证
                if (hypothesis_data.get("keywords") or 
                    hypothesis_data.get("score", 0) > 0):
                    completed_hypotheses += 1
        
        return completed_hypotheses / total_hypotheses if total_hypotheses > 0 else 0
    
    def _calculate_consistency_score(self, hypotheses: Dict[str, Any]) -> float:
        """计算假设一致性评分"""
        # 简化版：检查各层假设评分的平衡性
        layer_scores = []
        
        for layer_name, layer_hypotheses in hypotheses.items():
            layer_total = sum(h.get("score", 0) for h in layer_hypotheses.values())
            layer_avg = layer_total / len(layer_hypotheses) if layer_hypotheses else 0
            layer_scores.append(layer_avg)
        
        if not layer_scores:
            return 0.5
        
        # 计算标准差，越小越一致
        import statistics
        if len(layer_scores) > 1:
            std_dev = statistics.stdev(layer_scores)
            # 将标准差转换为一致性评分（0-1）
            consistency = max(0, 1 - (std_dev / 50))  # 假设50分为最大可接受偏差
        else:
            consistency = 1.0
        
        return consistency
    
    def _create_fallback_result(self, conversation_content: str) -> Dict[str, Any]:
        """创建降级处理结果"""
        return {
            "original_conversation": conversation_content,
            "extracted_keywords": [],
            "updated_hypotheses": self.hypothesis_layers.copy(),
            "processing_timestamp": datetime.now().isoformat(),
            "confidence_scores": {
                "extraction_confidence": 0.1,
                "hypothesis_completeness": 0.0,
                "consistency_score": 0.5
            },
            "error": "处理失败，返回基础结构"
        }