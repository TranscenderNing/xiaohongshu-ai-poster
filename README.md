# 小红书AI创作图文并自动发布系统

一个基于AI的小红书内容创作和自动发布系统，可以自动生成吸引人的图文内容并发布到小红书平台。

## 功能特点

- **AI内容创作**：使用GPT模型生成小红书风格的标题、正文和标签
- **图片生成**：集成多模态内容生成技能，自动生成配图
- **自动发布**：通过小红书MCP服务自动发布内容
- **批量管理**：支持批量创建和发布多个帖子
- **定时发布**：支持定时发布功能

## 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    用户输入主题/关键词                     │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────┐
│               AI内容生成模块                              │
│  • 标题生成（≤20字，吸引眼球）                           │
│  • 正文生成（≤1000字，小红书风格）                       │
│  • 标签生成（5-10个相关标签）                            │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────┐
│               图片生成模块                                │
│  • 调用多模态内容生成技能                                │
│  • 生成符合主题的配图                                    │
│  • 支持多种图片风格                                      │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────┐
│               发布模块                                    │
│  • 检查登录状态                                          │
│  • 调用小红书MCP服务                                     │
│  • 自动发布图文内容                                      │
└─────────────────────────────────────────────────────────┘
```

## 安装和配置

### 前置条件

1. **Python 3.7+**
2. **小红书MCP服务**：需要安装并启动小红书MCP服务
3. **OpenAI API密钥**：用于AI内容生成（可选）
4. **多模态内容生成技能**：用于图片生成（可选）

### 安装步骤

1. **克隆或下载脚本**
   ```bash
   # 将脚本保存到您的工作目录
   cp xiaohongshu_ai_post.py /your/workspace/
   ```

2. **安装依赖**
   ```bash
   pip install requests
   ```

3. **配置环境变量**
   ```bash
   # 设置OpenAI API密钥（可选）
   export OPENAI_API_KEY="your-api-key"
   
   # 设置MCP服务地址（默认http://localhost:18060/mcp）
   export MCP_URL="http://localhost:18060/mcp"
   ```

4. **启动小红书MCP服务**
   ```bash
   cd ~/.workbuddy/skills/小红书/scripts
   ./start-mcp.sh
   ```

5. **登录小红书**
   ```bash
   # 获取登录二维码
   ./mcp-call.sh get_login_qrcode
   
   # 使用小红书App扫描二维码登录
   ```

## 使用方法

### 基本用法

```bash
# 为指定主题创建并发布小红书帖子
python3 xiaohongshu_ai_post.py "美食探店"

# 模拟运行（不实际发布）
python3 xiaohongshu_ai_post.py "美食探店" --dry-run

# 指定图片
python3 xiaohongshu_ai_post.py "美食探店" --images img1.jpg img2.jpg

# 指定API密钥
python3 xiaohongshu_ai_post.py "美食探店" --api-key "your-api-key"
```

### 高级用法

1. **批量发布**
   ```bash
   # 创建批量发布脚本
   cat > batch_post.sh << 'EOF'
   #!/bin/bash
   topics=("美食探店" "旅行攻略" "穿搭分享" "美妆教程")
   for topic in "${topics[@]}"; do
       python3 xiaohongshu_ai_post.py "$topic"
       sleep 60  # 间隔1分钟，避免频繁发布
   done
   EOF
   
   chmod +x batch_post.sh
   ./batch_post.sh
   ```

2. **定时发布**
   ```bash
   # 使用cron定时发布
   crontab -e
   # 添加以下行（每天上午10点发布）
   0 10 * * * /path/to/python3 /path/to/xiaohongshu_ai_post.py "每日推荐"
   ```

## 配置文件

创建 `config.json` 文件来自定义系统行为：

```json
{
  "openai_api_key": "your-api-key",
  "mcp_url": "http://localhost:18060/mcp",
  "default_images_count": 3,
  "max_title_length": 20,
  "max_content_length": 1000,
  "max_tags_count": 10,
  "post_interval_seconds": 60,
  "image_style": "realistic",
  "content_style": "casual"
}
```

## 故障排除

### 常见问题

1. **MCP服务器未运行**
   ```
   错误：MCP服务器未运行，请先启动MCP服务
   解决方案：运行 ~/.workbuddy/skills/小红书/scripts/start-mcp.sh
   ```

2. **未登录小红书**
   ```
   错误：未登录小红书
   解决方案：运行 ./mcp-call.sh get_login_qrcode 获取二维码并登录
   ```

3. **OpenAI API密钥无效**
   ```
   错误：AI生成文本失败
   解决方案：检查API密钥是否正确，或设置环境变量 OPENAI_API_KEY
   ```

4. **图片生成失败**
   ```
   错误：图片生成功能需要集成多模态内容生成技能
   解决方案：确保已安装多模态内容生成技能，或使用 --images 参数指定图片
   ```

### 日志查看

```bash
# 查看MCP服务日志
tail -f ~/.workbuddy/skills/小红书/scripts/mcp.log

# 查看脚本输出
python3 xiaohongshu_ai_post.py "主题" 2>&1 | tee output.log
```

## 技术细节

### API接口

1. **小红书MCP服务**
   - 端点：`http://localhost:18060/mcp`
   - 协议：JSON-RPC 2.0
   - 主要工具：
     - `publish_content`：发布图文内容
     - `check_login_status`：检查登录状态
     - `get_login_qrcode`：获取登录二维码

2. **OpenAI API**
   - 端点：`https://api.openai.com/v1/chat/completions`
   - 模型：`gpt-3.5-turbo`
   - 用途：生成小红书风格的内容

### 数据流

1. 用户输入主题
2. AI生成标题、正文、标签
3. AI生成配图（可选）
4. 调用小红书MCP服务发布内容
5. 返回发布结果

## 扩展开发

### 添加新的内容风格

在 `generate_xiaohongshu_content` 方法中修改提示词：

```python
def generate_xiaohongshu_content(self, topic: str, style: str = "casual") -> Dict[str, Any]:
    if style == "professional":
        prompt = f"""
        请为以下主题创作一篇专业的小红书图文笔记：
        主题：{topic}
        
        要求：
        - 标题要专业、权威
        - 正文要详细、有深度
        - 标签要涵盖专业领域
        """
    # ... 其他风格
```

### 集成其他图片生成服务

修改 `generate_image_with_ai` 方法：

```python
def generate_image_with_ai(self, prompt: str, service: str = "dalle") -> Optional[str]:
    if service == "dalle":
        # 调用DALL-E API
        pass
    elif service == "stable_diffusion":
        # 调用Stable Diffusion API
        pass
    elif service == "midjourney":
        # 调用Midjourney API
        pass
```

## 注意事项

1. **遵守平台规则**：确保发布的内容符合小红书平台规则
2. **避免频繁发布**：建议每次发布间隔至少1分钟
3. **内容质量**：AI生成的内容可能需要人工审核和调整
4. **图片版权**：确保生成的图片不侵犯他人版权
5. **账号安全**：不要在多个设备上同时登录同一账号

## 更新日志

### v1.0.0 (2026-05-28)
- 初始版本发布
- 支持AI生成小红书内容
- 集成小红书MCP服务
- 支持基本发布功能

## 许可证

MIT License

## 联系方式

如有问题或建议，请通过GitHub Issues联系。