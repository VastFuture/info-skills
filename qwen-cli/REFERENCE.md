# Qwen Code CLI Reference

## 命令行参数完整列表

### Headless 模式参数

| 参数 | 简写 | 说明 | 示例 |
|------|------|------|------|
| `--prompt` | `-p` | Headless 模式运行 | `qwen -p "query"` |
| `--output-format` | `-o` | 输出格式: text, json, stream-json | `qwen -p "query" -o json` |
| `--input-format` | | 输入格式: text, stream-json | `qwen --input-format text -o stream-json` |
| `--include-partial-messages` | | stream-json 中包含部分消息 | `qwen -p "query" -o stream-json --include-partial-messages` |
| `--debug` | `-d` | 启用调试模式 | `qwen -p "query" --debug` |
| `--all-files` | `-a` | 包含所有文件到上下文 | `qwen -p "query" --all-files` |
| `--include-directories` | | 包含额外目录 | `qwen -p "query" --include-directories src,docs` |
| `--yolo` | `-y` | 自动批准所有操作 | `qwen -p "query" --yolo` |
| `--approval-mode` | | 设置审批模式 | `qwen -p "query" --approval-mode auto_edit` |
| `--continue` | | 复用当前项目最近会话 | `qwen --continue -p "prompt"` |
| `--resume` | | 恢复指定会话 (或交互选择) | `qwen --resume 123e... -p "prompt"` |

---

## 输出格式详解

### Text 输出 (默认)

标准可读文本，适合终端查看和管道处理。

```bash
qwen -p "What is the capital of France?"
# → The capital of France is Paris.
```

### JSON 输出

返回结构化 JSON 数组，所有消息在会话结束时一次性输出。适合程序化处理。

```bash
qwen -p "query" -o json
```

**输出结构** (JSON 数组)：
```json
[
  {
    "type": "system",
    "subtype": "session_start",
    "uuid": "...",
    "session_id": "...",
    "model": "qwen3-coder-plus"
  },
  {
    "type": "assistant",
    "uuid": "...",
    "session_id": "...",
    "message": {
      "id": "...",
      "role": "assistant",
      "model": "qwen3-coder-plus",
      "content": [
        { "type": "text", "text": "response text" }
      ],
      "usage": { ... }
    }
  },
  {
    "type": "result",
    "subtype": "success",
    "session_id": "...",
    "is_error": false,
    "duration_ms": 1234,
    "result": "final result text",
    "usage": { ... }
  }
]
```

**消息类型**：
- `system` — 会话初始化信息
- `assistant` — AI 响应消息
- `result` — 执行摘要 (成功/失败)

### Stream-JSON 输出

逐行输出 JSON 事件，支持实时监控。每行是一个完整 JSON 对象。

```bash
qwen -p "query" -o stream-json
```

**输出示例**：
```
{"type":"system","subtype":"session_start","uuid":"...","session_id":"..."}
{"type":"assistant","uuid":"...","session_id":"...","message":{...}}
{"type":"result","subtype":"success","uuid":"...","session_id":"..."}
```

配合 `--include-partial-messages` 可获得更细粒度的流式事件 (message_start, content_block_delta 等)：

```bash
qwen -p "Write a Python script" -o stream-json --include-partial-messages
```

---

## 会话管理详解

### 会话存储位置

```
~/.qwen/projects/<sanitized-cwd>/chats
```

存储格式为 JSONL，包含完整的对话历史、工具输出和压缩检查点。

### 复用最近会话

```bash
# 继续当前项目最近的会话
qwen --continue -p "Run the tests again and summarize failures"
```

### 恢复指定会话

```bash
# 通过 session ID 恢复
qwen --resume 123e4567-e89b-12d3-a456-426614174000 -p "Apply the follow-up refactor"

# 交互式选择会话 (不提供 ID)
qwen --resume
```

### 会话复用场景

| 场景 | 命令 |
|------|------|
| 分析 → 修复 | `qwen --continue -p "fix issues found" --yolo` |
| 实现 → 测试 | `qwen --continue -p "add tests for the implementation" --yolo` |
| 测试 → 修复 | `qwen --continue -p "fix failing tests" --yolo` |
| 代码 → 文档 | `qwen --continue -p "generate docs for the code"` |

---

## 管道与重定向

### 文件输入

```bash
# 通过 cat 管道
cat README.md | qwen -p "Summarize this documentation"

# 直接管道
echo "Explain this code" | qwen

# 错误日志分析
grep "ERROR" /var/log/app.log | tail -20 | qwen -p "Analyze these errors"
```

### 输出重定向

```bash
# 保存到文件
qwen -p "Explain Docker" > docker-explanation.txt
qwen -p "Explain Docker" -o json > docker-explanation.json

# 追加
qwen -p "Add more details" >> explanation.txt

# 管道到其他工具
qwen -p "List programming languages" -o json | jq '.[] | select(.type=="result") | .result'
```

---

## 并行执行详解

### 并行度决策表

| 任务类型 | 并行度 | 原因 |
|----------|--------|------|
| 多目录相同分析 | 高 (目录数) | 文件完全隔离 |
| 多维度分析 | 高 (维度数) | 只读无冲突 |
| 多模块测试 | 中-高 | 通常隔离良好 |
| 多文件修复 | 低 | 可能有共享依赖 |
| 单文件多修复 | 1 (串行) | 写入冲突 |

### 后台执行模式

```bash
# 模式 1: 简单后台 (输出到文件)
qwen -p "task" > output.txt 2>&1 &
PID=$!

# 模式 2: 子 shell 隔离
(qwen -p "task" > output.txt 2>&1) &

# 模式 3: JSON 输出便于后续解析
qwen -p "task" -o json > output.json 2>&1 &
```

