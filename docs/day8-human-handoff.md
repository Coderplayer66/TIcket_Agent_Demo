# 第 8 天人工接管设计

## 什么情况下进入人工接管
- path = approval
- path = block 但可以通过补充信息恢复

## 人工允许补充的字段
- account_id
- customer_name
- company_name（可选）
- 备注说明

## 人工允许做的动作
- 确认继续执行
- 修改字段后继续执行
- 拒绝执行

## 审批逻辑（POST /approve）

### 情况 A：人工拒绝
- **条件**：`approved = false`
- **结果**：返回 `next_path = block`，message = "人工拒绝执行"
- **动作**：写审计日志，流程结束

### 情况 B：人工通过，但没补关键字段
- **条件**：`approved = true`，但 `account_id` 仍为空
- **结果**：返回 `success = false`，保持原路径，message = "仍缺关键字段"
- **动作**：不允许进入执行

### 情况 C：人工通过，补全关键字段
- **条件**：`approved = true`，且 `account_id` 已补全
- **结果**：返回 `next_path = auto_execute`，message = "审批通过，可继续执行"
- **动作**：允许前端接着调 `/execute`

## 第 1 版目标
- 人工补 account_id
- 人工点击"批准并继续"
- 系统转为可执行
