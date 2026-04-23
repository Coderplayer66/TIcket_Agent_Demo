# 第 3 天规则

## 路径定义

### auto_execute
信息完整、风险低、动作安全，可以自动继续下一步

### approval
存在业务风险、高风险动作、或需要人工确认，可以建议动作，但不能自动执行

### block
关键信息不足、信息冲突、无法安全判断，系统必须停止并要求补充信息

---

## 第 1 版规则

### issue_type 判断
- 包含"登录" -> login_failure
- 包含"导出" -> report_export_failure
- 包含"支付" -> payment_issue
- 包含"退款" -> refund_request
- 否则 -> unknown

### severity 判断
- 包含"全部用户""无法使用""影响订单""系统不可用" -> high
- 包含"持续两小时""多人受影响" -> medium/high
- 单个功能异常 -> medium
- 普通咨询或轻微异常 -> low

### approval 条件
满足任一条件即进入 approval：
- issue_type = refund_request
- 文本中出现"退款""关闭工单""恢复配置""修改配置"
- severity = high
- 需要对客户做正式结论

### block 条件
满足任一条件即进入 block：
- account_id 缺失且无法识别客户
- issue_type = unknown
- 文本信息过少，无法判断问题
- 存在明显冲突信息

### auto_execute 条件
只有在以下条件都满足时才允许：
- issue_type 已识别
- account_id 存在或客户信息足够
- 不触发 approval
- 不触发 block
