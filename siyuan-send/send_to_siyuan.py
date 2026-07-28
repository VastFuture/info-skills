#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
思源笔记发送工具
支持发送网址内容到思源笔记
"""

import requests
import json
import sys
from datetime import datetime
from pathlib import Path

# 读取配置
config_path = Path(__file__).parent / "config.json"
with open(config_path, "r", encoding="utf-8") as f:
    config = json.load(f)

SERVER_URL = config["serverUrl"]
TOKEN = config["token"]
DEFAULT_NOTEBOOK = config["defaultNotebook"]
DEFAULT_PATH = config.get("defaultPath", "")
DEFAULT_TAGS = config.get("defaultTags", "")
TIMEOUT = config.get("timeout", 30000)


def create_doc(markdown: str, path: str = "") -> dict:
    """创建文档"""
    url = f"{SERVER_URL}/api/filetree/createDocWithMd"
    headers = {
        "Authorization": f"Token {TOKEN}",
        "Content-Type": "application/json; charset=UTF-8"
    }

    data = {
        "notebook": DEFAULT_NOTEBOOK,
        "path": path or DEFAULT_PATH,
        "markdown": markdown,
        "withMath": False
    }

    response = requests.post(url, headers=headers, json=data, timeout=TIMEOUT/1000)
    return response.json()


def main():
    # 网页内容
    url = "https://www.jvyan.cn/news/detail/2617"
    title = "CC Switch v3.10.3 协议转换实现 Claude Code API 成本降低 70%+"

    # 构建笔记内容
    markdown = f"""# {title}

**原始链接**: {url}
**获取时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 内容大纲

### 一、核心突破
- **版本更新**：CC Switch v3.10.3
- **核心功能**：OpenAI chat -> Anthropic messages 格式转换
- **价值**：绕过昂贵的 Anthropic 官方接口，支持第三方 API

### 二、工作原理
**协议转换逻辑**：
1. Claude Code 使用 Anthropic Messages 协议
2. CC Switch 内置"本地代理"模块
3. 实时将请求翻译为 OpenAI 格式
4. 转发至用户指定的供应商

**操作方式**：
- 在面板中选择"OpenAI chat"供应商格式
- 开启本地代理开关
- CC Switch 在本地建立监听并自动转换协议

### 三、支持的 API 供应商

#### 1. NVIDIA 免费 API
- **预设模版**：点击"Nvidia"即可配置
- **优势**：官方免费额度
- **成本降低**：综合成本可降低 70% 以上

#### 2. 国产模型
实测支持以下模型：
- Kimi 2.5
- MiniMax M2.1
- GLM-4.7

### 四、技术架构

#### 架构升级（v3.8.0+）
- **SQLite + JSON 双层架构**
- 更稳定的 MCP 服务器和 Skills 管理

#### 核心特性

**1. MCP 统一管家**
- 支持 stdio 传输
- 支持 SSE (Server-Sent Events) 传输
- 三端同步：Claude、Codex、Gemini

**2. Skills 自动化**
- GitHub 仓库一键扫描
- 一键安装社区优秀 Skills
- 简化环境配置路径

**3. 性能优势**
- 基于 Tauri 2.8 + Rust 开发
- 静默内存占用：个位数 MB
- 相比 Electron 应用内存占用极低

### 五、应用场景
- **目标用户**：高频使用终端编程的开发者
- **痛点解决**：API 消耗成本敏感
- **核心价值**："API 调度主权"
- **理念**：把被大厂协议锁死的编程工具交还给开发者

### 六、技术栈
- **前端框架**：Tauri 2.8
- **后端语言**：Rust
- **架构特点**：跨平台桌面应用

### 七、参考资料
- 项目地址：https://github.com/farion1231/cc-switch

---

*本笔记由 AI 自动生成，基于网页内容整理*
"""

    # 发送到思源笔记
    print(f"正在发送笔记到思源...")
    print(f"服务器: {SERVER_URL}")
    print(f"笔记本: {DEFAULT_NOTEBOOK}")

    result = create_doc(markdown, f"{DEFAULT_PATH}/{title}" if DEFAULT_PATH else title)

    if result.get("code") == 0:
        print(f"\n✅ 笔记创建成功！")
        print(f"文档 ID: {result.get('data', {}).get('id')}")
    else:
        print(f"\n❌ 创建失败: {result}")


if __name__ == "__main__":
    main()
