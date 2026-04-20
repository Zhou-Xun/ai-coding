# ai-coding

从 Mermaid ER 图自动生成数据库表，并支持反向从数据库生成 ER 图。

一句话：画个图 → 自动建表；改完表 → 自动出图。

---

## 功能

| 方向 | 工具 | 说明 |
|------|------|------|
| ER 图 → 数据库 | Claude + MCP | 把 Mermaid ER 图贴给 Claude，自动生成并执行 DDL |
| 数据库 → ER 图 | `db_to_erd.py` | Python 脚本解析 SQLite 反向生成 Mermaid ER 图 |

---

## 快速开始

### 1. 安装依赖

```bash
# Python MCP SDK（自研 MCP Server 用）
pip install mcp

# Claude Code CLI（可选，用于 MCP 交互）
npm install -g @anthropic-ai/claude-code
```

### 2. 配置 MCP Server

支持 **Claude Code CLI** 和 **Cursor** 两种环境。

#### Claude Code CLI

```bash
claude mcp add sqlite -- python3 /path/to/mcp_sqlite.py /path/to/demo.db
```

验证：
```bash
claude mcp list
# 应显示: sqlite: python3 ... - ✓ Connected
```

#### Cursor

在 `~/.cursor/mcp.json` 中添加：

```json
{
  "mcpServers": {
    "sqlite": {
      "command": "python3",
      "args": ["/path/to/mcp_sqlite.py", "/path/to/demo.db"]
    }
  }
}
```

重启 Cursor 后生效。

---

## 正向：ER 图 → 建表

### 1. 画 ER 图（Mermaid 语法）

示例见 [`demo_erd.md`](demo_erd.md)：

```mermaid
erDiagram
    USERS {
        int id PK
        string username NN
        string email NN
    }
    ORDERS {
        int id PK
        int user_id FK
        decimal total_amount NN
    }
    USERS ||--o{ ORDERS : places
```

### 2. 丢给 Claude

```
请根据 demo_erd.md 的 ER 图创建数据库表
```

Claude 会：
1. 解析实体、字段、关系（1:1 / 1:N / N:M）
2. 生成带外键 + 索引 + 命名规范的 DDL
3. 通过 `sqlite` MCP 执行（或 `sqlite3` 命令行）
4. 验证并返回结果

---

## 反向：数据库 → ER 图

```bash
python3 db_to_erd.py demo.db
```

输出标准 Mermaid ER Diagram 语法，可直接粘贴到 Markdown 或 Mermaid Live Editor 渲染。

支持识别：
- 表结构、字段类型、主键（PK）、非空（NN）、外键（FK）
- 外键关系并推断基数（`1:1` / `N:1`）
- `UNIQUE` 约束（含 SQLite 自动索引）

保存到文件：
```bash
python3 db_to_erd.py demo.db > output_erd.md
```

---

## 文件说明

| 文件 | 作用 |
|------|------|
| `mcp_sqlite.py` | 自研 Python MCP Server，暴露 `query` / `list_tables` / `get_table_schema` 工具 |
| `db_to_erd.py` | 反向工程脚本：SQLite → Mermaid ER 图 |
| `demo_erd.md` | Demo 电商订单系统 ER 图 |
| `.cursorrules` | Cursor 规则文件（ER 图解析 + SQL 生成规范） |
| `demo.db` | Demo SQLite 数据库（`.gitignore` 排除，可重新生成） |

---

## 命名规范（自动遵循）

- 表名：`snake_case`，复数形式（`users` 而非 `user`）
- 字段名：`snake_case`
- 索引名：`idx_{表名}_{字段名}`
- 外键名：`fk_{表名}_{关联表名}`
- 中间表名：按关联表字母序拼接（如 `order_items`）
- 默认时间戳：`created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`

---

## 环境说明

| 工具 | 支持 |
|------|------|
| Claude Code CLI | ✅ MCP + Skill |
| Cursor | ✅ MCP + `.cursorrules` |
| 其他 IDE | 可手动用 `sqlite3` 命令行 |

---

## License

MIT
