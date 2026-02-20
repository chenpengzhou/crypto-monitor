#!/usr/bin/env python3
"""
Telegram 通知模块
通过 OpenClaw message 工具发送消息
"""

import subprocess
import sys
import os
from typing import List, Dict, Any

# 添加脚本路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def send_telegram_message(chat_id: str, message: str) -> bool:
    """
    通过 OpenClaw message 工具发送 Telegram 消息

    Args:
        chat_id: Telegram 聊天 ID（数字或用户名）
        message: 消息内容
    """
    try:
        # 使用 OpenClaw message 命令发送
        cmd = [
            "openclaw", "message", "send",
            "--channel", "telegram",
            "--account", "claw9527bot",
            "--target", chat_id,
            "--message", message
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print(f"✅ 消息已发送到 Telegram {chat_id}")
            return True
        else:
            print(f"❌ 发送失败: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("❌ 发送超时")
        return False
    except Exception as e:
        print(f"❌ 发送异常: {e}")
        return False

def send_monitoring_report(alerts: List[str] = None, summary: str = None, chat_id: str = None):
    """
    发送监控报告

    Args:
        alerts: 预警列表
        summary: 完整报告摘要
        chat_id: Telegram 聊天 ID
    """
    if not chat_id:
        chat_id = "8303320872"

    if summary:
        message = summary
    elif alerts:
        if not alerts:
            message = "✅ 加密货币监控报告\n\n暂无异常情况，一切正常。"
        else:
            message = "🔔 加密货币监控预警\n\n" + "\n".join(alerts)
    else:
        message = "✅ 加密货币监控报告\n\n暂无数据。"

    # 限制消息长度（Telegram限制4096字符）
    if len(message) > 4000:
        message = message[:4000] + "\n...（内容截断）"

    return send_telegram_message(chat_id, message)

def send_price_alert(symbol: str, price: float, change_percent: float, chat_id: str = None):
    """发送价格预警"""
    emoji = "📈" if change_percent > 0 else "📉"
    message = f"{emoji} 价格预警\n\n{symbol}: ${price:,.2f}\n涨跌幅: {change_percent:+.2f}%"
    return send_telegram_message(chat_id or "8303320872", message)

def send_whale_alert(address_name: str, tx_hash: str, amount_usd: float, chat_id: str = None):
    """发送大户交易预警"""
    message = f"🐋 大户预警\n\n{address_name}\n金额: ${amount_usd:,.2f}\n交易: {tx_hash[:20]}..."
    return send_telegram_message(chat_id or "8303320872", message)

def send_daily_report(monitor_result: Dict[str, Any], chat_id: str = None):
    """发送每日完整报告"""
    if not chat_id:
        chat_id = "8303320872"

    # 从监控结果生成消息
    if 'summary' in monitor_result:
        message = monitor_result['summary']
    else:
        message = "📊 加密货币监控报告\n\n暂无数据。"

    # 添加预警摘要
    alerts = monitor_result.get('all_alerts', [])
    if alerts:
        message += "\n\n🔔 预警摘要:"
        for alert in alerts[:10]:  # 最多显示10条
            message += f"\n• {alert}"
        if len(alerts) > 10:
            message += f"\n...还有 {len(alerts) - 10} 条预警"

    return send_telegram_message(chat_id, message)

if __name__ == "__main__":
    # 测试发送
    test_summary = """📊 加密货币监控报告 - 测试
==================================================
💰 价格概览:
  🟢 BTC/USDT: $77,776.00 (+0.00%)
  🟢 ETH/USDT: $2,308.76 (+0.00%)

🐋 大户活动:
  检测到 0 笔大额交易

🔥 清算数据:
  24h总清算: $24,000,000
=================================================="""
    send_monitoring_report(summary=test_summary)

