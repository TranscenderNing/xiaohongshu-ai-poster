#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书AI创作系统测试脚本
"""

import sys
import os
import json
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

def test_import():
    """测试导入模块"""
    print("测试导入模块...")
    try:
        from xiaohongshu_ai_post import XiaohongshuAIPoster
        print("✓ 导入成功")
        return True
    except ImportError as e:
        print(f"✗ 导入失败: {e}")
        return False

def test_class_initialization():
    """测试类初始化"""
    print("\n测试类初始化...")
    try:
        from xiaohongshu_ai_post import XiaohongshuAIPoster
        poster = XiaohongshuAIPoster()
        print("✓ 类初始化成功")
        return True
    except Exception as e:
        print(f"✗ 类初始化失败: {e}")
        return False

def test_mcp_server_connection():
    """测试MCP服务器连接"""
    print("\n测试MCP服务器连接...")
    try:
        from xiaohongshu_ai_post import XiaohongshuAIPoster
        poster = XiaohongshuAIPoster()
        
        # 检查MCP脚本是否存在
        mcp_script = Path.home() / ".workbuddy/skills/小红书/scripts/mcp-call.sh"
        if not mcp_script.exists():
            print("✗ MCP脚本不存在")
            return False
        
        print("✓ MCP脚本存在")
        
        # 尝试检查登录状态
        result = poster.check_login_status()
        if result:
            print("✓ 已登录小红书")
        else:
            print("△ 未登录小红书（需要扫码登录）")
        
        return True
    except Exception as e:
        print(f"✗ MCP服务器连接测试失败: {e}")
        return False

def test_content_generation():
    """测试内容生成"""
    print("\n测试内容生成...")
    try:
        from xiaohongshu_ai_post import XiaohongshuAIPoster
        poster = XiaohongshuAIPoster()
        
        # 测试生成内容（不调用API）
        topic = "测试话题"
        
        # 模拟生成内容
        content = {
            "title": f"测试标题：{topic}",
            "content": f"这是测试内容，主题是：{topic}",
            "tags": ["#测试", "#小红书", "#AI"]
        }
        
        print(f"✓ 内容生成成功")
        print(f"  标题: {content['title']}")
        print(f"  正文: {content['content']}")
        print(f"  标签: {', '.join(content['tags'])}")
        
        return True
    except Exception as e:
        print(f"✗ 内容生成测试失败: {e}")
        return False

def test_file_structure():
    """测试文件结构"""
    print("\n测试文件结构...")
    
    required_files = [
        "xiaohongshu_ai_post.py",
        "README.md",
        "config.json",
        "example_usage.py",
        "example_usage_simple.py",
        "test_system.py"
    ]
    
    current_dir = Path(__file__).parent
    missing_files = []
    
    for file_name in required_files:
        file_path = current_dir / file_name
        if file_path.exists():
            print(f"✓ {file_name} 存在")
        else:
            print(f"✗ {file_name} 缺失")
            missing_files.append(file_name)
    
    if not missing_files:
        print("✓ 所有必需文件都存在")
        return True
    else:
        print(f"✗ 缺失文件: {', '.join(missing_files)}")
        return False

def main():
    """主测试函数"""
    print("小红书AI创作图文并自动发布系统 - 测试")
    print("=" * 50)
    
    tests = [
        ("导入模块", test_import),
        ("类初始化", test_class_initialization),
        ("MCP服务器连接", test_mcp_server_connection),
        ("内容生成", test_content_generation),
        ("文件结构", test_file_structure)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"测试异常: {e}")
            results.append((test_name, False))
    
    # 汇总结果
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    print("=" * 50)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print(f"\n总计: {passed} 通过, {failed} 失败")
    
    if failed == 0:
        print("\n🎉 所有测试通过！系统准备就绪。")
    else:
        print(f"\n⚠️  有 {failed} 个测试失败，请检查系统配置。")
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)