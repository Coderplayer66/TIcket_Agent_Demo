# 第 7 天审计日志设计

## 每次 run 需要记录什么
- run_id
- stage
- status
- message
- timestamp

## stage 示例
- analyze_received
- extract_fields
- classify_issue_type
- classify_severity
- retrieve_rules
- path_decision
- execute_requested
- create_ticket
- notify_team
- execute_finished

## status 示例
- success
- blocked
- failed
- skipped

## 最小目标
- analyze 至少写 4~6 条日志
- execute 至少写 2~4 条日志
- 能通过 run_id 查看全部日志
