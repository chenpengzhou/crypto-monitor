// Cloudflare Worker - 加密货币API中转
// 部署地址: https://your-worker.sub.workers.dev

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;
    
    // CORS headers
    const corsHeaders = {
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "GET, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
    };
    
    // Handle OPTIONS
    if (request.method === "OPTIONS") {
      return new Response(null, { headers: corsHeaders });
    }
    
    // 路由分发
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
    
    // 默认返回帮助信息
    return new Response(JSON.stringify({
      message: "Crypto API Proxy",
      routes: {
        "/binance/*": "Binance Spot API",
        "/binance-futures/*": "Binance Futures API",
        "/bybit/*": "Bybit API",
        "/okx/*": "OKX API"
      },
      example: {
        "funding rate": "/binance-futures/fapi/v1/fundingRate?symbol=BTCUSDT&limit=1"
      }
    }, null, 2), {
      headers: { ...corsHeaders, "Content-Type": "application/json" }
    });
  }
};

async function proxyRequest(targetBase, request, corsHeaders) {
  const url = new URL(request.url);
  const path = url.pathname.replace(/^\/(binance|binance-futures|bybit|okx)/, "");
  const query = url.search;
  
  const targetUrl = `${targetBase}${path}${query}`;
  
  try {
    const response = await fetch(targetUrl, {
      method: request.method,
      headers: {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
      }
    });
    
    const data = await response.json();
    
    return new Response(JSON.stringify(data), {
      status: response.status,
      headers: { ...corsHeaders, "Content-Type": "application/json" }
    });
  } catch (error) {
    return new Response(JSON.stringify({
      error: error.message
    }), {
      status: 500,
      headers: { ...corsHeaders, "Content-Type": "application/json" }
    });
  }
}
