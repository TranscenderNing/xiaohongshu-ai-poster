#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书AI创作系统 - Web API服务
提供RESTful接口供前端调用
"""

import json
import subprocess
import os
import sys
import time
import base64
from pathlib import Path
from typing import Optional, Dict, List, Any

from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS

# 设置编码
if sys.platform == 'win32':
    os.system('chcp 65001 >nul 2>&1')

# 小红书技能脚本路径
XIAOHONGSHU_SCRIPTS = Path.home() / ".workbuddy/skills/小红书/scripts"
MCP_CALL_SCRIPT = XIAOHONGSHU_SCRIPTS / "mcp-call.sh"
START_MCP_SCRIPT = XIAOHONGSHU_SCRIPTS / "start-mcp.sh"
STOP_MCP_SCRIPT = XIAOHONGSHU_SCRIPTS / "stop-mcp.sh"

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# 存储生成的内容历史
content_history = []


class XiaohongshuService:
    """小红书服务类"""
    
    def __init__(self):
        self.openai_api_key = os.environ.get("OPENAI_API_KEY", "")
        self.mcp_url = os.environ.get("MCP_URL", "http://localhost:18060/mcp")
    
    def check_mcp_server(self) -> Dict[str, Any]:
        """检查MCP服务器状态"""
        try:
            result = subprocess.run(
                [str(MCP_CALL_SCRIPT), "check_login_status"],
                capture_output=True,
                text=True,
                timeout=10
            )
            output = result.stdout + result.stderr
            
            # 判断是否已登录
            logged_in = "已登录" in output or "logged in" in output.lower()
            
            return {
                "success": True,
                "running": True,
                "logged_in": logged_in,
                "message": "已连接" if result.returncode == 0 else "连接异常",
                "raw_output": output[:500]
            }
        except FileNotFoundError:
            return {
                "success": False,
                "running": False,
                "logged_in": False,
                "message": "MCP脚本未找到，请确认小红书技能已安装"
            }
        except Exception as e:
            return {
                "success": False,
                "running": False,
                "logged_in": False,
                "message": f"MCP服务器未运行: {str(e)}"
            }
    
    def get_login_qrcode(self) -> Dict[str, Any]:
        """获取登录二维码"""
        try:
            result = subprocess.run(
                [str(MCP_CALL_SCRIPT), "get_login_qrcode"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                response = json.loads(result.stdout)
                if "result" in response and "content" in response["result"]:
                    for content in response["result"]["content"]:
                        if content.get("type") == "image":
                            return {
                                "success": True,
                                "qrcode_data": content.get("data"),
                                "message": "获取二维码成功"
                            }
            
            return {"success": False, "message": "解析二维码失败"}
        except Exception as e:
            return {"success": False, "message": f"获取二维码失败: {str(e)}"}
    
    def generate_content(self, topic: str, style: str = "casual") -> Dict[str, Any]:
        """使用AI生成小红书内容（模拟版本，不依赖OpenAI API）"""
        # 如果有OpenAI API，调用真实API；否则使用模板生成
        if self.openai_api_key:
            return self._generate_with_openai(topic, style)
        else:
            return self._generate_with_template(topic, style)
    
    def _generate_with_template(self, topic: str, style: str) -> Dict[str, Any]:
        """基于模板生成内容"""
        
        # 标题模板库
        title_templates = [
            f"🔥{topic}｜真的绝了！",
            f"✨{topic}｜后悔没早点知道！",
            f"💡{topic}｜亲测有效！",
            f"🌟{topic}｜强烈推荐！",
            f"🎯{topic}｜干货满满！"
        ]
        
        # 正文模板
        content_templates = {
            "casual": f"""姐妹们！今天要给大家分享一个关于「{topic}」的宝藏内容！💕

我最近深入研究了这个话题，发现真的太有用了！

✅ 第一点：选择适合自己的方向
✅ 第二点：坚持是关键
✅ 第三点：多尝试多总结

说实话，一开始我也是抱着试试看的心态，没想到效果这么好！

现在我把这些经验整理出来分享给你们，希望对大家有帮助～

有问题可以在评论区问我哦！""",
            "professional": f"""【{topic}深度解析】

本文将从专业角度全面分析{topic}的核心要点：

📌 背景与现状
当前{topic}领域正在快速发展，了解其底层逻辑至关重要。

📌 核心方法论
1. 明确目标：确定你的核心需求
2. 系统执行：建立可落地的行动方案
3. 持续优化：根据反馈不断迭代

📌 实践建议
建议从简单场景开始实践，逐步扩展到复杂应用。

📌 总结
掌握{topic}需要理论与实践相结合。""",
            "emotional": f"""家人们谁懂啊！！😭😭😭

关于{topic}这件事，我真的有太多话想说了！！

之前一直踩坑...直到最近终于找到了正确的方法！！

说真的，如果早点知道这些，能少走多少弯路啊！！！

👉 重点来了：
1. 一定要先做功课再下手
2. 多看看别人的经验分享
3. 不要盲目跟风

真心希望我的分享能帮到你们！！❤️"""
        }
        
        # 标签生成
        base_tags = ["#" + topic, "#小红书", "#分享"]
        extra_tags_map = {
            "casual": ["#好物推荐", "#种草", "#日常"],
            "professional": ["#干货", "#知识分享", "#学习笔记"],
            "emotional": ["#真实体验", "#避坑指南", "#心得体会"]
        }
        
        import random
        
        title = random.choice(title_templates)
        content = content_templates.get(style, content_templates["casual"])
        tags = base_tags + extra_tags_map.get(style, extra_tags_map["casual"])
        
        return {
            "title": title[:20],
            "content": content[:1000],
            "tags": tags[:10],
            "method": "template"
        }
    
    def _generate_with_openai(self, topic: str, style: str) -> Dict[str, Any]:
        """使用OpenAI API生成内容"""
        import requests
        
        style_guide = {
            "casual": "轻松活泼、像闺蜜聊天一样",
            "professional": "专业权威、深度分析",
            "emotional": "情感充沛、真诚分享"
        }
        
        prompt = f"""请为以下主题创作一篇小红书图文笔记：
