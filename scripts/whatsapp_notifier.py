#!/usr/bin/env python3
"""
WhatsApp 通知模块
通过 OpenClaw message 工具发送通知
"""

import json
import subprocess
import sys
from typing import List

def send_whatsapp_message(phone_number: str, message: str):
    """
    通过 OpenClaw message 工具发送 WhatsApp 消息

    Args:
        phone_number: 目标电话号码，格式：+1234567890
        message: 消息内容
    """
    try:
        # 使用 OpenClaw message 命令发送
        cmd = [
            "openclaw", "message", "send",
            "--target", phone_number,
            "--message", message
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ 消息已发送到 {phone_number}")
            return True
        else:
            print(f"❌ 发送失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ 发送异常: {e}")
        return False

def send_monitoring_report(alerts: List[str], phone_number: str = None):
    """
    发送监控报告

    Args:
        alerts: 预警列表
        phone_number: 目标电话（从环境变量读取）
    """
    if not phone_number:
        phone_number = "+1234567890"  # 默认值，实际使用时应配置

    if not alerts:
        message = "✅ 加密货币监控报告\n\n暂无异常情况，一切正常。"
    else:
        message = "🔔 加密货币监控预警\n\n" + "\n".join(alerts)

    # 限制消息长度（WhatsApp最大4096字符）
    if len(message) > 4000:
        message = message[:4000] + "\n...（更多预警）"

    return send_whatsapp_message(phone_number, message)

def send_price_alert(symbol: str, price: float, change_percent: float, phone_number: str = None):
    """发送价格预警"""
    emoji = "📈" if change_percent > 0 else "📉"
    message = f"{emoji} 价格预警\n\n{symbol}: ${price:,.2f}\n涨跌幅: {change_percent:+.2f}%"

    if not phone_number:
        phone_number = "+1234567890"

    return send_whatsapp_message(phone_number, message)

def send_whale_alert(address_name: str, tx_hash: str, amount_usd: float, phone_number: str = None):
    """发送大户交易预警"""
    message = f"🐋 大户预警\n\n{address_name}\n金额: ${amount_usd:,.2f}\n交易: {tx_hash[:20]}..."

    if not phone_number:
        phone_number = "+1234567890"

    return send_whatsapp_message(phone_number, message)

if __name__ == "__main__":
    # 测试发送
    test_alerts = [
        "BTC 当前价格: $45,000.00",
        "📈 Binance BTC 大额流入: $5,000,000",
        "🔥 ETH 多单清算: $2,000,000"
    ]
    send_monitoring_report(test_alerts)
