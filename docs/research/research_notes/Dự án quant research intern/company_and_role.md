# Company and role context: "Quant Research Intern - HCM" (job poster: Bao Huynh, "Founder Saphabot")

Research date: 2026-12-16. Method: web search (EN + VI), direct fetches, and the public GitHub API. The pasted LinkedIn job text does not include the employer's company field, so "who is hiring" is partly inferred (see Q1 Gaps).

## Q1. What is Saphabot, and who is the job poster?

### Takeaway
Saphabot has almost no public web presence. There is no indexed website, news, LinkedIn page or Facebook page, and saphabot.com/.ai/.vn/.me do not resolve. Public GitHub, though, ties the name to one HCMC engineer, "Alex / King Huynh" (GitHub `huynhbaoking112`), who signs as "Founder Detech.AI and Saphabot.me". In 2026 his work moved from e-commerce AI chat to an **AI agent for Vietnamese stock trading** (RecapAI, which uses vnstock and has a backtest module). He also wrote a Vietnamese research note on **Markov chains for HOSE/HNX/UPCoM cash equities**, and from Nov to Dec 2026 he has been publishing releases for **XNO** (GitHub org `vn-fin`), an HCMC quant and AI stock platform. Best guess: Saphabot is his personal AI product brand, and the intern role is probably tied to XNO or to his Vietnam-stock AI work. Confidence is medium.

