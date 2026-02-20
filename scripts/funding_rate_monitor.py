#!/usr/bin/env python3
"""
资金费率监控脚本
从CoinGlass网页抓取数据，推送到Telegram
"""

import asyncio
import aiohttp
from datetime import datetime
from typing import List, Dict
import re

# 配置文件 - 需要填入你的Telegram信息
TELEGRAM_BOT_TOKEN = ""  # 填入你的Bot Token
TELEGRAM_CHAT_ID = ""    # 填入你的Chat ID

# 数据源
COINGLASS_URL = "https://www.coinglass.com/zh/FundingRate"


async def fetch_coinglass_funding() -> List[Dict]:
    """从CoinGlass获取资金费率"""
    try:
        async with aiohttp.ClientSession() as session:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            async with session.get(COINGLASS_URL, headers=headers, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status == 200:
                    html = await resp.text()
                    return parse_funding_data(html)
    except Exception as e:
        print(f"CoinGlass Error: {e}")
    return []


def parse_funding_data(html: str) -> List[Dict]:
    """解析HTML中的资金费率数据"""
    funding_list = []
    
    # 查找资金费率数据
    pattern = r'"symbol":"([^"]+)".*?"fundingRate":([0-9.-]+)'
    matches = re.findall(pattern, html)
    
    for symbol, rate in matches[:50]:  # 取前50个
        try:
            rate_float = float(rate)
            if rate_float != 0:  # 只保留非零的
                funding_list.append({
                    "symbol": symbol,
                    "funding_rate": rate_float
                })
        except:
            pass
    
    return funding_list


def calculate_annualized_rate(hourly_rate: float) -> float:
    """计算年化收益率"""
    return hourly_rate * 3 * 365 * 100


def format_funding_message(funding_list: List[Dict], top_n: int = 15) -> str:
    """格式化资金费率消息"""
    if not funding_list:
        return "❌ 未能获取到资金费率数据"
    
    # 按资金费率降序排列
    sorted_funding = sorted(funding_list, key=lambda x: x["funding_rate"], reverse=True)
    top_funding = sorted_funding[:top_n]
    
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    message = f"📊 资金费率监控 - {now}\n"
    message += "=" * 50 + "\n\n"
    
    message += "🔥 TOP 15 高资金费率品种\n"
    message += "-" * 50 + "\n"
    
    for i, item in enumerate(top_funding, 1):
        rate = item["funding_rate"]
        symbol = item["symbol"]
        annualized = calculate_annualized_rate(rate)
        
        emoji = "🔥" if rate > 0 else "❄️"
        message += f"{i:2}. {emoji} {symbol:10}\n"
        message += f"    费率: {rate*100:.4f}%  |  年化: {annualized:.1f}%\n\n"
    
    message += "-" * 50 + "\n"
    message += f"📈 正费率: {len([f for f in funding_list if f['funding_rate'] > 0])}个\n"
    message += f"📉 负费率: {len([f for f in funding_list if f['funding_rate'] < 0])}个\n"
    message += f"📊 总计: {len(funding_list)}个品种\n\n"
    
    message += "💡 套利策略:\n"
    message += "🔥 正费率 → 现货买入 + 合约做空 收资金费\n"
    message += "❄️ 负费率 → 现货做空 + 合约做多 收资金费"
    
    return message


async def send_telegram_message(message: str) -> bool:
    """发送Telegram消息"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("⚠️ Telegram配置未设置，跳过推送")
        return False
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=data, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    print("✅ 已发送到Telegram")
                    return True
                else:
                    print(f"❌ Telegram发送失败: {resp.status}")
    except Exception as e:
        print(f"❌ Telegram错误: {e}")
    return False


async def main():
    """主函数"""
    print("📡 正在从CoinGlass获取资金费率数据...")
    
    # 获取数据
    funding_data = await fetch_coinglass_funding()
    
    if not funding_data:
        print("❌ 未能获取到资金费率数据")
        return
    
    print(f"✅ 获取到 {len(funding_data)} 条资金费率数据")
    
    # 格式化消息
    message = format_funding_message(funding_data)
    print("\n" + message)
    
    # 发送到Telegram
    await send_telegram_message(message)


if __name__ == "__main__":
    asyncio.run(main())
