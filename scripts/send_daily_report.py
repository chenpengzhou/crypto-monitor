#!/usr/bin/env python3
"""
每日监控报告生成与发送
支持真实数据源接入
"""

import sys
import os
import asyncio
from datetime import datetime

# 添加脚本路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from monitor_base import CryptoMonitor
from telegram_notifier import send_monitoring_report, send_daily_report

async def generate_daily_report():
    """生成每日报告"""
    monitor = CryptoMonitor()

    print("开始生成每日监控报告...")
    result = await monitor.analyze_and_alert()

    return result

def main():
    """主函数"""
    print("=" * 60)
    print("加密货币每日监控报告")
    print("=" * 60)

    # 运行监控
    result = asyncio.run(generate_daily_report())

    # 打印摘要
    if 'summary' in result:
        print("\n" + result['summary'])

    # 打印预警
    print("\n🔔 预警信息:")
    if result['all_alerts']:
        for alert in result['all_alerts'][:20]:
            print(f"  • {alert}")
        if len(result['all_alerts']) > 20:
            print(f"  ...还有 {len(result['all_alerts']) - 20} 条预警")
    else:
        print("  ✅ 无异常情况")

    print("\n" + "-" * 60)

    # 加载配置获取chat_id
    config_path = '/home/admin/.openclaw/workspace/crypto-monitor/config/api_config.yaml'
    import yaml
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    chat_id = config.get('telegram', {}).get('target', '8303320872')

    # 发送到 Telegram
    print(f"发送到 Telegram ({chat_id})...")
    success = send_daily_report(result, chat_id)

    if success:
        print("\n✅ 报告已成功发送到 Telegram")
        return 0
    else:
        print("\n❌ 发送失败")
        return 1

if __name__ == "__main__":
    sys.exit(main())
