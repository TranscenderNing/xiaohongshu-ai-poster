#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书AI创作系统使用示例
"""

import sys
import io
import os

# 设置控制台编码
if sys.platform.startswith('win'):
    os.system('chcp 65001')
else:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from xiaohongshu_ai_post import XiaohongshuAIPoster

def example_basic_usage():
    """基本使用示例"""
    print("=== 基本使用示例 ===")
    
    # 创建发布器
    poster = XiaohongshuAIPoster()
    
    # 生成内容（不发布）
    topic = "周末咖啡店探店"
    print(f"为话题 '{topic}' 生成内容...")
    
    try:
        content = poster.generate_xiaohongshu_content(topic)
        print(f"\n生成的标题: {content['title']}")
        print(f"\n生成的正文:\n{content['content']}")
        print(f"\n生成的标签: {', '.join(content['tags'])}")
    except Exception as e:
        print(f"生成内容失败: {e}")

def example_with_images():
    """带图片的使用示例"""
    print("\n=== 带图片的使用示例 ===")
    
    # 创建发布器
    poster = XiaohongshuAIPoster()
    
    # 模拟图片路径
    images = [
        "/path/to/image1.jpg",
        "/path/to/image2.jpg",
        "/path/to/image3.jpg"
    ]
    
    topic = "春季穿搭分享"
    print(f"为话题 '{topic}' 生成内容并准备图片...")
    
    # 注意：实际使用时需要确保图片存在
    print("注意：示例中使用了模拟图片路径")
    print("实际使用时请提供真实的图片路径")

def example_batch_processing():
    """批量处理示例"""
    print("\n=== 批量处理示例 ===")
    
    topics = [
        "美食探店",
        "旅行攻略", 
        "穿搭分享",
        "美妆教程",
        "家居装饰"
    ]
    
    print(f"准备批量处理 {len(topics)} 个话题:")
    for i, topic in enumerate(topics, 1):
        print(f"  {i}. {topic}")
    
    print("\n批量处理功能需要:")
    print("1. 确保MCP服务正在运行")
    print("2. 确保已登录小红书")
    print("3. 建议每次发布间隔1分钟以上")

def example_configuration():
    """配置示例"""
    print("\n=== 配置示例 ===")
    
    # 创建配置
    config = {
        "openai_api_key": "your-api-key-here",
        "mcp_url": "http://localhost:18060/mcp",
        "default_images_count": 3,
        "post_interval_seconds": 60
    }
    
    print("配置文件示例 (config.json):")
    import json
    print(json.dumps(config, indent=2, ensure_ascii=False))
    
    print("\n环境变量设置:")
    print("export OPENAI_API_KEY='your-api-key'")
    print("export MCP_URL='http://localhost:18060/mcp'")

def main():
    """主函数"""
    print("小红书AI创作图文并自动发布系统 - 使用示例")
    print("=" * 50)
    
    example_basic_usage()
    example_with_images()
    example_batch_processing()
    example_configuration()
    
    print("\n" + "=" * 50)
    print("更多使用方法请参考 README.md")

if __name__ == "__main__":
    main()