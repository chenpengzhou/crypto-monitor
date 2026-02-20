# API 申请与配置指南

## 1. OKX API 申请

### 步骤：
1. 登录 [OKX官网](https://www.okx.com/)
2. 进入「账户」→ 「API Management」
3. 点击「Create API Key」
4. 填写信息：
   - API Key Name: crypto-monitor
   - Passphrase: 设置一个密码（后面需要用到）
5. 权限设置：
   - ✅ Read (读取权限)
   - ❌ Trade (不需要交易)
   - ❌ Withdraw (不需要提币)
6. 绑定IP（推荐）：限制只能从你的服务器IP访问
7. 保存 API Key、Secret Key 和 Passphrase

### 权限说明：
- 监控只需要 **Read** 权限
- 不要开启 Trade/Withdrawal 权限（安全考虑）

---

## 2. Binance API 申请

### 步骤：
1. 登录 [Binance官网](https://www.binance.com/)
2. 进入「API Management」
3. 点击「Create API Key」
4. 填写标签名称：crypto-monitor
5. 权限设置：
   - ✅ Read Info
   - ❌ Spot & Margin Trading
   - ❌ Withdrawals
6. 绑定IP（推荐）
7. 保存 API Key 和 Secret Key

---

## 3. 链上数据查询（可选）

### Etherscan API（ETH链）
1. 注册 [Etherscan](https://etherscan.io/)
2. 进入「API Keys」→「Add」创建新Key
3. 免费额度足够监控使用

### BscScan API（BSC链）
1. 注册 [BscScan](https://bscscan.com/)
2. 同样方式创建API Key

---

## 4. 配置 API 密钥

编辑 `config/api_config.yaml`：

```yaml
exchanges:
  okx:
    api_key: "你的OKX API Key"
    secret_key: "你的OKX Secret Key"
    passphrase: "你的OKX Passphrase"
    enabled: true  # 改为true启用

  binance:
    api_key: "你的Binance API Key"
    secret_key: "你的Binance Secret Key"
    enabled: true  # 改为true启用
```

---

## ⚠️ 安全提醒

1. **不要分享API密钥** - 任何人拿到都能访问你的账户
2. **限制IP白名单** - 只允许你的服务器IP访问
3. **最小权限原则** - 只开启读取权限
4. **定期更换密钥** - 建议每3个月更换一次
