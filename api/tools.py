# 模拟工具函数（假执行，不接真实系统）

_ticket_counter = 1000
_notification_counter = 2000


def create_ticket(issue_type: str, account_id: str, issue_summary: str) -> dict:
    """
    模拟创建工单。
    返回包含 ticket_id 的字典。
    """
    global _ticket_counter
    _ticket_counter += 1

    ticket_id = f"TICKET-{_ticket_counter}"

    return {
        "success": True,
        "ticket_id": ticket_id,
        "issue_type": issue_type,
        "account_id": account_id,
        "title": issue_summary[:30] + "..." if len(issue_summary) > 30 else issue_summary,
        "message": f"工单 {ticket_id} 已创建",
    }


def notify_team(issue_type: str, ticket_id: str) -> dict:
    """
    模拟发送内部通知。
    返回包含 notification_id 的字典。
    """
    global _notification_counter
    _notification_counter += 1

    notification_id = f"NOTIFY-{_notification_counter}"

    return {
        "success": True,
        "notification_id": notification_id,
        "ticket_id": ticket_id,
        "channel": "internal",
        "message": f"内部通知 {notification_id} 已发送，关联工单 {ticket_id}",
    }
