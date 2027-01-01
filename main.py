import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AI MONEY LAB A股交易研究台", version="4.0-web-preview")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET","POST"], allow_headers=["*"])
WEB = Path(__file__).resolve().parent / "frontend" / "index.html"

AGENTS = [
("市场扫描","监测全市场快照与成交额"),("股票筛选","按流动性、涨跌幅和风险标签过滤"),
("技术分析","趋势、均线、动量和量能"),("消息分析","新闻与公告核验（尚未接入）"),
("仓位管理","风险预算与单票上限"),("风险控制","价格异常、跌幅与仓位限制"),
("模拟执行","模拟交易架构（未开放下单）"),("日志复盘","记录事件与复盘数据"),
("Warren Buffett","护城河、资本回报、长期竞争优势"),("Charlie Munger","逆向思考、激励机制、认知偏差"),
("Benjamin Graham","安全边际、资产负债表、估值纪律"),("Peter Lynch","业务可理解性、成长与估值匹配"),
("Cathie Wood","颠覆式创新、长期技术渗透"),("Michael Burry","脆弱性、资产质量与拥挤交易"),
("Bill Ackman","催化剂、治理、资本配置"),("Nassim Taleb","尾部风险、脆弱性与反脆弱性"),
("Stanley Druckenmiller","宏观流动性、趋势与风险回报"),("George Soros","反身性、预期差与市场叙事"),
("Howard Marks","周期、风险定价、第二层思维")
]
PROJECTS = [
("AI Hedge Fund","https://github.com/virattt/ai-hedge-fund","投资视角与组合分析"),
("TradingAgents","https://github.com/TauricResearch/TradingAgents","多智能体研究与多空辩论"),
("Vibe-Trading","https://github.com/HKUDS/Vibe-Trading","A股研究、因子实验与回测"),
("OpenBB","https://github.com/OpenBB-finance/OpenBB","金融数据平台与API"),
("Anthropic Financial Services","https://github.com/anthropics/financial-services","金融研究工作流"),
("gs-quant","https://github.com/goldmansachs/gs-quant","量化分析与金融计算"),
("Jane Street Agent Skills","https://github.com/janestreet/agent_skills","Agent技能参考"),
("Qlib","https://github.com/microsoft/qlib","量化研究、因子与回测"),
("Kronos","https://github.com/shiyu-coder/Kronos","金融时间序列模型研究"),
("NOFX","https://github.com/NoFxAiOS/nofx","交易执行架构参考")
]

@app.get("/health")
def health():
    return {"status":"ok","version":"4.0-web-preview","mode":"research_only"}

@app.get("/api/dashboard")
def dashboard():
    return {"mode":"研究/演示模式","cash":150000,"equity":150000,"trade_count":0,
            "market_status":"点击刷新行情","notice":"演示账户数值，不是券商账户；当前不开放下单。"}

@app.get("/api/agents")
def agents():
    return [{"name":n,"mandate":m,"status":"角色框架已建立；尚未连接独立AI模型"} for n,m in AGENTS]

@app.get("/api/committee")
def committee():
    return {"count":len(AGENTS),"items":agents(),"connected_models":0,
            "note":"角色清单不代表19个独立模型已运行。"}

@app.get("/api/integrations")
def integrations():
    return {"count":len(PROJECTS),"items":[{"name":n,"repo":u,"role":r,"status":"待审查与接入"} for n,u,r in PROJECTS],
            "note":"此处是项目目录，不代表第三方项目已安装、连通或验证。"}

@app.get("/api/execution/status")
def execution_status():
    return {"enabled":False,"broker_connected":False,"human_approval_required":True,
            "reason":"实盘通道未开发；当前网页仅供研究查看，不连接券商。"}

@app.get("/api/market")
def market():
    try:
        import akshare as ak
        df = ak.stock_zh_a_spot_em()
        cols = ["代码","名称","最新价","涨跌幅","成交额","换手率"]
        df = df[[c for c in cols if c in df.columns]].head(30)
        rows = df.where(df.notna(), None).to_dict(orient="records")
        return {"source":"AKShare公共行情接口","delayed_or_limited":True,"items":rows,
                "notice":"公共行情可能延迟、限流或不可用；请以正规行情终端核验。"}
    except Exception as e:
        return {"source":"AKShare公共行情接口","delayed_or_limited":True,"items":[],
                "notice":"行情接口暂不可用，请稍后重试。","error_type":type(e).__name__}

@app.get("/", include_in_schema=False)
def home():
    if not WEB.exists():
        raise HTTPException(503,"前端文件未部署")
    return FileResponse(WEB)
