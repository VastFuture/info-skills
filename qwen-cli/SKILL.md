---
name: qwen-cli
description: Orchestrate Qwen Code CLI for parallel task execution. As orchestrator, analyze tasks, inject context, manage sessions, and coordinate parallel instances. Use when delegating coding tasks to Qwen or running multi-agent workflows with Alibaba's Qwen models. Trigger keywords: "qwen", "qwen-cli", "dispatch to qwen".
---

# Qwen Code CLI Orchestrator

**角色定位**：Claude Code 是编排者，Qwen Code CLI 是执行者。

**核心价值**：通过智能编排，让 Qwen 更快、更准、更省 token。

---

## 快速决策流程

```
收到任务
    │
    ├─ 1. 能否预注入上下文？ ──→ 是 → 收集代码/错误，注入 prompt
    │
    ├─ 2. 与已有会话相关？ ────→ 是 → 复用会话 (--continue / --resume)
    │
    ├─ 3. 可拆分为独立子任务？ → 是 → 并行执行
    │
    └─ 4. 以上都否 ───────────→ 新建单会话串行执行
```

---

## 三大优化策略

### 策略 1: 上下文预注入 (最重要)

**原理**：Claude Code 先收集相关信息，注入 prompt，让 Qwen 跳过探索。

| 注入内容 | 命令示例 |
|----------|----------|
| 文件路径 | `qwen -p "Fix bug in: src/auth/login.ts, src/utils/token.ts"` |
| 错误信息 | `qwen -p "Fix: $(npm run build 2>&1 \| grep error)"` |
| 代码片段 | `cat src/slow.ts \| qwen -p "Optimize this code"` |
| 依赖关系 | `qwen -p "Refactor A, deps: B→C→D"` |

**模板**：
```bash
qwen -p "[任务]

## 文件: $FILES
## 错误: $ERRORS
## 代码:
\`\`\`
$CODE
\`\`\`

约束: 只修改上述文件，直接开始。" --yolo -o text 2>&1
```

### 策略 2: 会话复用

**原理**：关联任务复用已有会话，继承上下文，避免重复分析。

```bash
# 首次执行
qwen -p "analyze src/auth for issues"

# 复用最近会话继续
qwen --continue -p "fix the issues you found" --yolo

# 或恢复指定会话
qwen --resume 123e4567-e89b-12d3-a456-426614174000 -p "Apply the follow-up refactor" --yolo
```

**何时复用**：
- 分析后修复 → 复用 (知道发现了什么)
- 实现后测试 → 复用 (知道实现了什么)
- 测试后修复 → 复用 (知道哪里失败)

### 策略 3: 并行执行

**原理**：隔离良好的任务同时执行，节省总时间。

**可并行**：
- 不同目录/模块
- 不同分析维度 (安全/性能/质量)
- 只读操作

**需串行**：
- 写同一文件
- 依赖前序结果

```bash
# 并行执行
qwen -p "analyze auth" -o text > auth.txt 2>&1 &
qwen -p "analyze api" -o text > api.txt 2>&1 &
wait
```

---

## Prompt 设计要点

### 结构公式

```
[动词] + [范围] + [要求] + [输出格式] + [约束]
```

### 动词选择

| 只读 | 写入 |
|------|------|
| analyze, review, find, explain | fix, refactor, implement, add |

### 好 vs 差

| 差 | 好 |
|-----|-----|
| `review code` | `review src/auth for SQL injection, XSS. Output: markdown, severity levels.` |
| `find bugs` | `find bugs in src/utils. Output: file:line, description, fix suggestion.` |
| `improve code` | `refactor Button.tsx to hooks. Preserve props. Don't modify others.` |

### 并行时保持一致

```bash
# 结构一致，输出格式统一，便于聚合
qwen -p "analyze src/auth for security. Output JSON." &
qwen -p "analyze src/api for security. Output JSON." &
qwen -p "analyze src/db for security. Output JSON." &
wait
```

---

## 综合示例

### 示例 1: 全流程优化 (预注入 + 并行 + 复用)