### Cited Findings
**Saphabot itself**
- Searches for "Saphabot", "Sapha bot" and "saphabot.com" in English and Vietnamese return no matching company, product, news item or LinkedIn company page. Results are unrelated namesakes like SapphoBot and SapoBot. — [Web search results, e.g. SapphoBot itch.io](https://cagelab.itch.io/sapphobot)
- saphabot.com, saphabot.ai and saphabot.vn return DNS "ENOTFOUND". saphabot.me, saphabot.io and saphabot.net did not respond (checked 2026-12-16). — direct fetch attempts; no URL to cite
- A GitHub **organization** named `SaphaBot` exists. It was created 2025-07-14, has 0 public repos, and has no name, bio or website. — [github.com/SaphaBot](https://github.com/SaphaBot)
- GitHub user `huynhbaoking112` added a CNAME file "for custom domain (saphabot.me)" on 2025-06-25. — [commit 3d689b0](https://github.com/huynhbaoking112/huynhbaoking112.github.io/commit/3d689b09300dddcb6607707a7778c3a58080f62d)
- The same user's profile README commit of 2026-01-11 has the commit message "Saphabot". — [commit e304af5](https://github.com/huynhbaoking112/huynhbaoking112/commit/e304af5015bca1c0c59976eb9e1cdf0b5adee1b3)
- A design doc signs its author as "King Huynh ( Alex Huynh - Founder Detech.AI and Saphabot.me )". The doc is "Design: Adaptive RAG" in org `ba3-studio-sihub`, repo created 2025-11-20. — [ba3-studio-sihub/AI_SERVICE docs/system_design.md](https://github.com/ba3-studio-sihub/AI_SERVICE/blob/HEAD/docs/system_design.md)
- The default system prompt in his agent backends reads: "You are a Saphabot AI. You can help users with various tasks and answer their questions." It also mentions a calculator tool. — [ai-for-war/warmind_ai default_agent.py](https://github.com/ai-for-war/warmind_ai/blob/HEAD/app/prompts/system/default_agent.py); same text in [huynhbaoking112/KIRO_HACKATHON](https://github.com/huynhbaoking112/KIRO_HACKATHON)
- `Sapha_frontend` (last updated 2025-08-21) is a React/Vite admin template. Its nav labels are Vietnamese: "Tổng quan / Người dùng / Sản phẩm / Đơn hàng" (overview, users, products, orders). It shows e-commerce admin scaffolding with nothing trading-related. — [huynhbaoking112/Sapha_frontend](https://github.com/huynhbaoking112/Sapha_frontend)

**Identity link between the LinkedIn poster and the GitHub account (inference support)**
- GitHub `huynhbaoking112`: display name "Alex Huynh", bio "Software engineer | AI engineer", location "Ho Chi Minh", 135 public repos, account created 2022-12. The LinkedIn headline is "Founder Saphabot | AI Engineer | Software Engineer". — [github.com/huynhbaoking112](https://github.com/huynhbaoking112)
- The profile README describes "KING HUYNH ... Software Engineer | AI Developer | Computer Vision". It lists Python, TypeScript, Go and Dart, plus OpenCV, TensorFlow, PyTorch and LangChain. — [profile README commit](https://github.com/huynhbaoking112/huynhbaoking112/commit/e304af5015bca1c0c59976eb9e1cdf0b5adee1b3)
- Repo history shows a broad SWE/AI profile. It includes Go system design (SUPER_GOLANG, RabbitMQ/Kafka), computer vision with YOLOv8 (2024), blockchain toys (2024), Flutter, and from 2025 to 2026 LLM agents, Kiro/Cursor spec-driven development and "LSTM_Model_iot_anomaly". — [repo list](https://github.com/huynhbaoking112?tab=repositories)

**His Vietnam-stock AI product (RecapAI / warmind_ai)**
- README banner: "RecapAI - AI Agent for Vietnam Stock Trading". The backend uses FastAPI, Socket.IO, MongoDB, Redis, LangChain and LangGraph. Features include "Stock-agent conversations ... specialist subagent delegation", "Stock catalog, company data, financial reports, price history, intraday data, watchlists, research reports, schedules, and backtests", and "vnstock for Vietnam stock market data". — [ai-for-war/warmind_ai README](https://github.com/ai-for-war/warmind_ai)
- `huynhbaoking112` is the only contributor, with 395 commits. The repo was created 2026-03-02 and last pushed 2026-05-11. Commits move LLMs to "gpt-5.4-mini" and add a fundamental-analyst agent ("king/feat/fun_agent"). — [warmind_ai contributors/commits](https://github.com/ai-for-war/warmind_ai/commits)
- Agent roster: `stock_agent`, `stock_research_agent`, `technical_analyst` (with `tools/backtest.py` and `compute_indicators.py`), `fundamental_analyst` (balance sheet, cash flow, ratios), `event_analyst`, `data_agent`. Nothing in the repo covers derivatives, VN30F, crypto or futures (0 path matches). — [warmind_ai repo tree](https://github.com/ai-for-war/warmind_ai/tree/HEAD/app/agents/implementations)
- The backtest schema is narrow: `BacktestTimeframe = Literal["1D"]`, templates `"buy_and_hold" | "sma_crossover" | "ichimoku_cloud"`, `long_only`, `all_in` sizing, `next_open` execution, default capital 100,000,000 (VND). — [backtest.py schema](https://github.com/ai-for-war/warmind_ai/blob/HEAD/app/domain/schemas/backtest.py)
- The engine and metrics files have no fee, commission, tax, slippage or Sharpe logic (grep found 0 hits). The metrics are total return, annualized return, max drawdown, win rate, profit factor, average win/loss and expectancy. Shares are bought with `int(cash // bar.open)`, with no 100-share lot rounding. — [engine.py](https://github.com/ai-for-war/warmind_ai/blob/HEAD/app/services/backtest/engine.py), [metrics.py](https://github.com/ai-for-war/warmind_ai/blob/HEAD/app/services/backtest/metrics.py)
- The same codebase's `doc/strategy.md` is an "AI Features Strategy - E-commerce Analytics Platform" for Shopee/Lazada/Tiki shop owners. That points to a pivot from e-commerce AI to stock AI. — [doc/strategy.md](https://github.com/ai-for-war/warmind_ai/blob/HEAD/doc/strategy.md)

**His quant research note (May 2026), the strongest signal of what he values**
- Repo `Quant-trading` (created 2026-05-16, last commit 2026-05-30: "Áp dụng Markov Chain cho chứng khoán Việt Nam", i.e. "Applying Markov chains to Vietnamese stocks"). It holds a Vietnamese translation of Roh Onchain's "How To Use Markov Chains To Win Every Single Trade" (regime states, transition matrix, multi-step forecasting, walk-forward backtest, HMM) plus a Vietnam adaptation. — [huynhbaoking112/Quant-trading](https://github.com/huynhbaoking112/Quant-trading)
- Scope is stated explicitly: "Phạm vi chỉ là **chứng khoán cơ sở** trên HOSE, HNX và UPCoM, không áp dụng cho phái sinh" ("cash equities on HOSE, HNX and UPCoM only, not derivatives"). Suggested universe: VN30 and large caps such as VCB, TCB, MBB, SSI, VND, HPG, MWG, FPT, VHM. — [VN Markov README](https://github.com/huynhbaoking112/Quant-trading/blob/main/How%20To%20Use%20Markov%20Chains%20To%20Win%20Every%20Single%20Trade/README.md)
- The same note lists data needs: `date, ticker, open, high, low, close, volume`, plus adjusted close, value traded, market cap, free float, sector and VNINDEX. It says to adjust for dividends and splits and to watch ex-rights dates. — same source
- On walk-forward testing: "Không được build ma trận bằng toàn bộ dữ liệu rồi test lại trên cùng dữ liệu. Cách đó gây lookahead bias" ("Do not build the matrix on the full dataset and then test on the same data; that causes lookahead bias"). The scheme is a 250-session rolling train window, signal on session 251, slide by one. — same source
- Liquidity filter: "value_traded_MA20 >= 20 tỷ VND/ngày" (20-day average traded value of at least 20 billion VND per day). Execution advice: prefer limit orders, and beware of being unable to exit after limit-up sessions. — same source
- His list of "common mistakes" (13. Các lỗi thường gặp) covers: too little data per ticker; too many states; forgetting dividend and split adjustments; lookahead bias; "Không tính phí, thuế, trượt giá" (ignoring fees, taxes and slippage); uncalibrated probabilities; one matrix for all regimes; ignoring liquidity and exit; generalizing from a few tickers; and using a Markov chain without trend, volume or regime filters. — same source
- His roadmap runs: Phase 1 is daily data for VN30/VN100, states, labels and walk-forward. Phase 2 adds volume state, MA20/MA50 trend and a VNINDEX filter. Phase 3 adds probability calibration, ranking stocks by score, position sizing and execution cost. Phase 4 is 1–2 months of paper trading. — same source

**Interests visible from GitHub stars**
- His starred repos include TauricResearch/TradingAgents, HKUDS/AI-Trader, HKUDS/Vibe-Trading, ValueCell-ai/valuecell (multi-agent finance), shiyu-coder/Kronos ("A Foundation Model for the Language of Financial Markets"), QuantConnect/Lean and awesome-open-source-trading. — [stars](https://github.com/huynhbaoking112?tab=stars)

**XNO connection (current, Nov–Dec 2026)**
- He published every release of `vn-fin/xnoaegis-cli` (cli-0.1.0 on 2026-11-30 through cli-1.0.0 on 2026-12-14). GitHub org `vn-fin` has the display name "XNO" and was created 2025-02. The CLI connects coding agents (Claude Code, Cursor, Codex) to an "XNO Aegis" project for telemetry, which is AI-engineering work rather than quant work. — [vn-fin/xnoaegis-cli releases](https://github.com/vn-fin/xnoaegis-cli/releases), [github.com/vn-fin](https://github.com/vn-fin)
- Other `vn-fin` repos: `xnobrain-runtime` ("Open-source platform for building, deploying, and managing AI agents", updated 2026-11), `xnoquant` (TypeScript), `xno`, `xpb`, `xno_deployment_workflows`. — [github.com/vn-fin](https://github.com/vn-fin)

**Detech.AI**
- No company named "Detech.AI" was found. The closest match is Detech Digital (Công ty TNHH Detech Công nghệ Số), a Vietnam–Germany IT consultancy with no confirmed link to him. — [Detech Digital landing page](https://detech-digital-landingpage.pages.dev/)

### Inferences
- The LinkedIn poster and GitHub `huynhbaoking112` are very likely the same person, about 85% confidence. Evidence: the Huynh Bao name, the "AI Engineer | Software Engineer" headline matching the GitHub bio, HCMC location, and the self-description "Founder ... Saphabot.me". This is not proven by a direct LinkedIn-to-GitHub link.
- Saphabot looks like a small founder-led brand, possibly a one-person company. Its GitHub org has 0 repos and its domain is dead. It started as a chat/RAG assistant and e-commerce analytics product, then moved toward an AI stock-trading agent in 2026. It does not look like a prop-trading firm or a fund.
- The JD says "Collaborate with Quant, AI and Data teams". That implies an organization with separate quant, AI and data teams, which fits XNO (quant community, AI assistant "Xino", data API) better than a one-person Saphabot. Best guess: the role sits in XNO's orbit, or in a Saphabot product built with or for XNO. Confidence is medium, about 55–60%.
- The poster is an AI and software engineer, not a career quant. His quant writing is careful about lookahead, costs and calibration, but his own production backtester is simple: daily bars, three TA templates, long-only, all-in, no costs, no Sharpe. A candidate who brings a rigorous, VN-realistic research harness would fill a visible gap. Present it as a complement to his work, not as criticism.

### Gaps
- The employer's company name on the LinkedIn posting was not in the pasted text. **The user should open the job and read the company field.** It could say Saphabot, XNO or Finpros, and that changes the emphasis.
- No LinkedIn, Facebook or news page for Saphabot could be fetched. LinkedIn profiles are login-walled.
- I could not tell whether Saphabot is a registered legal entity. Team size is unknown, though GitHub suggests one active engineer.
- It is unknown whether he is employed by XNO, contracts for it, or co-founded it.

## Q2. Which asset class should the candidate's project target?

### Takeaway
Target **Vietnamese listed equities**: HOSE first, with a VN30/VN100 universe, daily bars, data via vnstock or xnoapi. Confidence that the market is Vietnam is high, about 85%. Confidence that cash equities beat VN30F derivatives as the primary choice is medium-high, about 65–70%. An optional **VN30F1M** extension (intraday, long/short) covers the XNO and VN-quant-shop side. Crypto, FX and US equities have weak evidence.

### Cited Findings
- The poster's own quant note is explicitly about Vietnamese cash equities only, "không áp dụng cho phái sinh" (not derivatives), with universe "VN30 hoặc VN100" (VN30 or VN100). — [Quant-trading VN Markov README](https://github.com/huynhbaoking112/Quant-trading/blob/main/How%20To%20Use%20Markov%20Chains%20To%20Win%20Every%20Single%20Trade/README.md)
- His RecapAI product is "AI Agent for Vietnam Stock Trading", uses vnstock, and backtests only "1D" bars, long-only. There is no derivatives, crypto or futures code. — [warmind_ai README](https://github.com/ai-for-war/warmind_ai), [backtest schema](https://github.com/ai-for-war/warmind_ai/blob/HEAD/app/domain/schemas/backtest.py)
- XNO's open-source `xnoapi` covers "cổ phiếu, chỉ số, phái sinh, quỹ mở" (stocks, indices, derivatives, open-end funds), including "VN30F1M, VN30F2M với dữ liệu tần suất cao" (high-frequency data), plus international indices, FX and crypto. It backtests "với cấu trúc phí giao dịch chuẩn thị trường Việt Nam" (with Vietnam's standard fee structure). Built-in metrics: Sharpe, Sortino, Max Drawdown, Win Rate, VaR. — [xno-quant/xnoapi README](https://github.com/xno-quant/xnoapi)
- The xnoapi strategy-evaluation docs show two examples. One is RSI with TP/SL on **VN30F1M 5-minute** bars via `Backtest_Derivates`. The other is MA20/50 long-only on **VIC hourly** bars via `Backtest_Stock(pnl_type='after_fees')`. Reference thresholds given: Sharpe > 1.0, Max DD < 20%, Win rate > 50%, Profit factor > 1.5. — [xnoapi strategy_evaluation](https://xnoapi.readthedocs.io/vi/latest/examples/strategy_evaluation.html)
- XNO's consumer site (xnoquant.com) covers "Vietnamese equities, crypto, forex and global indices, commodities". Products include the AI Xino assistant, XNO Chart, the "Luda" portfolio agent and specialist bots (Radar, Chart, Finance, Scout, Signal, Flow). Address: X-Building, 23 Road 53, Bình Trưng Ward, HCMC. — [xnoquant.com](https://xnoquant.com/)
- XNO's Facebook page describes AI stock analysis, trading signals and "XBot TA", which places orders automatically based on technical analysis. — [facebook.com/xno.official](https://www.facebook.com/xno.official/) (via search snippet; page not fetched)
- Other HCMC quant employers lean toward Vietnamese stocks and derivatives. Finpros calls itself "quỹ Quant Trading đầu tiên tại Việt Nam áp dụng Robot giao dịch tự động" ("the first quant trading fund in Vietnam using automated trading robots"). Algotrade's intern program targets the "Vietnamese stock market". — [TopCV Finpros](https://www.topcv.vn/cong-ty/cong-ty-co-phan-dau-tu-finpros/102749.html) (snippet), [UIT forum Algotrade](https://forum.uit.edu.vn/t/internship-program-algotrade-become-a-one-man-hedge-fund-apprentice/160828)

### Inferences
- Primary: a cross-sectional alpha and factor study on HOSE VN30/VN100 daily data. This matches the JD's "alpha signals, factor analysis", the poster's Markov note and his vnstock stack.
- Secondary or stretch: a short VN30F1M time-series strategy evaluated with xnoapi-style metrics (Sharpe, MDD, win rate, profit factor, after fees). This hedges in case the role belongs to XNO or another VN30F-focused desk.
- Crypto is a weak fit. His 2024 blockchain repos are toys, and the 2026 work is Vietnam-stock focused. Use crypto only if VN data access fails.

### Gaps
- I did not verify that vnstock and xnoapi are free and working on 2026-12-16. xnoapi needs an API key, and vnstock's current licensing tier is unknown.
- Exact VN microstructure parameters (fees, the 0.1% sell tax, T+2 settlement, ±7/10/15% price bands, 100-share lots, VN30F tick and margin) were not sourced here. Another research note should cover them.

## Q3. Vietnamese quant hiring landscape 2025–2026: firms, interview processes, and WorldQuant BRAIN culture

### Takeaway
HCMC quant-intern demand in 2026 comes from three groups. WorldQuant Vietnam is the largest and most process-heavy, and its BRAIN/IQC culture is widespread at Vietnamese universities. Local quant and fintech shops (Finpros, FIN20, Algotrade, LSTF, XNO) ask for Python, probability and statistics, TA plus ML, and backtesting. Interview details for local firms are almost undocumented. The JD's wording ("alpha signals", "factor analysis", "backtesting", "Quant, AI and Data teams") is generic quant vocabulary. It reads closer to the TA+ML style of local shops than to a strict BRAIN alpha-expression setup.

### Cited Findings
**WorldQuant Vietnam (Hanoi/HCMC)**
- A Greenhouse posting for a Quantitative Research Intern (Hanoi or Ho Chi Minh City) was posted 2026-04-06. Duties include "scripting for monitoring and alpha signal analysis". It strongly prefers BS (Hons)/MS/PhD in Math, Physics, CS or Engineering. — [Greenhouse WorldQuant QR Intern](https://job-boards.greenhouse.io/worldquant/jobs/4434997006) (via search snippet; the fetch returned only the job index)
- A "Quantitative Research Intern (LLMs & AI Agents)" listing was removed 2026-09-21. It asked for Python, C++ or Java, valued "Deep learning, LLM, NLP, or prompt engineering", preferred math or programming competitions, and described alphas as "mathematical expressions of data". It offered a 6-month path toward full-time. — [Built In listing](https://builtin.com/job/quantitative-research-intern/3838802)
- The WorldQuant job index lists a "WQBRAIN User Success Specialist, Ho Chi Minh City" role. — [WorldQuant Greenhouse index](https://job-boards.greenhouse.io/worldquant/jobs/4434997006)
- Glassdoor interview reports conflict. One describes a 40-question multiple-choice online test, then three probability-heavy interviews. Another, from HCMC, says the live coding was easy and there were no probability or combinatorics questions. — [Glassdoor WQ QR Intern interviews](https://www.glassdoor.com/Interview/WorldQuant-Quantitative-Research-Intern-Interview-Questions-EI_IE309841.0,10_KO11,39.htm) (via search snippet)
- The BRAIN Research Consultant Program is available in Vietnam. Hitting 10,000 points and reaching Gold may bring an invitation. — [worldquantbrain.com/consultant](https://worldquantbrain.com/consultant)
- IQC 2026 was promoted by Vietnamese universities including NEU, FTU HCMC and Đà Lạt University. NEU listed a registration deadline of 2026-05-14, prizes up to USD 100,000, and possible Research Consultant, intern or full-time paths for top contestants. — [NEU notice](https://nct.neu.edu.vn/post/world-quant-brain-chinh-thuc-mo-dang-ky-cuoc-thi-international-quant-championship-2026), [FTU HCMC notice](https://hcmc.ftu.edu.vn/hoat-dong-ngoai-khoa/international-quant-championship-iqc-2026-chinh-thuc-mo-don-vong-i-co-hoi-vang-cho-sinh-vien-buoc-vao-san-choi-nghien-cuu-tai-chinh-dinh-luong-toan-cau/), [DLU notice](https://cntt.dlu.edu.vn/thong-bao-international-quant-championship-iqc-2026-chinh-thuc-mo-don-vong-i-san-choi-tai-chinh-dinh-luong-toan-cau-danh-cho-sinh-vien-dai-hoc-da-lat/)
- A Vietnamese community list of tech programs includes "Algotrade, WorldQuant BRAIN", and records the BRAIN consultant program as open to Vietnam on a rolling basis. — [techjobs-vn/vn-tech-programs PR #8](https://github.com/techjobs-vn/vn-tech-programs/pull/8)

**Local quant and fintech shops (HCMC)**
- **Finpros** (UIT forum post 2026-09-11, "TTS AI QUANT", an AI quant intern role). Offices: HN, plus HCMC at International Plaza, 343 Phạm Ngũ Lão. Work: "Xây dựng mô hình dự đoán dữ liệu tài chính" (build predictive models for financial data) and "Phát triển & backtest chiến lược kết hợp TA với ML/DL" (develop and backtest strategies combining TA with ML/DL). Requirements: 3rd or 4th year student, Python, math, probability and statistics, basic ML. Pluses: PyTorch DL, time series, backtesting. At least 70% of office hours. — [UIT forum Finpros](https://forum.uit.edu.vn/t/binh-thach-hcm-tuyen-dung-tts-ai-quant/164058)
- TopCV lists Finpros's AI Quant Research Intern pay as about 3–10M VND per month. — [TopCV job](https://www.topcv.vn/viec-lam/ai-quant-research-intern/1334142.html) (via search snippet; page returned 403)
- **FIN20** (HCMC), Trading Analyst – Quant Research intern or staff for 2026, building and testing quant strategies. Listed at 8–12M VND plus project bonus. Sources disagree on pay. — [123job FIN20 2026](https://123job.vn/viec-lam/hcm-cong-ty-fin20-tuyen-dung-thuc-tap-sinh-nhan-vien-trading-analyst-quant-research-full-time-2026-59y7ZwJ8qL)
- **LSTF fund** (District 7): Quantitative Trading Intern, Python and SQL, with Backtrader/Zipline experience preferred. Expired 2026-01-31. — [Joboko LSTF](https://vn.joboko.com/viec-lam-quantitative-trading-intern-python-sql-xvi6232673)
- **Algotrade** (HCMC): a 5-month hybrid "One-Man Hedge Fund Apprentice" internship. Interns follow a "standardized strategy development lifecycle" toward an algorithm "fully compliant with the Plutus Open Source Framework", tested with "live-market simulations". The 2026 intake opened 2026-04-15. — [UIT forum Algotrade](https://forum.uit.edu.vn/t/internship-program-algotrade-become-a-one-man-hedge-fund-apprentice/160828). A 2024 cycle asked for CS/IT students at 20 h per week for 5 months (stale). — [HCMUS FIT](https://www.fit.hcmus.edu.vn/tin-tuc/d/cong-ty-algotrade-tuyen-thuc-tap-sinh-nganh-giao-dich-thuat-toan)
- **XNO Quant** runs a community and workshops, for example "Workshop AI & Quant Trading" at RMIT University on 2025-10-01, and a webinar series with public code (webinar 3 on 2025-11-15). The speaker example is "ThS. Ngô Hiền Dương – Chuyên gia AI trong Đầu tư Định lượng" (an AI expert in quantitative investing), and user `ngohienduong` contributes to xnoapi. — [xno-quant/xno-quant README](https://github.com/xno-quant/xno-quant), [webinar-sharing-resourses](https://github.com/xno-quant/webinar-sharing-resourses), [xnoapi contributors](https://github.com/xno-quant/xnoapi)

### Inferences
- The JD's "Strong academic performance ... achievements in mathematics, computer science or programming competitions" and "C++" mirror WorldQuant intern ads almost word for word. It may have been adapted from a WorldQuant template. Its responsibilities ("factor analysis", "statistical methods, mathematical models and machine learning", "collaborate with Quant, AI and Data teams") fit a hybrid of BRAIN-style alpha research and a local AI-plus-quant product team.
- A BRAIN-style element would be recognizable to Vietnamese quant reviewers: cross-sectional ranked signals, neutralization, IC and turnover, and decay. Many HCMC students have IQC exposure, so a candidate who also shows rigorous out-of-sample testing and costs stands out. Rigor is the differentiator, not the alpha-expression format.
- Local firms (Finpros, XNO) visibly favor "TA + ML/DL + backtest" and Sharpe/MDD/WR/PF scorecards. The project should report those metrics in addition to factor-style IC analysis.

### Gaps
- No public account of Finpros, FIN20, XNO or Algotrade interview steps or take-home tasks was found.
- I could not confirm whether XNO and Finpros are related. The Finpros forum post title says "Bình Thạch, HCM" while XNO's address is in Bình Trưng ward. The similarity is suggestive but unverified.
- I did not verify whether r/quant or QuantNet threads specific to Vietnam exist.
- Salary figures are aggregator snippets and may be stale.

## Q4. What do quant hiring managers want in an intern portfolio project, and what are the red flags?

### Takeaway
Practitioners consistently reward one auditable, honest research project over a high Sharpe number. That means a hypothesis stated before testing, point-in-time data, a strict out-of-sample or walk-forward split, net-of-cost results with turnover, robustness checks (parameter plateaus, subperiods), uncertainty on Sharpe, a reproducible pipeline, and a write-up that ends in a keep-or-kill decision, including failed ideas. The poster's own Markov note lists the same red flags, so meeting them speaks directly to this hiring manager.

### Cited Findings
- "The output is a decision, not a result." "A reviewer should know, in the first two sentences, what you are recommending." The suggested structure is decision, hypothesis, data, method, results, robustness, risks, capacity, then decision again. — [Halley, "The quant research write-up" (2026-08-29)](https://halleytech.substack.com/p/quant-research-writeup-killing-ideas)
- "The single most informative number in the whole write-up is often the ratio of OOS Sharpe to IS Sharpe." Expect "OOS Sharpe to be roughly half of IS Sharpe even for a real edge." — same source
- "Report uncertainty, not point estimates." "A Sharpe without its confidence band is a number, not evidence." — same source
- A real edge shows a broad plateau across parameters, not a spike. Results should hold in most subperiods, and dropping bad subperiods is something a researcher "must never" do. "A signal that correlates 0.85 with your biggest sleeve is usually a kill." — same source
- Reproducibility: a colleague should be able to rerun the work on a clean machine, which catches look-ahead bugs. Kill decisions should be written down as institutional memory. — same source
- Hiring-manager view: test whether candidates can "distinguish a real signal from an artifact in the dataset", ask "Can the candidate recognize data leakage?" and "Do they understand why a backtest may fail out of sample?" "Someone who can explain a failed experiment clearly may reveal more research maturity." Coding tests should match the role, and advanced C++ for a Python researcher "may tell you very little." — [Quants.Space hiring guide (2026-09-01)](https://quants.space/blog/how-to-hire-quant-researchers-a-managers-guide)
- Resume guidance: a strong project has "a measured, honestly-reported result" with stated cost assumptions and out-of-sample validation, and the candidate should be ready to explain the cost model and OOS method. — [QuantVault resume guide 2026](https://quantvault.org/quant-resume-guide.html) (via search snippet)
- One CV guide gives an example bullet format: "Sharpe 0.71 out-of-sample (2020-2024) after 25bps round-trip transaction cost assumptions". This is a format example, not a benchmark. — [FinanceCVCheck AI/quant CV guide](https://www.financecvcheck.com/blog/ai-quant-hedge-fund-cv-guide) (via search snippet; exact attribution among the result set is uncertain)
- "Look-ahead bias ... is the most common bug in student backtests. If your backtest looks amazing, check this first." — [Substack: "Your First Quant Research Project"](https://priyanshupriyank14.substack.com/p/your-first-quant-research-project) (via search snippet; attribution to this exact page not verified)
- The poster's own red-flag list (Vietnamese) includes lookahead bias, "Không tính phí, thuế, trượt giá" (no fees, taxes or slippage), "Tin vào xác suất chưa calibration" (trusting uncalibrated probabilities), one model for all regimes, ignoring liquidity and exits, and generalizing from a few tickers. — [Quant-trading VN Markov README](https://github.com/huynhbaoking112/Quant-trading/blob/main/How%20To%20Use%20Markov%20Chains%20To%20Win%20Every%20Single%20Trade/README.md)
- XNO's docs show a real-world pitfall: an RSI example on VN30F1M ran with `pnl_type="raw"` (no fees) and produced a negative Sharpe (about -2.08). A related "Sharpe improvement" figure is mis-signed because the baseline is negative. — [xnoapi strategy_evaluation](https://xnoapi.readthedocs.io/vi/latest/examples/strategy_evaluation.html)

### Inferences
- Red flags to avoid: Sharpe above about 3 on daily equity data with no explanation; any use of full-sample statistics (scaling, normalization, state matrices) before the test window; same-bar close-to-close fills; survivorship bias from today's VN30 membership; ignoring the sell tax and fees; ignoring price-limit-locked days and T+2 settlement; tuning on the test set; reporting only the best of many signals.
- Most persuasive artifacts: a one-page "decision memo" README; an IS-vs-OOS table; a net-vs-gross equity curve with turnover; a parameter-sensitivity heatmap; a "graveyard" of killed signals; a reproducible `make`/CLI run.

### Gaps
- r/quant threads were not returned by search, so there are no direct Reddit or QuantNet quotes. The sources are practitioner Substacks and recruiter or CV guides, and none comes from a named hiring manager at a top firm.
- No Vietnam-specific hiring-manager statements on intern projects were found.

## Q5. What should the project emphasize to impress this specific hiring team?

### Takeaway
Build a VN-equity alpha research pipeline with an honest, VN-realistic backtester. It should follow the poster's own Markov-note checklist: walk-forward, costs, taxes and slippage, liquidity filter, calibration, and regime filter. Add one ML layer and an optional small AI-agent layer that writes the research memo. The goal is to show rigor that his production backtester lacks and to speak his AI-agent language without letting the AI replace the statistics.

### Cited Findings
- His production backtester is daily-only, uses 3 TA templates, is long-only and all-in, and has no costs or Sharpe. — [warmind_ai backtest schema](https://github.com/ai-for-war/warmind_ai/blob/HEAD/app/domain/schemas/backtest.py), [engine.py](https://github.com/ai-for-war/warmind_ai/blob/HEAD/app/services/backtest/engine.py)
- His research agenda covers regime states (Markov/HMM), probability calibration, ranking stocks by score, VNINDEX regime filters, liquidity of at least 20B VND per day, then position sizing and execution cost. — [Quant-trading VN Markov README](https://github.com/huynhbaoking112/Quant-trading/blob/main/How%20To%20Use%20Markov%20Chains%20To%20Win%20Every%20Single%20Trade/README.md)
- His stack is Python, FastAPI, LangGraph, MongoDB, Redis and vnstock, with OpenSpec, AGENTS.md and Kiro/Cursor spec-driven workflows. — [warmind_ai README and tree](https://github.com/ai-for-war/warmind_ai)
- His starred repos show interest in agentic trading research (TradingAgents, AI-Trader, Vibe-Trading) and financial foundation models (Kronos). — [stars](https://github.com/huynhbaoking112?tab=stars)
- XNO-style scorecard: Sharpe > 1, MDD < 20%, WR > 50%, PF > 1.5, after fees. — [xnoapi docs](https://xnoapi.readthedocs.io/vi/latest/examples/strategy_evaluation.html)

### Inferences
- Must-have: a universe of VN30/VN100 or liquid HOSE stocks with a liquidity filter; daily OHLCV via vnstock (his stack) or xnoapi; adjusted prices; point-in-time membership if possible, or else an explicitly documented survivorship caveat.
- Must-have: about 5–10 hypothesis-driven factors (momentum and short-term reversal, low volatility, volume or turnover shock, distance to price band, liquidity, and fundamental value or quality if feasible). Analyze each with rank IC/ICIR, quantile spreads, decay and turnover. This is "factor analysis" in the JD's sense.
- Must-have: a VN-realistic long-only portfolio backtest (VN shorting is impractical) against VNINDEX/VN30 benchmarks. It needs fees, sell tax, slippage, 100-share lots, T+2 holding constraint and limit-lock handling, with gross-vs-net results and turnover.
- Must-have: a walk-forward or purged out-of-sample split; an IS/OOS Sharpe ratio; bootstrap confidence intervals on Sharpe; a parameter plateau check; subperiod and regime breakdown (VNINDEX above/below MA50, or Markov/HMM states, echoing his note).
- Should-have: ML combination (ridge or LightGBM on factors, purged CV) against an equal-weight baseline, with an honest statement if ML does not beat it out of sample. Calibration plots for any probability output (reliability curve, Brier score), since he names calibration explicitly.
- Should-have: a decision memo README in Halley's structure, plus a "killed ideas" section.
- Nice-to-have, time-boxed: a VN30F1M intraday time-series strategy on xnoapi data evaluated on XNO's scorecard. Store data in DuckDB or SQLite to touch the JD's "SQL" nice-to-have. A small LLM agent (LangGraph, matching his stack) that turns backtest JSON into a VN/EN research memo but cannot change results. This plays to the candidate's AI/RAG background and the poster's agent interests.
- Skip within 2–3 days: C++ (low ROI per the Quants.Space view on role-matched tests), deep learning price prediction, and live trading.
- Tone: in the cover note or README, frame the work as "VN-realistic research harness + alpha study", not as a critique of RecapAI.

### Gaps
- It is unknown whether the team wants daily cross-sectional research (fits the JD's "factor analysis") or intraday VN30F (fits XNO bots). Ask the user to check the company field on LinkedIn or message the poster.
- Data access (vnstock free tier limits, xnoapi key) and historical VN30 constituent lists were not verified here.
