#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创业星球多智能体系统 - Python一键启动脚本
支持启动所有后端服务：JoyAgent-Core (Python) + Genie-Tool (Python) + Genie-Client (Python)
"""

import os
import sys
import time
import subprocess
import threading
import signal
import argparse
import socket
from pathlib import Path
from typing import List, Dict, Optional
import psutil
import requests

class Colors:
    """终端颜色定义"""
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    PURPLE = '\033[0;35m'
    CYAN = '\033[0;36m'
    WHITE = '\033[1;37m'
    NC = '\033[0m'  # No Color

class Logger:
    """日志输出类"""
    
    @staticmethod
    def info(message: str):
        print(f"{Colors.BLUE}[INFO]{Colors.NC} {message}")
    
    @staticmethod
    def success(message: str):
        print(f"{Colors.GREEN}[SUCCESS]{Colors.NC} {message}")
    
    @staticmethod
    def warning(message: str):
        print(f"{Colors.YELLOW}[WARNING]{Colors.NC} {message}")
    
    @staticmethod
    def error(message: str):
        print(f"{Colors.RED}[ERROR]{Colors.NC} {message}")
    
    @staticmethod
    def debug(message: str):
        print(f"{Colors.PURPLE}[DEBUG]{Colors.NC} {message}")

class ServiceManager:
    """服务管理器"""
    
    def __init__(self):
        self.processes: Dict[str, subprocess.Popen] = {}
        self.root_dir = Path(__file__).parent.absolute()
        self.logger = Logger()
        
        # 服务配置 - 全部使用Python服务（RAG服务已简化为前端直接调用MiniMax-M1）
        self.services = {
            'joyagent-core': {
                'name': 'JoyAgent-Core (Python智能体核心服务)',
                'port': 8080,
                'dir': 'backend/joyagent-core/src/main/python',
                'start_cmd': [sys.executable, '-m', 'com.jd.genie.GenieApplication'],
                'health_url': '${PROTOCOL}://${DOMAIN_HOST}${MAIN_PORT}/web/health',
                'required': True,
                'type': 'python',
                'priority': 1  # 提升优先级
            },
            'genie-tool': {
                'name': 'Genie-Tool (Python工具服务)',
                'port': 1601,
                'dir': 'backend/genie-tool',
                'start_cmd': [sys.executable, 'server.py'],
                'health_url': '${PROTOCOL}://${DOMAIN_HOST}:1601/health',
                'required': True,
                'type': 'python',
                'priority': 2
            },
            'genie-client': {
                'name': 'Genie-Client (Python客户端服务)',
                'port': 8188,
                'dir': 'backend/genie-client',
                'start_cmd': [sys.executable, 'server.py'],
                'health_url': '${PROTOCOL}://${DOMAIN_HOST}:8188/health',
                'required': True,
                'type': 'python',
                'priority': 3
            }
        }
    
    def check_environment(self) -> bool:
        """检查环境配置"""
        self.logger.info("检查环境配置...")
        
        # 检查config目录下的环境配置文件
        config_dir = self.root_dir / 'config'
        environment = os.getenv("APP_ENV", "development")
        env_file = config_dir / f'.env.{environment}'
        
        if not env_file.exists():
            self.logger.error(f"环境配置文件 {env_file} 不存在！")
            self.logger.info(f"请确保 config/.env.{environment} 文件存在")
            return False
        
        # 检查API Key配置
        try:
            with open(env_file, 'r', encoding='utf-8') as f:
                content = f.read()
                if 'your_modelscope_api_key_here' in content or 'your_dev_modelscope_token_here' in content:
                    self.logger.error("API Key未配置，仍为占位符")
                    self.logger.info("请在对应的环境配置文件中设置正确的 MODELSCOPE_ACCESS_TOKEN")
                    self.logger.info("然后重新运行配置构建脚本")
                    return False
        except Exception as e:
            self.logger.error(f"读取配置文件失败: {e}")
            return False
        
        self.logger.success("环境配置检查通过")
        return True
    
    def check_dependencies(self, service_types: List[str]) -> bool:
        """检查依赖环境"""
        self.logger.info("检查依赖环境...")
        
        # 检查Python
        try:
            python_version = subprocess.check_output([sys.executable, '--version'], 
                                                   stderr=subprocess.STDOUT, text=True).strip()
            self.logger.success(f"Python: {python_version}")
        except Exception as e:
            self.logger.error(f"Python检查失败: {e}")
            return False
        
        # 现在所有服务都是Python服务，不需要检查Java和Maven
        self.logger.info("所有服务均为Python服务，已集成创业引导智能体V2功能")
        
        return True
    
    def check_port(self, port: int, service_name: str) -> bool:
        """检查端口是否被占用"""
        try:
            for conn in psutil.net_connections():
                if conn.laddr and conn.laddr.port == port and conn.status == psutil.CONN_LISTEN:
                    self.logger.warning(f"端口 {port} 已被占用，可能 {service_name} 已在运行")
                    return False
            return True
        except Exception:
            # 如果psutil检查失败，尝试简单的连接测试
            import socket
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                result = s.connect_ex(('localhost', port))
                if result == 0:
                    self.logger.warning(f"端口 {port} 已被占用，可能 {service_name} 已在运行")
                    return False
            return True
    
    def prepare_java_service(self, service_name: str) -> bool:
        """准备Java服务（已废弃，所有服务均为Python）"""
        # 所有服务现在都是Python服务，已集成创业智能体功能
        return True
    
    def prepare_python_service(self, service_name: str) -> bool:
        """准备Python服务（使用全局环境，跳过虚拟环境创建）"""
        service_dir = self.root_dir / self.services[service_name]['dir']
        
        # 检查服务目录是否存在
        if not service_dir.exists():
            self.logger.error(f"服务目录不存在: {service_dir}")
            return False
        
        # 使用全局环境，不创建虚拟环境
        if service_name == 'joyagent-core':
            self.logger.info(f"{service_name} 使用全局Python环境，集成创业引导智能体V2和评分智能体V2功能")
        else:
            self.logger.info(f"{service_name} 使用全局Python环境")
        return True
    
    def start_service(self, service_name: str) -> bool:
        """启动单个服务"""
        service = self.services[service_name]
        service_dir = self.root_dir / service['dir']
        
        self.logger.info(f"启动 {service['name']}...")
        
        # 检查端口
        if not self.check_port(service['port'], service['name']):
            return False
        
        # 准备服务环境
        if service['type'] == 'java':
            if not self.prepare_java_service(service_name):
                return False
        elif service['type'] == 'python':
            if not self.prepare_python_service(service_name):
                return False
        
        # 启动服务
        try:
            # 设置环境变量
            env = os.environ.copy()
            
            # 加载config目录下的环境文件
            config_dir = self.root_dir / 'config'
            environment = os.getenv("APP_ENV", "development")
            
            # 按优先级选择唯一的环境文件加载
            env_files = [
                config_dir / f'.env.{environment}',  # .env.development 或 .env.production (首选)
                config_dir / '.env.local',           # 本地覆盖文件
                config_dir / '.env',                 # 通用环境文件（兼容性）
            ]
            
            loaded_env_file = None
            for env_file in env_files:
                if env_file.exists():
                    self.logger.info(f"[INFO] 加载配置文件: {env_file}")
                    self._load_env_file(env_file, env)
                    loaded_env_file = env_file
                    break  # 只加载第一个找到的文件
            
            if not loaded_env_file:
                self.logger.warning(f"[WARNING] 未找到环境配置文件 (.env.{environment})，使用系统环境变量")
            
            # 启动进程
            process = subprocess.Popen(
                service['start_cmd'],
                cwd=service_dir,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            self.processes[service_name] = process
            
            # 启动日志输出线程
            log_thread = threading.Thread(
                target=self._log_output,
                args=(process, service['name']),
                daemon=True
            )
            log_thread.start()
            
            self.logger.success(f"{service['name']} 启动完成 (端口: {service['port']})")
            return True
            
        except Exception as e:
            self.logger.error(f"启动 {service['name']} 失败: {e}")
            return False
    
    def _load_env_file(self, env_file: Path, env_dict: dict):
        """加载环境变量文件"""
        try:
            with open(env_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        env_dict[key.strip()] = value.strip()
        except Exception as e:
            self.logger.warning(f"加载环境文件 {env_file} 失败: {e}")
    
    def _expand_env_vars(self, text: str, env_dict: dict) -> str:
        """展开文本中的环境变量占位符 ${VAR} 格式"""
        import re
        
        def replace_env_var(match):
            var_name = match.group(1)
            if var_name in env_dict:
                return env_dict[var_name]
            else:
                # 如果变量不存在，保持原样并记录警告
                self.logger.warning(f"环境变量 {var_name} 未定义，保持原样")
                return match.group(0)
        
        # 展开 ${VAR} 格式的环境变量
        return re.sub(r'\$\{([^}]+)\}', replace_env_var, text)
    
    def _log_output(self, process: subprocess.Popen, service_name: str):
        """输出服务日志"""
        try:
            if process.stdout:
                for line in iter(process.stdout.readline, ''):
                    if line:
                        print(f"{Colors.CYAN}[{service_name}]{Colors.NC} {line.rstrip()}")
        except Exception:
            pass
    
    def wait_for_service(self, service_name: str, timeout: Optional[int] = None) -> bool:
        """等待服务启动完成"""
        service = self.services[service_name]
        health_url = service.get('health_url')
        
        # 解析健康检查URL中的环境变量占位符
        if health_url:
            # 加载当前环境变量
            env_dict = os.environ.copy()
            # 加载config目录下的环境文件变量
            config_dir = self.root_dir / 'config'
            environment = os.getenv("APP_ENV", "development")
            env_file = config_dir / f'.env.{environment}'
            if env_file.exists():
                self._load_env_file(env_file, env_dict)
            
            # 展开环境变量占位符
            health_url = self._expand_env_vars(health_url, env_dict)
        
        # 使用服务特定的超时时间，如果没有则使用默认值
        if timeout is None:
            timeout = int(service.get('startup_timeout', 15))
        
        if not health_url:
            time.sleep(3)  # 简单等待
            return True
        
        self.logger.info(f"等待 {service['name']} 启动完成... (超时: {timeout}秒)")
        
        for i in range(timeout):
            try:
                response = requests.get(health_url, timeout=2)
                if response.status_code == 200:
                    self.logger.success(f"{service['name']} 健康检查通过")
                    return True
            except Exception as e:
                if i == 0:  # 只在第一次失败时记录详细错误
                    self.logger.debug(f"{service['name']} 健康检查失败: {e}")
            
            time.sleep(1)
        
        self.logger.warning(f"{service['name']} 健康检查超时，但继续启动下一个服务")
        return False
    
    def start_all_services(self, service_names: List[str]) -> bool:
        """启动所有服务 - 按优先级顺序启动"""
        self.logger.info("=== 启动后端服务 ===")
        
        # 按优先级排序服务
        sorted_services = sorted(
            service_names, 
            key=lambda x: self.services[x].get('priority', 999)
        )
        
        self.logger.info(f"服务启动顺序: {' -> '.join(sorted_services)}")
        
        success_count = 0
        for service_name in sorted_services:
            self.logger.info(f"正在启动服务 {service_name}...")
            
            if self.start_service(service_name):
                # 等待服务启动，RAG服务需要更长时间
                startup_timeout = self.services[service_name].get('startup_timeout', 15)
                if service_name == 'rag-service':
                    self.logger.info(f"RAG服务启动中，预计需要 {startup_timeout} 秒...")
                
                if self.wait_for_service(service_name, startup_timeout):
                    success_count += 1
                    if service_name == 'rag-service':
                        self.logger.success("RAG服务启动完成，知识库正在后台加载...")
                        # RAG服务启动后稍等一下，确保完全就绪
                        time.sleep(3)
                else:
                    self.logger.warning(f"{service_name} 健康检查未通过，但服务可能正在启动")
                    success_count += 1  # 仍然计为成功，因为进程已启动
                
                # 服务间启动间隔，RAG服务后等待更长时间
                if service_name == 'rag-service':
                    time.sleep(2)  # RAG服务后多等待一些时间
                else:
                    time.sleep(1)
            else:
                self.logger.error(f"服务 {service_name} 启动失败")
                if self.services[service_name]['required']:
                    self.logger.error(f"必需服务 {service_name} 启动失败，但继续启动其他服务")
                    # 不再直接返回False，而是继续启动其他服务
        
        if success_count > 0:
            self.logger.success("=== 后端服务启动完成 ===")
            self._print_service_info(sorted_services)
            return True
        else:
            self.logger.error("没有服务成功启动")
            return False
    
    def _print_service_info(self, service_names: List[str]):
        """打印服务信息"""
        print(f"\n{Colors.WHITE}服务访问地址 (按启动顺序):{Colors.NC}")
        
        # 按优先级排序显示
        sorted_services = sorted(
            [name for name in service_names if name in self.processes], 
            key=lambda x: self.services[x].get('priority', 999)
        )
        
        for service_name in sorted_services:
            service = self.services[service_name]
            priority_indicator = "🥇" if service.get('priority') == 1 else "  "
            # 从环境变量获取协议和域名，默认为开发环境配置
            protocol = os.getenv('PROTOCOL', 'http')
            domain_host = os.getenv('DOMAIN_HOST', 'localhost')
            print(f"{priority_indicator} • {service['name']}: {protocol}://{domain_host}:{service['port']}")
            
        
        print(f"\n{Colors.GREEN}🚀 创业星球多智能体系统已启动完成！{Colors.NC}")
        print(f"{Colors.WHITE}主要功能:{Colors.NC}")
        print(f"  • 智能体核心服务 - 提供AI对话和决策能力（集成创业引导智能体V2和评分智能体V2）")
        print(f"  • 工具服务 - 提供各种实用工具")
        print(f"  • 客户端服务 - 提供用户界面")
        print(f"  • RAG知识咨询 - 前端直接调用MiniMax-M1，无需后端RAG服务")
        
        print(f"\n{Colors.CYAN}💡 简化架构:{Colors.NC}")
        print(f"  • RAG服务已简化，前端直接调用MiniMax-M1 API")
        print(f"  • 政策知识库内容已内置到前端，启动更快速")
        print(f"\n{Colors.YELLOW}按 Ctrl+C 停止所有服务{Colors.NC}\n")
    
    def stop_all_services(self):
        """停止所有服务"""
        self.logger.info("正在停止所有服务...")
        
        for service_name, process in self.processes.items():
            try:
                self.logger.info(f"停止 {self.services[service_name]['name']}...")
                process.terminate()
                
                # 等待进程结束
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    self.logger.warning(f"强制终止 {service_name}")
                    process.kill()
                    process.wait()
                
            except Exception as e:
                self.logger.error(f"停止 {service_name} 失败: {e}")
        
        self.processes.clear()
        self.logger.success("所有服务已停止")
    
    def run(self, python_only: bool = False, services: Optional[List[str]] = None):
        """运行服务管理器"""
        # 确定要启动的服务
        if services:
            service_names = [s for s in services if s in self.services]
        elif python_only:
            # python_only模式下启动所有Python服务（现在全部都是Python服务）
            service_names = list(self.services.keys())
        else:
            service_names = list(self.services.keys())
        
        # 显示启动计划
        self.logger.info(f"计划启动 {len(service_names)} 个服务")
        for service_name in service_names:
            priority = self.services[service_name].get('priority', 999)
            self.logger.info(f"  - {service_name} (优先级: {priority})")
        
        # 检查环境
        if not self.check_environment():
            sys.exit(1)
        
        # 检查依赖
        service_types = [self.services[name]['type'] for name in service_names]
        if not self.check_dependencies(service_types):
            sys.exit(1)
        
        # 设置信号处理
        def signal_handler(signum, frame):
            self.stop_all_services()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # 启动服务
        if self.start_all_services(service_names):
            try:
                # 保持运行
                while True:
                    time.sleep(1)
                    # 检查进程是否还在运行
                    for service_name in list(self.processes.keys()):
                        process = self.processes[service_name]
                        if process.poll() is not None:
                            self.logger.error(f"{self.services[service_name]['name']} 意外退出")
                            del self.processes[service_name]
            except KeyboardInterrupt:
                pass
        else:
            sys.exit(1)

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='创业星球多智能体系统后端启动器 - 全Python版本')
    parser.add_argument('--python-only', action='store_true', 
                       help='启动所有Python服务（默认行为，因为现在全部都是Python服务）')
    parser.add_argument('--services', nargs='+', 
                       choices=['joyagent-core', 'genie-tool', 'genie-client'],
                       help='指定要启动的服务（RAG服务已简化为前端直接调用）')
    
    args = parser.parse_args()
    
    manager = ServiceManager()
    manager.run(python_only=args.python_only, services=args.services)

if __name__ == '__main__':
    main()