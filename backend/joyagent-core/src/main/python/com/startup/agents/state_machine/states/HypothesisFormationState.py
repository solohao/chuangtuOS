#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
假设形成状态
负责创业类型识别和假设数据提取
"""

from typing import Dict, Any, Optional, Tuple
from loguru import logger
import json
import re

from .BaseState import BaseState, StateResult
from ...prompts.StartupPromptManager import prompt_manager, PromptType
from com.jd.genie.agent.llm.LLMService import llm_service


class StartupType:
    """创业类型常量"""
    PAIN_DRIVEN = "pain_driven"
    TECH_DRIVEN = "tech_driven"
    BUSINESS_MODEL_DRIVEN = "business_model_driven"
    UNKNOWN = "unknown"


class HypothesisFormationState(BaseState):
    """假设形成状态"""
    
    def __init__(self):
        super().__init__("假设形成状态")
        self.startup_type = None
        self.startup_type_confidence = 0.0
        self.hypothesis_data = None
        self.type_identification_attempts = 0
        self.hypothesis_extraction_attempts = 0
        self.max_attempts = 3
    
    async def process(self, user_input: str, context: Dict[str, Any]) -> StateResult:
        """处理假设形成逻辑"""
        try:
            logger.info(f"假设形成状态处理用户输入: {user_input[:50]}...")
            
            # 1. 创业类型识别（如果尚未识别或需要重新识别）
            if not self.startup_type or self._need_retype_identification(user_input, context):
                type_result = await self._identify_startup_type(user_input, context)
                if not type_result.success:
                    return type_result
            
            # 2. 基于创业类型进行假设提取
            hypothesis_result = await self._extract_hypotheses(user_input, context)
            if not hypothesis_result.success:
                return hypothesis_result
            
            # 3. 判断假设形成的完整性
            completeness = self._calculate_hypothesis_completeness()
            
            # 4. 决定下一步行动
            next_action = self._determine_next_action(completeness, context)
            
            result = StateResult(
                success=True,
                message=self._generate_formation_message(completeness),
                data={
                    "startup_type": self.startup_type,
                    "startup_type_confidence": self.startup_type_confidence,
                    "hypothesis_data": self.hypothesis_data,
                    "hypothesis_completeness": completeness,
                    "next_state": next_action["next_state"],
                    "formation_complete": next_action["formation_complete"]
                }
            )
            
            self._record_processing(user_input, result)
            return result
            
        except Exception as e:
            logger.error(f"假设形成状态处理失败: {e}")
            return StateResult(
                success=False,
                message=f"假设形成处理出现错误: {str(e)}",
                data={"error": str(e)}
            )
    
    def _need_retype_identification(self, user_input: str, context: Dict[str, Any]) -> bool:
        """判断是否需要重新识别创业类型"""
        # 如果没有识别过，需要识别
        if not self.startup_type:
            return True
        
        # 如果置信度过低，需要重新识别
        if self.startup_type_confidence < 0.6:
            return True
        
        # 如果用户提供了新的关键信息，可能需要重新识别
        new_info_keywords = ["其实", "实际上", "准确来说", "更正", "应该是"]
        if any(keyword in user_input for keyword in new_info_keywords):
            logger.info("检测到用户提供了修正信息，需要重新识别创业类型")
            return True
        
        return False
    
    async def _identify_startup_type(self, user_input: str, context: Dict[str, Any]) -> StateResult:
        """识别创业类型"""
        try:
            self.type_identification_attempts += 1
            
            if self.type_identification_attempts > self.max_attempts:
                logger.warning("创业类型识别达到最大尝试次数，使用默认类型")
                self.startup_type = StartupType.UNKNOWN
                self.startup_type_confidence = 0.5
                return StateResult(success=True, message="使用默认创业类型")
            
            # 构建识别上下文
            identification_context = {
                "user_input": user_input,
                "context": context.get("additional_context", {})
            }
            
            # 获取prompt
            system_prompt = prompt_manager.get_system_prompt(PromptType.STARTUP_TYPE_IDENTIFICATION, identification_context)
            user_prompt = prompt_manager.get_user_prompt(PromptType.STARTUP_TYPE_IDENTIFICATION, identification_context)
            
            # 调用LLM
            response = await llm_service.generate_response(
                prompt=user_prompt,
                system_prompt=system_prompt,
                model=llm_service.get_entrepreneurship_model(),
                temperature=0.3,
                max_tokens=800
            )
            
            # 解析响应
            result = self._parse_startup_type_response(response)
            
            if result:
                self.startup_type = result["startup_type"]
                self.startup_type_confidence = result.get("confidence", 0.8)
                
                logger.info(f"创业类型识别成功: {self.startup_type} (置信度: {self.startup_type_confidence})")
                return StateResult(
                    success=True,
                    message=f"识别为{self._get_startup_type_display(self.startup_type)}",
                    data=result
                )
            else:
                logger.error("创业类型识别解析失败")
                return StateResult(success=False, message="创业类型识别失败")
                
        except Exception as e:
            logger.error(f"创业类型识别异常: {e}")
            return StateResult(success=False, message=f"创业类型识别异常: {str(e)}")
    
    def _parse_startup_type_response(self, response: str) -> Optional[Dict[str, Any]]:
        """解析创业类型识别响应"""
        try:
            # 清理响应内容
            cleaned_response = response.strip()
            
            # 处理GLM4.5的```json代码块格式
            if cleaned_response.startswith('```json'):
                lines = cleaned_response.split('\n')
                json_lines = []
                in_json_block = False
                
                for line in lines:
                    if line.strip() == '```json':
                        in_json_block = True
                        continue
                    elif line.strip() == '```':
                        break
                    elif in_json_block:
                        json_lines.append(line)
                
                if json_lines:
                    json_str = '\n'.join(json_lines)
                else:
                    json_match = re.search(r'\{.*\}', cleaned_response, re.DOTALL)
                    if json_match:
                        json_str = json_match.group()
                    else:
                        return None
            else:
                json_match = re.search(r'\{.*\}', cleaned_response, re.DOTALL)
                if json_match:
                    json_str = json_match.group()
                else:
                    return None
            
            # 解析JSON
            result = json.loads(json_str)
            
            # 验证必要字段
            if all(key in result for key in ["startup_type", "reasoning", "confidence"]):
                valid_types = ["pain_driven", "tech_driven", "business_model_driven"]
                if result["startup_type"] in valid_types:
                    return result
            
            return None
            
        except Exception as e:
            logger.error(f"解析创业类型响应失败: {e}")
            return None
    
    async def _extract_hypotheses(self, user_input: str, context: Dict[str, Any]) -> StateResult:
        """提取假设数据"""
        try:
            self.hypothesis_extraction_attempts += 1
            
            if self.hypothesis_extraction_attempts > self.max_attempts:
                logger.warning("假设提取达到最大尝试次数")
                return StateResult(success=False, message="假设提取失败，尝试次数过多")
            
            # 构建假设提取上下文
            extraction_context = {
                "user_input": user_input,
                "startup_type": self.startup_type,
                "context": context.get("additional_context", {})
            }
            
            # 获取prompt
            system_prompt = prompt_manager.get_system_prompt(PromptType.HYPOTHESIS_EXTRACTION, extraction_context)
            user_prompt = prompt_manager.get_user_prompt(PromptType.HYPOTHESIS_EXTRACTION, extraction_context)
            
            # 调用LLM
            response = await llm_service.generate_response(
                prompt=user_prompt,
                system_prompt=system_prompt,
                model=llm_service.get_entrepreneurship_model(),
                temperature=0.2,
                max_tokens=1500
            )
            
            # 解析假设数据
            hypothesis_data = self._parse_hypothesis_data(response)
            
            if hypothesis_data:
                self.hypothesis_data = hypothesis_data
                logger.info("假设数据提取成功")
                return StateResult(
                    success=True,
                    message="假设数据提取完成",
                    data={"hypothesis_data": hypothesis_data}
                )
            else:
                logger.error("假设数据解析失败")
                return StateResult(success=False, message="假设数据解析失败")
                
        except Exception as e:
            logger.error(f"假设提取异常: {e}")
            return StateResult(success=False, message=f"假设提取异常: {str(e)}")
    
    def _parse_hypothesis_data(self, response: str) -> Optional[Dict[str, Any]]:
        """解析假设数据响应"""
        try:
            # 清理响应内容
            cleaned_response = response.strip()
            
            # 处理代码块格式
            if cleaned_response.startswith('```json'):
                lines = cleaned_response.split('\n')
                json_lines = []
                in_json_block = False
                
                for line in lines:
                    if line.strip() == '```json':
                        in_json_block = True
                        continue
                    elif line.strip() == '```':
                        break
                    elif in_json_block:
                        json_lines.append(line)
                
                if json_lines:
                    json_str = '\n'.join(json_lines)
                else:
                    json_match = re.search(r'\{.*\}', cleaned_response, re.DOTALL)
                    if json_match:
                        json_str = json_match.group()
                    else:
                        return None
            else:
                json_match = re.search(r'\{.*\}', cleaned_response, re.DOTALL)
                if json_match:
                    json_str = json_match.group()
                else:
                    return None
            
            # 清理JSON字符串
            json_str = self._clean_json_string(json_str)
            
            # 解析JSON
            data = json.loads(json_str)
            
            # 验证JSON结构
            if self._validate_hypothesis_json_structure(data):
                return data
            else:
                return None
                
        except Exception as e:
            logger.error(f"解析假设数据失败: {e}")
            return None
    
    def _clean_json_string(self, json_str: str) -> str:
        """清理JSON字符串中的格式问题"""
        # 移除可能的注释
        json_str = re.sub(r'//.*?\n', '\n', json_str)
        json_str = re.sub(r'/\*.*?\*/', '', json_str, flags=re.DOTALL)
        
        # 移除多余的逗号
        json_str = re.sub(r',\s*}', '}', json_str)
        json_str = re.sub(r',\s*]', ']', json_str)
        
        return json_str.strip()
    
    def _validate_hypothesis_json_structure(self, data: Dict[str, Any]) -> bool:
        """验证假设数据JSON结构"""
        required_layers = [
            "problem_solution_fit",
            "product_market_fit", 
            "business_model_fit",
            "execution_fit"
        ]
        
        # 检查必需的层级
        for layer in required_layers:
            if layer not in data:
                logger.error(f"缺少必需的假设层: {layer}")
                return False
            
            if not isinstance(data[layer], dict):
                logger.error(f"假设层 {layer} 不是字典类型")
                return False
        
        return True
    
    def _calculate_hypothesis_completeness(self) -> float:
        """计算假设形成的完整性 - 更严格的评估"""
        if not self.hypothesis_data:
            return 0.0
        
        total_weight = 0
        valid_weight = 0
        
        # 四层假设的权重分配
        layer_weights = {
            "problem_solution_fit": 0.25,  # 需求假设
            "product_market_fit": 0.25,    # 市场假设  
            "business_model_fit": 0.25,    # 商业假设
            "execution_capability_fit": 0.25  # 执行假设
        }
        
        for layer_name, layer_data in self.hypothesis_data.items():
            layer_weight = layer_weights.get(layer_name, 0.1)
            total_weight += layer_weight
            
            if isinstance(layer_data, dict):
                layer_completeness = self._assess_layer_completeness(layer_name, layer_data)
                valid_weight += layer_weight * layer_completeness
        
        return valid_weight / total_weight if total_weight > 0 else 0.0
    
    def _assess_layer_completeness(self, layer_name: str, layer_data: Dict[str, Any]) -> float:
        """评估单层假设的完整性"""
        if not layer_data:
            return 0.0
        
        # 检查关键字段
        key_fields = ["hypothesis", "confidence", "evidence", "validation_method"]
        total_fields = len(key_fields)
        valid_fields = 0
        
        for field in key_fields:
            if field in layer_data:
                value = layer_data[field]
                if field == "hypothesis" and isinstance(value, str) and len(value.strip()) > 10:
                    # 假设文本需要有实际内容
                    valid_fields += 1
                elif field == "confidence" and isinstance(value, (int, float)) and 0 <= value <= 100:
                    # 置信度需要是合理数值
                    valid_fields += 1
                elif field == "evidence" and isinstance(value, str) and len(value.strip()) > 5:
                    # 证据需要有内容
                    valid_fields += 1
                elif field == "validation_method" and isinstance(value, str) and len(value.strip()) > 5:
                    # 验证方法需要有内容
                        valid_fields += 1
        
        base_completeness = valid_fields / total_fields
        
        # 如果置信度过低，降低完整性评分
        confidence = layer_data.get("confidence", 0)
        if isinstance(confidence, (int, float)) and confidence < 30:
            base_completeness *= 0.5  # 低置信度假设的完整性打折扣
        
        return base_completeness
    
    def _determine_next_action(self, completeness: float, context: Dict[str, Any]) -> Dict[str, Any]:
        """决定下一步行动"""
        if completeness >= 0.8:
            # 假设形成完整，可以进入验证设计
            return {
                "next_state": "validation_design",
                "formation_complete": True
            }
        elif completeness >= 0.5:
            # 假设基本形成，但可能需要更多信息
            return {
                "next_state": "hypothesis_formation",
                "formation_complete": False
            }
        else:
            # 信息不足，需要澄清
            return {
                "next_state": "clarification",
                "formation_complete": False
            }
    
    def _generate_formation_message(self, completeness: float) -> str:
        """生成假设形成的消息"""
        startup_type_display = self._get_startup_type_display(self.startup_type or StartupType.UNKNOWN)
        completeness_percent = int(completeness * 100)
        
        if completeness >= 0.8:
            return f"""🎯 **假设形成阶段完成**