主题：{topic}
风格：{style_guide.get(style, "轻松活泼")}

请严格按照以下JSON格式输出，不要输出任何其他内容：
{{"title":"标题(≤20字，吸引眼球，包含emoji)","content":"正文(≤1000字，分段落)","tags":["标签1","标签2","标签3"]}}

要求：
- 标题要吸引人，适合小红书平台
- 正文生动有趣，适合年轻读者
- 5-10个相关标签，以#开头"""

        headers = {
            "Authorization": f"Bearer {self.openai_api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": "你是小红书内容创作专家，只输出JSON格式结果。"},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 1500,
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
            ai_text = result["choices"][0]["message"]["content"].strip()

            # 尝试解析JSON
            # 清理可能的markdown代码块标记
            if ai_text.startswith("```"):
                lines = ai_text.split("\n")
                ai_text = "\n".join(lines[1:-1] if ai_text.endswith("```") else lines[1:])
            
            content_data = json.loads(ai_text)
            content_data["method"] = "openai"
            return content_data

        except json.JSONDecodeError:
            # JSON解析失败，回退到模板
            return self._generate_with_template(topic, style)
        except Exception as e:
            raise Exception(f"AI生成失败: {e}")
    
    def publish_post(self, title: str, content: str, images: List[str], tags: List[str]) -> Dict[str, Any]:
        """发布到小红书"""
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

            output = result.stdout + result.stderr
            if result.returncode == 0:
                return {
                    "success": True,
                    "message": "发布成功！",
                    "output": output[:500]
                }
            else:
                return {
                    "success": False,
                    "message": "发布失败",
                    "error": output[:500]
                }
        except Exception as e:
            return {
                "success": False,
                "message": f"发布过程出错: {str(e)}"
            }


# 创建服务实例
service = XiaohongshuService()


# ==================== 页面路由 ====================

@app.route('/')
def index():
    """主页 - 返回前端界面"""
    return render_template('index.html')


@app.route('/api/status', methods=['GET'])
def api_status():
    """API: 检查MCP服务器和登录状态"""
    return jsonify(service.check_mcp_server())


@app.route('/api/login/qrcode', methods=['GET'])
def api_login_qrcode():
    """API: 获取登录二维码"""
    return jsonify(service.get_login_qrcode())


@app.route('/api/content/generate', methods=['POST'])
def api_generate_content():
    """API: 生成小红书内容"""
    data = request.get_json() or {}
    topic = data.get('topic', '').strip()
    style = data.get('style', 'casual')

    if not topic:
        return jsonify({"success": False, "message": "请输入主题或关键词"})

    try:
        result = service.generate_content(topic, style)

        # 保存到历史记录
        history_entry = {
            "id": int(time.time()),
            "topic": topic,
            "style": style,
            "result": result,
            "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        content_history.insert(0, history_entry)
        if len(content_history) > 50:
            content_history.pop()

        result["history_id"] = history_entry["id"]
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/publish', methods=['POST'])
def api_publish():
    """API: 发布到小红书"""
    data = request.get_json() or {}
    title = data.get('title', '').strip()
    content = data.get('content', '').strip()
    images = data.get('images', [])
    tags = data.get('tags', [])

    if not title:
        return jsonify({"success": False, "message": "请输入标题"})
    if not content:
        return jsonify({"success": False, "message": "请输入正文"})

    try:
        result = service.publish_post(title, content, images, tags)
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/history', methods=['GET'])
def api_history():
    """API: 获取历史记录"""
    limit = request.args.get('limit', 20, type=int)
    return jsonify({
        "success": True,
        "data": content_history[:limit],
        "total": len(content_history)
    })


@app.route('/api/history/<int:item_id>', methods=['DELETE'])
def api_delete_history(item_id):
    """API: 删除历史记录"""
    global content_history
    content_history = [h for h in content_history if h.get('id') != item_id]
    return jsonify({"success": True, "message": "删除成功"})


@app.route('/api/config', methods=['GET'])
def api_get_config():
    """API: 获取配置"""
    return jsonify({
        "has_openai_key": bool(service.openai_api_key),
        "mcp_url": service.mcp_url
    })


@app.route('/api/config', methods=['PUT'])
def api_update_config():
    """API: 更新配置"""
    data = request.get_json() or {}
    if 'openai_api_key' in data and data['openai_api_key']:
        service.openai_api_key = data['openai_api_key']
        os.environ['OPENAI_API_KEY'] = data['openai_api_key']
    if 'mcp_url' in data:
        service.mcp_url = data['mcp_url']
        os.environ['MCP_URL'] = data['mcp_url']
    return jsonify({"success": True, "message": "配置已更新"})


if __name__ == '__main__':
    print("=" * 50)
    print("  🧡 小红书AI创作系统 Web版")
    print("=" * 50)
    print(f"  访问地址: http://localhost:5800")
    print(f"  MCP脚本: {MCP_CALL_SCRIPT}")
    print(f"  OpenAI: {'已配置' if service.openai_api_key else '未配置'}")
    print("=" * 50)

    app.run(host='0.0.0.0', port=5800, debug=True)
