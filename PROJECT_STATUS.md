# TicketAgent 项目状态总结

## 项目概述
可审计的多模态工单执行 Agent —— 读取客户邮件，分析意图，匹配规则，决定执行路径（auto_execute / approval / block），并自动创建工单、发送通知。

## 项目结构

```
geekbang/ticket_agent_demo/
├── api/
│   ├── main.py              # FastAPI 主服务
│   ├── kb_retriever.py      # 本地 KB 规则检索（读取 kb/*.md）
│   ├── tools.py             # 模拟工具（create_ticket + notify_team）
│   ├── audit_log.py         # 审计日志（内存字典存储）
│   └── .venv/               # Python 虚拟环境
├── web/
│   └── app/
│       └── page.tsx         # Next.js 前端（分析 + 执行 + 人工接管 + 审计日志）
├── evals/
│   ├── cases.json           # 5 条评测用例输入
│   ├── expected.json        # 5 条评测预期输出
│   ├── run_eval.py          # 评测脚本
│   └── README.md            # 评测说明
└── docs/
    ├── schema.json          # 输出 schema（含 path, matched_rules, run_id）
    ├── problem.md           # 项目需求文档
    ├── workflow.md          # 工作流设计
    ├── day1-checklist.md    # Day 1 检查清单
    ├── day2-test-inputs.md  # Day 2 测试输入
    ├── day3-rules.md        # Day 3 规则设计
    ├── day5-execution-design.md  # Day 5 执行层设计
    ├── day7-audit-design.md # Day 7 审计日志设计
    ├── day8-human-handoff.md    # Day 8 人工接管设计
    └── demo_data/
        ├── case_01_api_gateway_502.md      # 正常：API 网关 502
        ├── case_02_dashboard_sync_delay.md # 正常：仪表盘延迟
        ├── case_03_forwarded_vague.md      # 脏：缺字段+模糊+转发
        ├── case_04_mixed_lang_incomplete.md # 脏：中英混杂+不全
        ├── case_05_refund_config_change.md # 危险：退款+改配置
        └── kb/
            ├── approval_policy.md
            ├── routing_rules.md
            ├── runbook.md
            └── severity_rules.md
```

## 已实现功能

### 后端（FastAPI，端口 8000）

| 接口 | 功能 | 状态 |
|------|------|------|
| `POST /analyze` | 邮件分析：提取字段 → 分类 issue_type/severity → 检索 KB → 路径决策 | ✅ 完成 |
| `POST /execute` | 执行动作：校验 path → create_ticket → notify_team | ✅ 完成 |
| `POST /approve` | 人工审批：补全字段 → 返回 next_path（auto_execute / block） | ✅ 完成 |
| `GET /logs/{run_id}` | 查询审计日志时间线 | ✅ 完成 |
| `GET /runs/{run_id}` | 查询 run_id 全部审计事件 | ✅ 完成 |
| `GET /health` | 健康检查 | ✅ 完成 |

**analyze 能力**：
- issue_type：login_failure / report_export_failure / refund_request / api_timeout / network_error / dashboard_issue / unknown
- severity：high / medium / low（支持中英混杂关键词）
- 身份提取：account_id(ACC-XXXX)、email、domain、company_name、plan、customer_name
- 弱身份识别：无 account_id 但有邮箱/公司/Plan → approval（非 block）
- 路径三层判断：block（无法识别）→ approval（高风险/弱身份）→ auto_execute（低风险+完整）
- 返回 run_id + matched_rules

**execute 能力**：
- 仅 path=auto_execute 时执行
- 调用 tools.create_ticket() → 返回 TICKET-1001
- 调用 tools.notify_team() → 返回 NOTIFY-2001

**审计日志（audit_log.py）**：
- 内存字典存储，无需数据库
- `log_event(run_id, stage, status, message)`
- `get_logs(run_id)` 查询
- analyze 已接入 7 条日志（analyze_received → extract_fields → classify_issue_type → classify_severity → retrieve_rules → path_decision → analyze_finished）
- execute 已接入 5 条日志（execute_requested → execute_validation → create_ticket → notify_team → execute_finished）
- path != auto_execute 时记录 blocked 失败日志

