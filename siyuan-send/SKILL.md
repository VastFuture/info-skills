---

name: siyuan-send
description: 发送笔记到思源笔记服务器，支持本地文件、网址和对话内容三种输入方式

---

# SiYuan Send Skill

## 功能概述

本技能允许用户通过 `/siyuan-send` 命令将内容发送到思源笔记服务器，支持以下三种输入方式：

1. **本地 MD 文件**：读取并发送本地 markdown 文件
2. **网址 URL**：获取网页内容并整理成笔记
3. **对话内容**：汇总对话历史并发送

## 使用方式

### 1. 发送本地 MD 文件

```
/siyuan-send @study/可用模型列表.md
```

**说明**：

- 文件路径相对于项目根目录
- 支持绝对路径和相对路径
- 文件必须以 `.md` 结尾

### 2. 发送网址内容

```
/siyuan-send https://github.com/wordflowlab/pubcast
```

**说明**：

- 自动访问网址并获取网页内容
- 智能分析网页内容，提取关键信息
- **生成结构化的内容大纲**：

  - 识别标题层级（H1-H6）
  - 提取核心段落和关键信息
  - 整理成清晰的笔记结构
- **笔记标题使用一句全文总结**：标题应该简洁明了地概括内容的全部要点
- 整理成 Markdown 笔记并保存到思源笔记
- 包含原始 URL、标题和生成时间

**示例输出**：

```markdown
# 项目名称

**原始链接**: https://github.com/wordflowlab/pubcast
**获取时间**: 2026-02-04 10:30:00

---

## 内容大纲

### 一、项目简介
- 项目名称：wordflowlab/pubcast
- 描述：Build and deploy intelligent apps
- 主要功能：智能应用构建和部署

### 二、核心特性
1. 特性 A：描述
2. 特性 B：描述
3. 特性 C：描述

### 三、技术栈
- 主要语言：Python
- 框架：[相关框架]
- 其他依赖：[依赖列表]

### 四、使用方法
#### 安装步骤
‍```bash
pip install pubcast
‍```
#### 快速开始

1. 步骤一
2. 步骤二
3. 步骤三

### 五、项目热度

- ⭐ Stars：1.2k
- 🍴 Forks：200
- 📅 最近更新：[日期]

---

*本笔记由 AI 自动生成，包含网页内容大纲总结*
```



### 3. 发送对话内容

把这份研究整理成笔记
保存到思源笔记
/siyuan-send

**说明**：

- 自动识别触发短语
- 汇总对话历史
- 格式化为对话记录


## 配置要求

在 `C:\Users\FountainChan\.claude\skills\siyuan-send\config.json` 中配置：

```json
{
  "serverUrl": "http://127.0.0.1:6806",
  "token": "你的API Token",
  "defaultNotebook": "",
  "defaultPath": "",
  "defaultTags": "",
  "timeout": 30000
}
```

### 配置字段说明

| 字段 | 类型   | 必需 | 默认值                | 说明                               |
| ------ | -------- | ------ | ----------------------- | ------------------------------------ |
| `serverUrl`     | string | ✅   | http://127.0.0.1:6806 | 思源笔记服务器地址                 |
| `token`     | string | ✅   | 空                    | API Token（从思源设置获取）        |
| `defaultNotebook`     | string | ❌   | 空                    | 默认笔记本 ID（**必需配置才能发送成功**）                  |
| `defaultPath`     | string | ❌   | 空                    | 默认保存路径（相对于笔记本根目录） |
| `defaultTags`     | string | ❌   | 空                    | 默认标签（逗号分隔）               |
| `timeout`     | number | ❌   | 30000                 | 请求超时时间（毫秒）               |

### 如何获取笔记本 ID

**步骤 1：获取笔记本列表**

使用以下 API 调用获取所有笔记本：

```bash
curl -X POST {serverUrl}/api/filetree/searchDocs \
  -H "Authorization: Token {token}" \
  -H "Content-Type: application/json; charset=UTF-8" \
  -d '{"k":"","flashcard":false}'
```

**步骤 2：从返回结果中选择笔记本**

返回的数据格式：

```json
{
  "code": 0,
  "data": [
    {
      "box": "20230530002906-qflt6hw",
      "boxIcon": "",
      "hPath": "随笔杂记/",
      "path": "/"
    },
    {
      "box": "20230409023328-0ngv37w",
      "boxIcon": "",
      "hPath": "知识记录/",
      "path": "/"
    }
  ]
}
```

**说明**：

- `box`: 笔记本 ID（复制到 config.json 的 `defaultNotebook` 字段）
- `hPath`: 笔记本名称（人类可读）
- `path`: 固定为 `/`（表示笔记本根目录）