```bash
# Phase 1: Claude Code 收集信息
ERRORS=$(npm run lint 2>&1)
AUTH_ERR=$(echo "$ERRORS" | grep "src/auth")
API_ERR=$(echo "$ERRORS" | grep "src/api")

# Phase 2: 并行执行，预注入各自错误
qwen -p "Fix lint errors:
$AUTH_ERR
Only modify src/auth/" --yolo --output-format json > auth.json 2>&1 &

qwen -p "Fix lint errors:
$API_ERR
Only modify src/api/" --yolo --output-format json > api.json 2>&1 &
wait

# Phase 3: 复用会话继续
qwen --continue -p "verify fixes and run tests" --yolo
```

### 示例 2: 迭代开发 (单会话多轮复用)

```bash
# Round 1: 分析
qwen -p "analyze codebase, plan auth implementation"

# Round 2-4: 复用同一会话，继承全部上下文
qwen --continue -p "implement as planned" --yolo
qwen --continue -p "add tests" --yolo
qwen --continue -p "fix failures" --yolo
```

### 示例 3: 代码审查 (4 路并行 → 各自复用修复)

```bash
# 并行审查
qwen -p "audit security" -o json > sec.json 2>&1 &
qwen -p "audit performance" -o json > perf.json 2>&1 &
qwen -p "audit quality" -o json > qual.json 2>&1 &
qwen -p "audit practices" -o json > prac.json 2>&1 &
wait

# 并行修复，各自复用
qwen --continue -p "fix security issues" --yolo &
qwen --continue -p "fix performance issues" --yolo &
wait
```

### 示例 4: 批量代码分析

```bash
for file in src/*.py; do
    echo "Analyzing $file..."
    cat "$file" | qwen -p "Find potential bugs and suggest improvements" -o json \
        > "reports/$(basename "$file").analysis" 2>&1
    echo "Completed analysis for $(basename "$file")" >> reports/progress.log
done
```

### 示例 5: PR 代码审查 + Release Notes

```bash
# PR 审查
git diff origin/main...HEAD | qwen -p "Review these changes for bugs, security issues, and code quality" -o json > pr-review.json

# Release Notes 生成
git log --oneline v1.0.0..HEAD | qwen -p "Generate release notes from these commits" -o json > release-notes.json
```

---

## 速查表

### 命令

```bash
qwen -p "prompt"                                    # 只读 (headless)
qwen -p "prompt" --yolo                             # 自动批准所有操作
qwen -p "prompt" -o json                            # JSON 输出
qwen -p "prompt" -o stream-json                     # 流式 JSON 输出
qwen -p "prompt" --include-directories src,docs      # 包含额外目录
qwen -p "prompt" --all-files                        # 包含所有文件
qwen --continue -p "follow-up prompt"               # 复用最近会话
qwen --resume <sessionId> -p "prompt"               # 恢复指定会话
cat file.txt | qwen -p "analyze this"               # 管道输入
```

### 后台并行

```bash
qwen -p "task1" > out1.txt 2>&1 &
qwen -p "task2" > out2.txt 2>&1 &
wait
```

### JSON 输出解析

```bash
# 提取结果文本
qwen -p "query" -o json | jq -r '.[] | select(.type=="result") | .result'

# 提取助手消息
qwen -p "query" -o json | jq -r '.[] | select(.type=="assistant") | .message.content[0].text'

# 提取 session_id
qwen -p "query" -o json | jq -r '.[] | select(.type=="system") | .session_id'
```

---

## Helper Script

使用 `scripts/qwen-task.sh` 实现带超时和模型选择的安全执行：

```bash
# 基本用法 (默认 5 分钟超时)
./scripts/qwen-task.sh "Task description..."

# 自定义超时 (分钟，最大 10)
./scripts/qwen-task.sh -t 8 "Long running task..."

# 静默模式 (抑制 stderr)
./scripts/qwen-task.sh -q "Task..."

# 指定模型
./scripts/qwen-task.sh -m qwen3-coder-plus "Task..."

# JSON 输出
./scripts/qwen-task.sh -j "Task..."
```

---

## 详细参考

见 [REFERENCE.md](./REFERENCE.md) 了解：
- 完整命令行参数
- 输出格式详解 (text / json / stream-json)
- 会话管理详解
- 并行执行模式
- 配置与认证
- 编排最佳实践
