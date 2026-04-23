# 第 5 天执行层设计

## 执行前提
只有当 analyze 结果中的 path = auto_execute 时，才允许执行。

## 执行动作
1. create_ticket
2. notify_team

## 执行结果需要返回
- success
- executed_actions
- ticket_id
- notification_id
- message

## 不允许执行的情况
- path != auto_execute
- issue_type = unknown
- 缺少关键信息
