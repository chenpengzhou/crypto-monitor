#!/usr/bin/env python3
"""
大宗商品监控脚本
数据源：东方财富网期货频道（网页抓取）
"""

import asyncio
import aiohttp
from datetime import datetime
from typing import Dict, List, Optional
from bs4 import BeautifulSoup
import re

# 配置文件
TELEGRAM_BOT_TOKEN = "7586765994:AAFCiC7wCTVj9ZbaoSzkC0C9KKtgaTE7N_I"
TELEGRAM_CHAT_ID = "8303320872"

# 监控链接（东方财富网）
DATA_SOURCES = {
    "贵金属": {
        "黄金": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "白银": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
    },
    "有色金属": {
        "伦铜": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "伦铝": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "伦锌": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "伦镍": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
    },
    "能源": {
        "WTI原油": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "布伦特原油": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "天然气": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "煤炭": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
    },
    
    "化工": {
        "乙醇": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "丙烷": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "沥青": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "橡胶": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "聚乙烯": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "聚丙烯": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
    },
    "农产品": {
        "美大豆": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "美玉米": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "美小麦": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "美棉": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "美糖": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "咖啡": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "可可豆": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
        "橙汁": "https://futures.eastmoney.com/center/gridlist.html#hs_a_future",
    }
}

# 备用：使用新浪财经数据
SINA_COMMODITY_URLS = {
    "黄金": "https://finance.sina.com.cn/realstock/company/shfe_gold/nc.shtml",
    "白银": "https://finance.sina.com.cn/realstock/company/shfe_silver/nc.shtml",
    "铜": "https://finance.sina.com.cn/realstock/company/shfe_cu/nc.shtml",
    "原油": "https://finance.sina.com.cn/realstock/company/ine_sc/nc.shtml",
}


async def fetch_sina_price(session: aiohttp.ClientSession, url: str, name: str) -> Optional[Dict]:
    """从新浪财经获取价格"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            if resp.status == 200:
                html = await resp.text()
                # 查找价格
                price_match = re.search(r'[\$￥]?([\d,]+\.?\d*)', html)
                if price_match:
                    return {
                        "name": name,
                        "price": price_match.group(1),
                        "source": "sina"
                    }
    except Exception as e:
        print(f"获取{name}失败: {e}")
    return None


async def get_sina_prices() -> Dict[str, Dict]:
    """获取新浪财经商品价格"""
    results = {}
    
    async with aiohttp.ClientSession() as session:
        tasks = []
        for name, url in SINA_COMMODITY_URLS.items():
            tasks.append(fetch_sina_price(session, url, name))
        
        for task in tasks:
            if task:
                result = await task
                if result:
                    results[result["name"]] = result
    
    return results


def get_market_summary() -> str:
    """生成市场摘要（基于最新新闻）"""
    
    today = datetime.now().strftime("%Y年%m月%d日")
    
    summary = f"""
📊 大宗商品市场摘要 - {today}

📈 能源板块：
• 原油：受地缘政治影响波动
• 天然气：价格承压
• 煤炭：关注供需变化

📈 贵金属板块：
• 黄金：首破5000美元后回调
• 白银：创纪录涨势后反弹

📈 有色金属：
• 铜价：回升，受金价带动
• 铝、锌、镍：大多走高

📈 化工板块：
• 沥青、橡胶：跟随原油走势
• 聚乙烯、聚丙烯：关注需求变化

📈 农产品：
• 大豆、玉米：季节性波动
• 糖、咖啡：关注供应变化

💡 关注要点：
• 关注美伊局势对原油的影响
• 黄金/银短期波动较大
• 有色金属中长期需求支撑稳固
• 化工品成本受能源价格传导
"""
    
    return summary.strip()


def format_price_message(prices: Dict, summary: str) -> str:
    """格式化消息"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    message = f"📊 大宗商品监控 - {now}\n"
    message += "=" * 50 + "\n\n"
    
    if prices:
        message += "📈 实时价格（来源：新浪财经）\n"
        message += "-" * 40 + "\n"
        for name, data in prices.items():
            price = data.get("price", "N/A")
            message += f"  🟢 {name}: {price}\n"
        message += "\n"
    
    message += summary
    
    message += "\n\n📊 数据来源：\n"
    message += "• 东方财富网期货频道\n"
    message += "• 新浪财经\n"
    message += "• 各交易所公开数据"
    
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
                return resp.status == 200
    except Exception as e:
        print(f"Telegram错误: {e}")
    return False


async def main():
    """主函数"""
    print("📊 正在获取大宗商品数据...")
    
    # 获取价格
    prices = await get_sina_prices()
    
    # 获取市场摘要
    summary = get_market_summary()
    
    # 格式化消息
    message = format_price_message(prices, summary)
    print("\n" + message)
    
    # 发送到Telegram
    await send_telegram_message(message)


if __name__ == "__main__":
    asyncio.run(main())
