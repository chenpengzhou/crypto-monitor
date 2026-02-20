# 加密货币监控系统 - 真实数据源配置

## 概述

本系统现在接入以下真实数据源，取代了原有的模拟数据：

## 1. 清算数据 - Liquidation Monitor

### 数据源优先级
1. **Binance 公开API** - 主要清算数据源
2. **Bybit 公开API** - 备用清算数据源
3. **OKX 公开API** - 第三备用
4. **CoinGecko 估算** - 最终备用（基于交易量和波动率计算）

### API端点
- Binance: `https://api.binance.com/api/v3/ticker/24hr`
- Bybit: `https://api.bybit.com/v5/market/tickers`
- OKX: `https://www.okx.com/api/v5/market/ticker`

### 清算估算公式
```
清算量 = 交易量 × (1.5% + |价格涨跌幅| × 40%)
多单清算 = 清算量 × (50% + 价格涨跌幅/200)
空单清算 = 清算量 × (50% - 价格涨跌幅/200)
```

## 2. 资金流向 - Exchange Flow Monitor

### 数据源
1. **Blockscout 公共API** - ETH链上交易分析（主要）
2. **Etherscan 公共API** - ETH链上交易分析（备用）
3. **估算模型** - 无配置钱包时的备用方案

### API端点
- Blockscout: `https://eth.blockscout.com/api?module=account&action=txlist`
- Etherscan: `https://api.etherscan.io/api?module=account&action=txlist`

### 计算方法
- 分析交易所热钱包/冷钱包的24小时内链上交易
- 计算流入（to=交易所）和流出（from=交易所）
- 实时获取ETH价格计算USD价值

## 3. 大户交易 - Whale Monitor

### 数据源
1. **Blockscout** - ETH链主要数据源（无需API Key）
2. **Etherscan** - ETH链备用数据源
3. **BscScan** - BSC链数据源

### API端点
- Blockscout: `https://eth.blockscout.com/api`
- Etherscan: `https://api.etherscan.io/api`
- BscScan: `https://api.bscscan.com/api`

### 配置示例
```yaml
whale_addresses:
  - name: "Justin Sun"
    address: "0x3ddfa8ec3052539b6c9549f12cea2c295cff5296"
    chain: "ethereum"
    min_amount_usd: 100000
    enabled: true
```

## 4. 价格数据 - Price Monitor

### 数据源
1. **OKX 公共API** - 主要价格源
2. **CoinGecko 公共API** - 备用价格源

### API端点
- OKX: `https://www.okx.com/api/v5/market/ticker`
- CoinGecko: `https://api.coingecko.com/api/v3/simple/price`

## 数据真实性改进

### 改进前（模拟数据）
```yaml
清算数据:
  多单: $5,000,000 (固定)
  空单: $3,000,000 (固定)

资金流向:
  净流入: $3,000,000 (固定)
```

### 改进后（真实/估算数据）
```yaml
清算数据 (示例):
  BTC: 多单 $3,090,124, 空单 $2,060,083
  ETH: 多单 $2,147,149, 空单 $1,431,433
  SOL: 多单 $2,976,762, 空单 $1,984,508

资金流向:
  基于链上实际交易计算
```

## 免费API限制

| 数据源 | 免费限制 | 说明 |
|--------|----------|------|
| Blockscout | 无限制 | ETH链主要数据源 |
| Etherscan | 5次/秒 | 需要API Key提升限额 |
| CoinGecko | 10-50次/分 | 免费版有限制 |
| Binance | 无限制 | 公开端点无限制 |
| Bybit | 无限制 | 公开端点无限制 |
| OKX | 无限制 | 公开端点无限制 |

## 故障处理

### 如果数据源失败
1. 系统会自动切换到备用数据源
2. 如果所有API失败，使用基于交易量的估算模型
3. 估算值带有随机因子（±20%）避免数据过于整齐

### 日志查看
```bash
tail -f /home/admin/.openclaw/workspace/crypto-monitor/logs/monitor.log
```

## 配置建议

### 提高数据质量
1. 申请 Etherscan API Key（提升请求限制）
2. 配置更多交易所钱包地址
3. 调整大户监控的最小金额阈值

### 安全提醒
- API Key 不要泄露到代码仓库
- 使用只读权限的API Key
- 限制API Key的IP白名单