**步骤 3：配置到 config.json**

将选择的 `box` 值填入 `defaultNotebook` 字段。

**示例配置**：

```json
{
  "serverUrl": "http://127.0.0.1:6806",
  "token": "5jihv93rl73na2xf",
  "defaultNotebook": "20230530002906-qflt6hw",
  "defaultPath": "",
  "defaultTags": "",
  "timeout": 30000
}
```

**重要提示**：

- **必须配置** **`defaultNotebook`** **才能成功发送笔记**
- 如果不配置 `defaultNotebook`，笔记将无法创建
- `defaultPath` 可以留空，笔记将创建在笔记本根目录

### 如何获取 Token

1. 打开思源笔记
2. 进入 **设置** → **关于**
3. 找到 **API Token** 一栏
4. 点击生成或复制 Token
5. 将 Token 填入 config.json

### 编码处理注意事项（重要）

**问题**：在 Windows 环境下使用 curl 发送包含中文的笔记时，思源笔记中可能显示乱码。

**解决方案**：

#### 推荐方式：使用文件传递数据

1. 先将 JSON 数据写入 UTF-8 编码的文件：

```bash
cat > note.json << 'JSONEOF'
{
  "notebook": "20230530002906-qflt6hw",
  "path": "测试笔记",
  "markdown": "# 测试笔记\n\n这是中文内容测试",
  "withMath": false
}
JSONEOF
```

2. 使用 `--data-binary` 读取文件：

```bash
curl -X POST http://127.0.0.1:6806/api/filetree/createDocWithMd \
  -H "Authorization: Token {token}" \
  -H "Content-Type: application/json; charset=UTF-8" \
  --data-binary @note.json
```

#### 编程语言实现

**Python**（推荐）：

```python
import requests

url = "{serverUrl}/api/filetree/createDocWithMd"
headers = {
    "Authorization": "Token {token}",
    "Content-Type": "application/json; charset=UTF-8"
}

data = {
    "notebook": "{notebookID}",
    "path": "测试笔记",
    "markdown": "# 测试笔记\n\n中文内容",
    "withMath": False
}

# requests 会自动处理 UTF-8 编码
response = requests.post(url, headers=headers, json=data)
```

**Node.js**：

```javascript
const fetch = require('node-fetch');

const url = '{serverUrl}/api/filetree/createDocWithMd';
const headers = {
    'Authorization': 'Token {token}',
    'Content-Type': 'application/json; charset=UTF-8'
};

const data = {
    notebook: '{notebookID}',
    path: '测试笔记',
    markdown: '# 测试笔记\n\n中文内容',
    withMath: false
};

fetch(url, {
    method: 'POST',
    headers: headers,
    body: JSON.stringify(data)
})
.then(response => response.json())
.then(result => console.log(result));
```

#### 验证编码是否正确

发送笔记后，验证文档的 `hPath` 是否正确显示中文：

```bash
curl -X POST http://127.0.0.1:6806/api/filetree/searchDocs \
  -H "Authorization: Token {token}" \
  -H "Content-Type: application/json; charset=UTF-8" \
  -d '{"k":"测试","flashcard":false}' | python -m json.tool
```

**正确结果**：

```json
{
  "hPath": "随笔杂记/测试笔记"
}
```

**错误结果**（编码问题）：

```json
{
  "hPath": "随笔杂记/���Լ��ʼ��"
}
```

**详细解决方案文档**：参见 `D:\WorkDev\siyuanClip\doc\编码测试正确发送方法.md`

## 实现逻辑

### 输入类型识别

根据输入参数识别三种输入类型：

| 输入格式 | 类型     |
| ---------- | ---------- |
| `@xxx.md`         | 本地文件 |
| `http://...` 或 `https://...`     | 网址     |
| 空       | 对话内容 |

### 处理流程

```
1. 读取 config.json 配置
   ↓
2. 解析命令参数
   ↓
3. 识别输入类型
   ↓
4. 根据类型处理输入
     ├─ 本地文件：读取文件内容
     ├─ 网址：访问网址 → 分析内容 → 生成大纲 → 生成全文总结标题
     └─ 对话内容：汇总对话历史
   ↓
5. 生成 Markdown 内容
   ↓
6. 调用思源笔记 API（标题使用一句全文总结）
   ↓
7. 返回执行结果
```

### 错误处理

| 场景         | 处理方式                        |
| -------------- | --------------------------------- |
| 配置缺失     | 提示用户配置 serverUrl 和 token |
| 文件不存在   | 提示文件未找到                  |
| 网络连接失败 | 提示检查思源笔记是否运行        |
| 认证失败     | 提示检查 Token 是否正确         |
| 创建失败     | 返回详细错误信息                |

## API 调用