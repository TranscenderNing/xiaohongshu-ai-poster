#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书AI创作图文并自动发布系统
功能：
1. 接收用户输入的主题/关键词
2. 使用AI生成小红书风格的标题、正文和标签
3. 使用AI生成配图
4. 自动发布到小红书
"""

import argparse
import json
import subprocess
import os
import sys
import time
from pathlib import Path
import requests
import base64
from typing import Optional, Dict, List, Any

# 设置标准输出编码为UTF-8
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 小红书技能脚本路径
XIAOHONGSHU_SCRIPTS = Path.home() / ".workbuddy/skills/小红书/scripts"
MCP_CALL_SCRIPT = XIAOHONGSHU_SCRIPTS / "mcp-call.sh"

# 多模态内容生成技能脚本路径（需要从WorkBuddy获取）
MULTIMODAL_SCRIPTS = None  # 将在运行时设置

class XiaohongshuAIPoster:
    def __init__(self, openai_api_key: Optional[str] = None):
        self.openai_api_key = openai_api_key or os.environ.get("OPENAI_API_KEY")
        self.mcp_url = os.environ.get("MCP_URL", "http://localhost:18060/mcp")
        
    def check_mcp_server(self) -> bool:
        """检查MCP服务器是否运行"""
        try:
            result = subprocess.run(
                [str(MCP_CALL_SCRIPT), "check_login_status"],
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode == 0
        except Exception as e:
            print(f"检查MCP服务器失败: {e}")
            return False
    
    def check_login_status(self) -> bool:
        """检查小红书登录状态"""
        try:
            result = subprocess.run(
                [str(MCP_CALL_SCRIPT), "check_login_status"],
                capture_output=True,
                text=True,
                timeout=10
            )
            # 检查输出是否包含登录成功信息
            output = result.stdout + result.stderr
            return "已登录" in output or "logged in" in output.lower()
        except Exception as e:
            print(f"检查登录状态失败: {e}")
            return False
    
    def get_login_qrcode(self) -> Optional[str]:
        """获取登录二维码"""
        try:
            result = subprocess.run(
                [str(MCP_CALL_SCRIPT), "get_login_qrcode"],
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                # 解析JSON响应
                response = json.loads(result.stdout)
                if "result" in response and "content" in response["result"]:
                    for content in response["result"]["content"]:
                        if content.get("type") == "image":
                            # 返回Base64图片数据
                            return content.get("data")
            return None
        except Exception as e:
            print(f"获取登录二维码失败: {e}")
            return None
    
    def generate_text_with_ai(self, prompt: str) -> str:
        """使用AI生成文本"""
        if not self.openai_api_key:
            raise ValueError("未设置OpenAI API密钥")
        
        headers = {
            "Authorization": f"Bearer {self.openai_api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": "你是一个小红书内容创作专家，擅长创作吸引人的标题、正文和标签。"},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 1000,
            "temperature": 0.7
        }
        
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except Exception as e:
            raise Exception(f"AI生成文本失败: {e}")
    
    def generate_xiaohongshu_content(self, topic: str) -> Dict[str, Any]:
        """生成小红书风格的内容"""
        prompt = f"""
        请为以下主题创作一篇小红书图文笔记：
        主题：{topic}
        
        请按照以下格式输出：
        1. 标题（不超过20字，吸引眼球，包含emoji）
        2. 正文（不超过1000字，分段落，使用小红书风格的语言）
        3. 标签（5-10个相关标签，以#开头）
        
        要求：
        - 标题要吸引人，适合小红书平台
        - 正文要生动有趣，适合年轻女性读者
        - 标签要覆盖主题的各个方面
        """
        
        ai_response = self.generate_text_with_ai(prompt)
        
        # 解析AI响应
        lines = ai_response.strip().split('\n')
        title = ""
        content_lines = []
        tags = []
        
        current_section = None
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            if line.startswith("1.") or "标题" in line:
                current_section = "title"
                # 提取标题内容
                if ":" in line:
                    title = line.split(":", 1)[1].strip()
                elif "：" in line:
                    title = line.split("：", 1)[1].strip()
                else:
                    title = line[2:].strip()
            elif line.startswith("2.") or "正文" in line:
                current_section = "content"
            elif line.startswith("3.") or "标签" in line:
                current_section = "tags"
            else:
                if current_section == "title" and not title:
                    title = line
                elif current_section == "content":
                    content_lines.append(line)
                elif current_section == "tags":
                    # 提取标签
                    if line.startswith("#"):
                        tags.extend([tag.strip() for tag in line.split("#") if tag.strip()])
                    else:
                        tags.extend([f"#{tag.strip()}" for tag in line.split() if tag.strip()])
        
        # 清理标签
        tags = [tag for tag in tags if tag.startswith("#") and len(tag) > 1]
        
        return {
            "title": title[:20],  # 确保标题不超过20字
            "content": "\n".join(content_lines)[:1000],  # 确保正文不超过1000字
            "tags": tags[:10]  # 最多10个标签
        }
    
    def generate_image_with_ai(self, prompt: str) -> Optional[str]:
        """使用AI生成图片"""
        # 这里需要调用多模态内容生成技能
        # 由于脚本路径问题，这里提供一个模拟实现
        # 实际使用时需要替换为真实的API调用
        
        print(f"正在生成图片: {prompt}")
        print("注意：图片生成功能需要集成多模态内容生成技能")
        
        # 返回一个示例图片路径（需要替换为真实实现）
        return None
    
    def post_to_xiaohongshu(self, title: str, content: str, images: List[str], tags: List[str]) -> bool:
        """发布到小红书"""
        # 构建发布参数
        publish_args = {
            "title": title,
            "content": content,
            "images": images,
            "tags": tags
        }
        
        try:
            result = subprocess.run(
                [str(MCP_CALL_SCRIPT), "publish_content", json.dumps(publish_args)],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                print("发布成功！")
                print(f"响应: {result.stdout}")
                return True
            else:
                print(f"发布失败: {result.stderr}")
                return False
        except Exception as e:
            print(f"发布过程出错: {e}")
            return False
    
    def create_post(self, topic: str, images: Optional[List[str]] = None) -> bool:
        """创建并发布小红书帖子"""
        print(f"开始为话题 '{topic}' 创建小红书帖子...")
        
        # 1. 检查MCP服务器
        if not self.check_mcp_server():
            print("错误：MCP服务器未运行，请先启动MCP服务")
            print("运行命令：cd ~/.workbuddy/skills/小红书/scripts && ./start-mcp.sh")
            return False
        
        # 2. 检查登录状态
        if not self.check_login_status():
            print("未登录小红书，正在获取登录二维码...")
            qr_code = self.get_login_qrcode()
            if qr_code:
                print("请使用小红书App扫描以下二维码登录：")
                # 这里可以显示二维码图片
                print("二维码已获取，请扫描登录")
                input("登录完成后按Enter继续...")
            else:
                print("获取登录二维码失败")
                return False
        
        # 3. 生成内容
        print("正在生成小红书内容...")
        try:
            content_data = self.generate_xiaohongshu_content(topic)
            print(f"标题: {content_data['title']}")
            print(f"正文: {content_data['content'][:100]}...")
            print(f"标签: {', '.join(content_data['tags'])}")
        except Exception as e:
            print(f"生成内容失败: {e}")
            return False
        
        # 4. 生成图片（如果需要）
        if not images:
            print("正在生成配图...")
            # 这里需要调用图片生成API
            # 暂时使用模拟图片
            images = []
            print("注意：图片生成功能需要集成多模态内容生成技能")
        
        # 5. 发布到小红书
        print("正在发布到小红书...")
        success = self.post_to_xiaohongshu(
            title=content_data['title'],
            content=content_data['content'],
            images=images,
            tags=content_data['tags']
        )
        
        if success:
            print("小红书帖子发布成功！")
        else:
            print("小红书帖子发布失败")
        
        return success

def main():
    parser = argparse.ArgumentParser(description="小红书AI创作图文并自动发布系统")
    parser.add_argument("topic", help="帖子主题或关键词")
    parser.add_argument("--images", nargs="+", help="图片路径列表（可选）")
    parser.add_argument("--api-key", help="OpenAI API密钥（可选，也可通过环境变量OPENAI_API_KEY设置）")
    parser.add_argument("--dry-run", action="store_true", help="模拟运行，不实际发布")
    
    args = parser.parse_args()
    
    # 创建发布器
    poster = XiaohongshuAIPoster(openai_api_key=args.api_key)
    
    if args.dry_run:
        print("模拟运行模式...")
        print(f"主题: {args.topic}")
        print("内容生成和发布功能将在实际运行时启用")
        return
    
    # 执行发布
    success = poster.create_post(args.topic, args.images)
    
    if success:
        print("\n✅ 任务完成！")
    else:
        print("\n❌ 任务失败")
        sys.exit(1)

if __name__ == "__main__":
    main()