✅ **创业类型识别**：{startup_type_display}
📊 **假设完整度**：{completeness_percent}%

🔬 **四层假设已建立**：
• 需求假设：用户痛点与解决方案匹配度
• 市场假设：目标市场规模与竞争格局
• 商业假设：盈利模式与收入来源
• 执行假设：团队能力与资源配置

⏭️ **进入下一阶段**：验证方法设计，我将为您制定具体的验证方案。"""
        elif completeness >= 0.5:
            return f"""🔍 **假设形成进行中**

✅ **创业类型识别**：{startup_type_display}
📊 **假设完整度**：{completeness_percent}%

🛠️ **当前状态**：已形成基本假设框架，建议补充更多细节信息以获得更精准的分析。

💡 **建议**：可以详细说明您的目标用户、核心功能、商业模式等关键信息。"""
        else:
            return f"""🚀 **假设形成阶段启动**

🔍 **创业类型**：初步识别为{startup_type_display}
📊 **信息收集进度**：{completeness_percent}%

📝 **当前任务**：需要更多项目信息来构建完整的四层假设验证体系。

❓ **建议补充**：项目的核心价值主张、目标市场、技术实现方案等关键信息。"""
    
    def _get_startup_type_display(self, startup_type: str) -> str:
        """获取创业类型的显示名称"""
        display_names = {
            StartupType.PAIN_DRIVEN: "痛点驱动创业",
            StartupType.TECH_DRIVEN: "技术驱动创业",
            StartupType.BUSINESS_MODEL_DRIVEN: "商业模式驱动创业",
            StartupType.UNKNOWN: "综合分析"
        }
        return display_names.get(startup_type, "未知类型")
    
    def get_formation_status(self) -> Dict[str, Any]:
        """获取假设形成状态信息"""
        return {
            "startup_type": self.startup_type,
            "startup_type_confidence": self.startup_type_confidence,
            "hypothesis_completeness": self._calculate_hypothesis_completeness() if self.hypothesis_data else 0.0,
            "type_identification_attempts": self.type_identification_attempts,
            "hypothesis_extraction_attempts": self.hypothesis_extraction_attempts,
            "has_hypothesis_data": self.hypothesis_data is not None
        }