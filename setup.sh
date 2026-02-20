#!/bin/bash
# 加密货币监控系统 - 安装脚本

echo "🚀 加密货币监控系统安装"
echo "========================"

# 检查Python版本
python3 --version || { echo "❌ 需要 Python 3.8+"; exit 1; }

# 创建必要目录
mkdir -p logs reports

# 安装依赖
echo "📦 安装Python依赖..."
pip3 install -r requirements.txt

# 配置文件
if [ ! -f config/api_config.yaml ]; then
    echo "📝 创建配置文件..."
    cp config/api_config.yaml config/api_config.yaml.example
fi

# 设置权限
chmod +x scripts/*.py

echo ""
echo "✅ 安装完成！"
echo ""
echo "📌 接下来需要："
echo "   1. 申请交易所 API（见 docs/API_SETUP.md）"
echo "   2. 编辑 config/api_config.yaml 填入API密钥"
echo "   3. 配置 WhatsApp 目标号码"
echo "   4. 设置 cron 定时任务: crontab cron/crypto-monitor"
echo "   5. 运行测试: python3 scripts/monitor_base.py"
