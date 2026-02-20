# Crypto Monitor

虚拟货币监控系统，支持多种加密货币数据源的实时监控，包括：
- 资金费率监控
- 大宗商品监控
- 每日报告推送
- Telegram/WhatsApp 通知

## 目录结构

```
crypto-monitor/
├── src/              # 源代码
├── scripts/          # 监控脚本
├── config/           # 配置文件
├── cron/             # 定时任务配置
├── docs/             # 文档
├── README.md
├── requirements.txt
└── .gitignore
```

## 安装

```bash
# 安装Node.js依赖
npm install

# 或使用Python脚本
pip install -r requirements.txt
```

## 配置

1. 复制配置文件并修改：
```bash
cp config/api_config.yaml.example config/api_config.yaml
```

2. 设置环境变量或修改配置文件

## 使用方法

```bash
# 启动监控
python scripts/crypto_monitor.py

# 发送每日报告
python scripts/send_daily_report.py
```

## 功能

- ✅ 资金费率监控
- ✅ 大宗商品价格监控
- ✅ Telegram 通知
- ✅ WhatsApp 通知
- ✅ 每日报告生成
- ✅ API 代理支持 (worker.js)

## License

MIT
