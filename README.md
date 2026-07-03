# FlowDesk-Agent

FlowDesk-Agent 是一个面向企业 IT 支持场景的本地后端项目。当前阶段先把工单系统、工具层和 API 做成可运行、可测试的最小闭环，再逐步接入后续 Agent 能力。

## 当前进度

Day 1 已完成：

- FastAPI 后端骨架
- `GET /healthz` 健康检查接口
- pytest 自动化测试
- 基础日志配置
- `requirements.txt` 与 `pyproject.toml`

Day2 当前能力：

SQLite 工单系统 + ticket tools + FastAPI tickets API。

- SQLite 工单系统：本地 `tickets` 表、初始化函数、最小 seed 数据
- ticket repository：创建、查询、按用户列出、更新状态
- ticket tools：面向 Agent 调用的统一返回结构
- FastAPI tickets API：`POST /tickets`、`GET /tickets/{ticket_id}`、`GET /tickets?user_id=xxx`、`PATCH /tickets/{ticket_id}/status`

Day2 不包含：

- RAG
- LLM Router
- approval gate
- `/chat/agent`
- 认证系统
- 企业生产部署

## Day3 RAG 使用说明

Day3 的 RAG 模块会从 `data/knowledge_base/` 读取本地 `.md` / `.txt` 企业 IT 支持文档，完成文档切块、纯 Python TF-IDF 检索、置信度判断，并返回带 `source`、`chunk_id`、`score` 和引用片段的结果。它用于回答有知识库依据的 IT 支持问题；如果知识库依据不足，会返回低置信度拒答。

Day3 使用本地 TF-IDF，而不是直接调用 LLM，是为了让最小闭环离线可运行、可测试、无外部账号和网络依赖，并减少没有资料时的编造风险。当前不支持向量数据库、在线 embedding 或在线 LLM，也不声明已经实现完整 Agent。

知识库文件位置：

```text
data/knowledge_base/
```

API 路径：

```text
GET /rag/sources
POST /rag/query
```

本地 RAG 测试：

```bash
python -m pytest -q tests/test_rag_loader.py tests/test_rag_chunker.py tests/test_rag_retriever.py tests/test_rag_service.py tests/test_rag_api.py
```

Day4 衔接：

```text
Agent Router -> rag.service.RagService.query(query, top_k)
```

Day4 的 Agent Router 后续会调用 `rag.service.RagService.query`，并基于返回的 `confidence`、`route_hint`、`failure_mode`、`citations` 和 `chunks` 做路由决策。

## 9. API 测试示例

### 9.1 curl 示例

```bash
curl -X POST "http://127.0.0.1:8000/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"query":"VPN连接不上怎么办？","top_k":3}'
```

### 9.2 PowerShell 示例

```powershell
Invoke-RestMethod \
  -Method Post \
  -Uri "http://127.0.0.1:8000/rag/query" \
  -ContentType "application/json" \
  -Body '{"query":"VPN连接不上怎么办？","top_k":3}'
```

### 9.3 sources 示例

```bash
curl "http://127.0.0.1:8000/rag/sources"
```

## 10. Day 3 验收标准

Day3 完成后，必须满足：

| 验收项 | 通过标准 |
|---|---|
| 知识库 | `data/knowledge_base/` 至少 4 个 `.md` 文件 |
| Loader | 能加载 `.md` / `.txt`，忽略空文件和非文本文件 |
| Chunker | 能稳定生成 chunk_id，支持 overlap |
| Retriever | VPN 查询能命中 `vpn.md`，权限查询能命中 `permission_request.md` |
| Service | 返回稳定字段：answer/confidence/citations/chunks/failure_mode |
| 低置信度 | 不编造，返回 `no_relevant_context` |
| API | `/rag/query`、`/rag/sources` 可用 |
| 测试 | `python -m pytest -q` 通过 |
| README | 有 RAG 使用说明和 API 示例 |
| Git | 有 Day3 commit |

## 本地运行

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/seed_tickets.py --db-path data/tickets.db --seed-file data/seed_tickets.json
fastapi dev app/main.py
```

也可以用 uvicorn 启动：

```bash
uvicorn app.main:app --reload
```

访问健康检查：

```text
http://127.0.0.1:8000/healthz
```

## 11. API 测试示例

### 创建工单

```bash
curl -X POST http://127.0.0.1:8000/tickets \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "u001",
    "title": "VPN cannot connect",
    "description": "VPN fails after password reset",
    "priority": "high",
    "category": "vpn"
  }'
```

### 查询单个工单

```text
GET /tickets/{ticket_id}
```

### 查询用户工单

```bash
curl "http://127.0.0.1:8000/tickets?user_id=u001"
```

### 更新工单状态

```bash
curl -X PATCH http://127.0.0.1:8000/tickets/TCK-001/status \
  -H "Content-Type: application/json" \
  -d '{"status": "in_progress"}'
```

`TCK-001` 代表创建工单后返回的实际 `ticket_id`。

API 响应保持工具层统一结构：

```json
{
  "success": true,
  "data": {},
  "error_code": null,
  "message": "Ticket created."
}
```

## 测试命令

```bash
pytest -q
```

可选代码质量检查：

```bash
ruff check .
ruff format --check .
```

## 12. Day2 验收清单

| 检查项 | 是否完成 |
|---|---|
| `db/database.py` 可以初始化 SQLite | ☐ |
| `db/ticket_repository.py` 完成 CRUD | ☐ |
| `tools/ticket_tool.py` 返回统一结构 | ☐ |
| `/tickets` API 可用 | ☐ |
| `pytest -q` 通过 | ☐ |
| README 写清 Day2 范围 | ☐ |
| 没有引入 RAG/LLM/审批/UI | ☐ |
| 已 commit | ☐ |

## 13. Day2 完成后对后续的接口承诺

Day2 完成后，后续 Day4-Day6 只允许通过 `tools/ticket_tool.py` 调用工单系统。

后续不应让 Agent 直接写 SQL。

正确方式：

```text
Agent Router → Ticket Agent → ticket_tool → repository → SQLite
```

错误方式：

```text
Agent Router → SQLite SQL
```

后续衔接说明：

Day3-Day6 会在当前工单闭环之上继续扩展，但不会回头绕过 `ticket_tool`。Day4/Day5/Day6 会调用 `ticket_tool`：

- Day4 的 Agent Router 会把工单类意图路由到 `ticket_tool`
- Day5 的 Tool Trace 会记录 `ticket_tool` 调用过程
- Day6 的 approval gate 会接管高风险工具动作，例如关闭工单或权限相关操作

当前 Day2 只是本地最小工单系统，不声明已经支持企业生产部署。

## 本地快速检查

```bash
pip install -r requirements.txt
python scripts/seed_tickets.py --db-path data/tickets.db --seed-file data/seed_tickets.json
fastapi dev app/main.py
```

或：

```bash
uvicorn app.main:app --reload
```

测试：

```bash
pytest -q
```

## 目录结构

```text
flowdesk-agent/
├── app/
│   └── api/
├── data/
├── db/
├── scripts/
├── tests/
├── agents/
├── rag/
├── tools/
├── README.md
├── requirements.txt
└── pyproject.toml
```
