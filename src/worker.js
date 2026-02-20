// Cloudflare Worker - 加密货币和大宗商品API中转
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;
    
    const corsHeaders = {
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "GET, OPTIONS",
    };
    
    if (request.method === "OPTIONS") {
      return new Response(null, { headers: corsHeaders });
    }
    
    // 加密货币API
    if (path.startsWith("/binance")) {
      return proxyRequest("https://api.binance.com", request, corsHeaders);
    }
    if (path.startsWith("/binance-futures")) {
      return proxyRequest("https://fapi.binance.com", request, corsHeaders);
    }
    if (path.startsWith("/bybit")) {
      return proxyRequest("https://api.bybit.com", request, corsHeaders);
    }
    if (path.startsWith("/okx")) {
      return proxyRequest("https://www.okx.com", request, corsHeaders);
    }
    
    // 大宗商品API - Yahoo Finance
    if (path.startsWith("/yahoo-finance")) {
      const symbol = url.searchParams.get("symbol") || "GC=F";
      const yahooUrl = `https://query1.finance.yahoo.com/v8/finance/chart/${symbol}`;
      return proxyRequest(yahooUrl, request, corsHeaders);
    }
    
    // 大宗商品API - 新浪财经
    if (path.startsWith("/sina")) {
      return proxySina(request, corsHeaders);
    }
    
    return new Response(JSON.stringify({
      message: "Crypto & Commodity API Proxy",
      routes: {
        "/binance/*": "Binance Spot",
        "/binance-futures/*": "Binance Futures",
        "/bybit/*": "Bybit",
        "/okx/*": "OKX",
        "/yahoo-finance?symbol=GC=F": "Gold (Yahoo Finance)",
        "/yahoo-finance?symbol=SI=F": "Silver (Yahoo Finance)",
        "/yahoo-finance?symbol=CL=F": "Crude Oil (Yahoo Finance)"
      },
      example: {
        "BTC price": "/binance-futures/fapi/v1/ticker/24hr?symbol=BTCUSDT",
        "Gold price": "/yahoo-finance?symbol=GC=F"
      }
    }), { headers: { ...corsHeaders, "Content-Type": "application/json" } });
  }
};

async function proxyRequest(targetBase, request, corsHeaders) {
  const url = new URL(request.url);
  const path = url.pathname.replace(/^\/(binance|binance-futures|bybit|okx|yahoo-finance)/, "");
  const targetUrl = `${targetBase}${path}${url.search}`;
  
  try {
    const response = await fetch(targetUrl);
    const data = await response.json();
    return new Response(JSON.stringify(data), { headers: { ...corsHeaders, "Content-Type": "application/json" } });
  } catch (error) {
    return new Response(JSON.stringify({ error: error.message }), { status: 500, headers: { ...corsHeaders, "Content-Type": "application/json" } });
  }
}

async function proxySina(request, corsHeaders) {
  // 新浪财经大宗商品API
  const url = new URL(request.url);
  const commodities = {
    "gold": "https://finance.sina.com.cn/realstock/company/shfe_gold/nc.shtml",
    "silver": "https://finance.sina.com.cn/realstock/company/shfe_silver/nc.shtml",
    "copper": "https://finance.sina.com.cn/realstock/company/shfe_cu/nc.shtml",
    "oil": "https://finance.sina.com.cn/realstock/company/ine_sc/nc.shtml"
  };
  
  const type = url.searchParams.get("type") || "gold";
  const targetUrl = commodities[type] || commodities["gold"];
  
  try {
    const response = await fetch(targetUrl);
    const html = await response.text();
    
    // 提取价格
    const priceMatch = html.match(/[\$￥]?([\d,]+\.?\d*)/);
    const price = priceMatch ? priceMatch[1] : "N/A";
    
    return new Response(JSON.stringify({
      type: type,
      price: price,
      source: "sina"
    }), { headers: { ...corsHeaders, "Content-Type": "application/json" } });
  } catch (error) {
    return new Response(JSON.stringify({ error: error.message }), { status: 500, headers: { ...corsHeaders, "Content-Type": "application/json" } });
  }
}