### 状态监控

```bash
# 启动并记录 PID
qwen -p "task1" -o text > t1.txt 2>&1 & PID1=$!
qwen -p "task2" -o text > t2.txt 2>&1 & PID2=$!
qwen -p "task3" -o text > t3.txt 2>&1 & PID3=$!

# 检查完成状态
for pid in $PID1 $PID2 $PID3; do
  if kill -0 $pid 2>/dev/null; then
    echo "PID $pid still running"
  else
    echo "PID $pid completed"
  fi
done

wait
```

### JSON 并行输出聚合

```bash
# 并行执行，输出 JSON
qwen -p "analyze auth" -o json > auth.json 2>&1 &
qwen -p "analyze api" -o json > api.json 2>&1 &
wait

# 提取所有结果
for f in *.json; do
  echo "=== $f ==="
  jq -r '.[] | select(.type=="result") | .result' "$f"
done
```

### 错误处理

```bash
qwen -p "task1" -o text > t1.txt 2>&1 & PID1=$!
qwen -p "task2" -o text > t2.txt 2>&1 & PID2=$!

wait $PID1; STATUS1=$?
wait $PID2; STATUS2=$?

echo "Task1 exit: $STATUS1, Task2 exit: $STATUS2"
```

---

## Prompt 设计详解

### 结构公式

```
[任务动词] + [目标范围] + [具体要求] + [输出格式] + [约束条件]
```

### 动词选择指南

| 动词 | 含义 | 适用场景 |
|------|------|----------|
| `analyze` | 分析并报告 | 只读理解 |
| `review` | 审查并评价 | 代码审查 |
| `find` | 查找并列出 | 搜索定位 |
| `explain` | 解释说明 | 文档/理解 |
| `refactor` | 重构代码 | 结构改进 |
| `fix` | 修复问题 | Bug 修复 |
| `implement` | 实现功能 | 新功能开发 |
| `add` | 添加内容 | 增量开发 |
| `migrate` | 迁移转换 | 升级/转换 |
| `optimize` | 优化性能 | 性能调优 |

### 范围限定技巧

**目录限定**：
```bash
qwen -p "analyze only files in src/utils/" --include-directories src
```

**文件类型限定**：
```bash
qwen -p "review only *.ts files, ignore *.test.ts"
```

**排除限定**：
```bash
qwen -p "refactor all components except shared/legacy/"
```

### 并行 Prompt 设计规则

**规则 1: 结构一致** — 所有并行任务使用相同 prompt 结构，只替换变量。

**规则 2: 输出格式统一** — 便于聚合。
```bash
FORMAT="Output as JSON: {category, items: [{file, line, description}]}"
qwen -p "review code quality. $FORMAT" &
qwen -p "review security. $FORMAT" &
qwen -p "review performance. $FORMAT" &
wait
```

**规则 3: 任务边界清晰** — 无重叠，无歧义。

### 常见反模式

| 反模式 | 问题 | 修复 |
|--------|------|------|
| 太宽泛 | "improve code" | 具体说明改进什么方面 |
| 无输出格式 | "find bugs" | 添加输出格式要求 |
| 隐含期望 | "review code" | 明确检查哪些方面 |
| 多目标混合 | "fix bugs and add tests and refactor" | 拆分为多个任务 |

### 高级技巧

**链式推理**：
```bash
qwen -p "First, identify all API endpoints. Then, for each endpoint, check if it has proper authentication. Finally, list unprotected endpoints."
```

**自验证**：
```bash
qwen -p "implement the function, then write a test, then run the test to verify" --yolo
```

**上下文注入**：
```bash
qwen -p "Given this error log: $(cat error.log | tail -20), find the root cause in src/"
```

---

## 审批模式

| 模式 | 说明 |
|------|------|
| 默认 | 交互式审批 |
| `--yolo` / `-y` | 自动批准所有操作 |
| `--approval-mode auto_edit` | 自动批准文件编辑 |

---

## 配置与认证

### 认证

Qwen Code 支持通过环境变量或配置文件设置 API 密钥。

### 会话数据

会话数据存储在 `~/.qwen/projects/<sanitized-cwd>/chats`，包含：
- 对话历史
- 工具输出
- 压缩检查点

---

## 与 Claude Code 配合

### 分工策略

| 角色 | 职责 |
|------|------|
| **Claude Code** | 规划、编排、审查、精细编辑 |
| **Qwen Code** | 批量执行、自动化、测试运行 |

### 编排流程

```
1. 用户提出任务
       ↓
2. Claude Code 分析任务
       ↓
3. 分解为子任务，判断隔离性
       ↓
4. 并行启动多个 qwen 实例
       ↓
5. 等待完成，收集结果
       ↓
6. Claude Code 聚合结果，报告用户
```

### 编排最佳实践

**1. 先分析再执行**：
```bash
# Step 1: 只读分析
qwen -p "list all modules and their dependencies"

# Step 2: 根据分析结果决定并行策略 (Claude Code 分析输出)

# Step 3: 执行
```

**2. 渐进式权限升级**：
```bash
# 先只读验证方案
qwen -p "explain how you would fix this bug"

# 确认后再写入
qwen --continue -p "fix the bug as explained" --yolo
```

**3. 结果验证**：
```bash
# 并行执行
qwen -p "add tests for module A" --yolo &
qwen -p "add tests for module B" --yolo &
wait

# 验证
qwen -p "verify that all new tests pass" --yolo
```

**4. 冲突预防**：
- 写入任务确保不同实例操作不同文件
- 使用 `--include-directories` 隔离工作目录
- 或使用串行执行
