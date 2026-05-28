#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书AI创作系统使用示例
"""

import sys
import os

# 简单的编码处理
def print_utf8(text):
    """打印UTF-8文本"""
    try:
        print(text)
    except UnicodeEncodeError:
        # 如果编码失败，使用ASCII编码
        print(text.encode('ascii', 'replace').decode('ascii'))

def main():
    """主函数"""
    print_utf8("小红书AI创作图文并自动发布系统 - 使用示例")
    print_utf8("=" * 50)
    
    print_utf8("\n=== 基本使用示例 ===")
    print_utf8("1. 创建发布器:")
    print_utf8("   from xiaohongshu_ai_post import XiaohongshuAIPoster")
    print_utf8("   poster = XiaohongshuAIPoster()")
    
    print_utf8("\n2. 生成内容:")
    print_utf8("   content = poster.generate_xiaohongshu_content('周末咖啡店探店')")
    print_utf8("   print(content['title'])")
    print_utf8("   print(content['content'])")
    print_utf8("   print(content['tags'])")
    
    print_utf8("\n3. 发布到小红书:")
    print_utf8("   poster.create_post('周末咖啡店探店')")
    
    print_utf8("\n=== 命令行使用 ===")
    print_utf8("python3 xiaohongshu_ai_post.py '美食探店'")
    print_utf8("python3 xiaohongshu_ai_post.py '旅行攻略' --images img1.jpg img2.jpg")
    print_utf8("python3 xiaohongshu_ai_post.py '穿搭分享' --dry-run")
    
    print_utf8("\n=== 配置说明 ===")
    print_utf8("1. 设置环境变量:")
    print_utf8("   export OPENAI_API_KEY='your-api-key'")
    print_utf8("   export MCP_URL='http://localhost:18060/mcp'")
    
    print_utf8("\n2. 启动MCP服务:")
    print_utf8("   cd ~/.workbuddy/skills/小红书/scripts")
    print_utf8("   ./start-mcp.sh")
    
    print_utf8("\n3. 登录小红书:")
    print_utf8("   ./mcp-call.sh get_login_qrcode")
    print_utf8("   # 使用小红书App扫描二维码登录")
    
    print_utf8("\n" + "=" * 50)
    print_utf8("更多使用方法请参考 README.md")

if __name__ == "__main__":
    main()