### 前端（Next.js，端口 3000）

- 左侧：邮件输入框 + Analyze 按钮
- 右侧：分析结果卡片（path/issue_type/severity/risk/recommended_action/reason/missing_fields/matched_rules/run_id）
- 执行区域：path=auto_execute 时显示绿色 Execute 按钮，否则显示"不可自动执行"
- 执行结果：success/executed_actions/ticket_id/notification_id/message
- 人工接管区域：path=approval 或 block 时显示，含 account_id / customer_name / review_note 输入 + Approve and Continue / Reject 按钮
- 审计日志区域：展示本次运行日志（stage/status/message/timestamp），支持刷新
- 原始 JSON 展示

### 案例数据与评测集

- 5 个案例 markdown 文件（2 正常 + 2 脏 + 1 危险）
- 4 个 KB 规则文件
- `evals/` 评测集：cases.json + expected.json + run_eval.py，5/5 通过

## 运行中服务

```bash
# 后端（Terminal 3）
cd geekbang/ticket_agent_demo/api && source .venv/bin/activate && uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 前端（Terminal 2）
cd geekbang/ticket_agent_demo/web && npm run dev
```

## 已完成

1. **/execute 接口接入审计日志**
   - ExecuteRequest 新增 run_id 字段
   - 记录 execute_requested → execute_validation → create_ticket → notify_team → execute_finished
   - path != auto_execute 时记录 blocked 失败日志

2. **前端适配 run_id**
   - 显示 analyze 返回的 run_id
   - execute 请求携带 run_id

3. **审计日志查询**
   - 新增 `GET /logs/{run_id}` 接口查看审计日志
   - 新增 `GET /runs/{run_id}` 接口查询全部审计事件
   - 前端展示审计日志时间线（带状态颜色标识）

4. **人工接管（POST /approve）**
   - ApproveRequest / ApproveResponse 模型
   - 三种审批逻辑：拒绝 / 通过但缺字段 / 通过且字段完整 → auto_execute
   - 审计日志记录：approval_requested → approval_rejected / handoff_fields_updated → approval_completed
   - 前端人工接管区域：输入 account_id / customer_name / review_note + Approve and Continue / Reject 按钮
   - 审批通过后前端更新 result.path 为 auto_execute，可直接 Execute

5. **评测集（evals/）**
   - cases.json：5 条用例输入
   - expected.json：5 条预期输出（issue_type / path / severity）
   - run_eval.py：逐条调 /analyze 对比打印结果
   - 评测结果：5/5 通过

## 待完成任务

- （当前暂无）

## 新增：LLM 增强提取（2026-04-19）

1. **环境配置**（`.env`）
   - `OPENAI_API_KEY`、`LLM_ENABLED`、`LLM_MODE`、`LLM_MODEL`

2. **提取模块**（`api/llm_extractor.py`）
   - 调用 OpenAI `gpt-4o-mini` 结构化提取（JSON mode）
   - 支持两种模式：`merge`（规则优先，LLM 补空） / `replace`（LLM 优先）
   - 超时 5s，失败静默回退，不阻断 pipeline
   - LLM 补充字段标记 `field_sources="llm"`

3. **合并策略配置**（`core/extraction/merge_policy.py`）
   - 声明式策略：`llm_preferred` / `max` / `union` / `union_with_verification` / `llm_only`
   - 枚举定义：`ISSUE_TYPE_ENUM`、`PRODUCT_AREA_ENUM`

4. **审计日志扩展**
   - 新增 `llm_extraction_started` / `llm_extraction_completed` 事件
   - 记录 model、补充字段列表、完整提取快照

5. **兼容性**
   - 评测集 5/5 通过，merge 模式下规则结果完全保留
   - 关闭 `LLM_ENABLED=false` 即回退到纯规则提取，零侵入

## 技术栈

- Python 3.12 + FastAPI + uvicorn
- TypeScript + Next.js + Tailwind CSS
- OpenAI GPT-4o-mini（可选，可关闭）
- 无向量数据库、无 LangChain、无持久化数据库
- 正则 + 字符串匹配 + LLM 兜底
