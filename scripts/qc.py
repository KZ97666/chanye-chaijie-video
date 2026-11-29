#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
qc.py · 口播稿定量质检 V3.6
用法: python3 qc.py <稿子.md> [--tier short|long]
稿子格式: 用 【1 落差】 【2 拆解】 【3 算账】 【4 人】 【5 封顶】 标记段落

V3.4 不涉及任何阈值改动。
段 2 双模式（并列 / 链式）是文档层的结构约定，两种模式的字数占比相同，
脚本无需识别模式——链式型靠"转折间隔"和"带单位数字"两条自动卡住节奏。
==============================
V3.3 四处新增（相对 V3.2，对应「抖音 0→1 手册」并入）：
1. 合规三查（红线）：站外导流词 / 承诺性表述 / 情绪煽动。这三类是抖音封号级，
   与「证券指向」不是一回事——产业稿也可能踩（"资料在主页""稳赚"）。
2. 时长档位：--tier short 走短版五段占比（≤90s 片）。短版允许段 4 为 0
   （家庭账题材常常无人），此时差额并进段 5，不算偏离。
3. 段 3 可复算检查：带单位数字 <3 提示。算账段必须给全参数，观众才能自己复算。
4. 段 5 内容钩检查：无「下期/下次/下一集」提示。结尾用内容钩，不用行为钩。

V3.1 三处改动（相对 V3.0）：
1. 字数退出放行判定。时长不设上限，字数只做时长估算，不判绿黄红。
2. 五段配额改为「比例制」。占比不变，字数自由——850 字和 3000 字用同一套标准。
3. 新增「段落体检」：按信息密度指出最可能注水的一段，替代原来按字数砍段的做法。

V3.2 四处新增（相对 V3.1，对应平台风控）：
1. 首要素判定：指向证券 + 价值判断 + 支撑决策，三者同现即构成证券投资分析。
   脚本抓后两个要素的**语言痕迹**：证券指向词、预测句式、财务归因句式。
2. 证券指向词分硬软两档。硬档红（必须改），软档黄（人判：判断对象是公司还是东西）。
3. 「盈利/估值口径」按次数分档：≤1 绿、2–3 黄、>3 红。视频里出现这类词基本就是跑偏了——它逼出的是产业数字，不是财报数字。
   注意：这与「带单位数字 ≥12/千字」不冲突。它逼的是**换数字的种类**，不是砍数字。
4. 新增「段 5 专项扫描」。段 5 是判断落点，也是判罚落点——单独扫一遍。

仍然保留的硬指标（与时长无关，是传播力的真正守门人）：
一口气中位、≤16 字占比、转折间隔、带单位数字密度、AI 腔、买卖词、价格区间。
"""
import sys, re, os, statistics as st

PUNCT = "，。！？；：、“”‘’（）《》…—－·,.!?;:\"'()<>-~ \u3000\n\r\t【】[]|"
def L(s): return len([c for c in s if c not in PUNCT])

def dw(s):
    """显示宽度：CJK 全角算 2 列，用于报告表对齐。"""
    import unicodedata
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)

def pad(s, width):
    return s + " " * max(0, width - dw(s))

CLAUSE = re.compile(r"[，,。！？；;：:\n]")
TRANS_RE = re.compile(
    r"但是|但|不过|然而|结果|于是|可是|却|偏偏|其实|所以|反过来|问题是|问题来了|而且|可(?![能以是])"
)
BAN_AI = ["随着","值得注意的是","不难发现","众所周知","让我们拭目以待","不只是","更是","首先其次最后",
          "综上","总而言之","赋能","抓手","闭环","底层逻辑","堪称",
          "生态闭环","价值重塑","产业范式","商业化破局","增长飞轮","核心抓手",
          "真正重要的是","真正值得看的是","更深层的逻辑在于","不容忽视的是","值得关注的是",
          "随着行业不断发展","某种程度上","事实上","显然","毫无疑问","可以说",
          "有望依托","持续拓宽","深度赋能"]
BUY = ["买入","卖出","增持","减持","目标价","建议关注","值得配置","可以布局","抄底","上车"]
PRICE = re.compile(r"\d+(?:\.\d+)?\s*[-~至到]\s*\d+(?:\.\d+)?\s*元|\d+\s*元\s*[-~至到]\s*\d+\s*元|目标市值|合理区间|目标价")

# ===== V3.3 合规三查（封号级，与证券指向无关，产业稿同样会踩）=====
# 一次命中即红，不是"改措辞"，是"删掉"。词表来源见 references/07、references/06。

# 1 站外导流：简介/评论/私信/口播出现即判导流。这是账号级处罚，不是单条限流。
# 用「导流动作」而不是裸品牌名匹配——「微信支付」「公众号改版」是新闻，不该误杀。
DIVERT_RE = re.compile(
    r"加微信|微信联系|微信搜|微信号|加我微信|关注公众号|公众号回复|公众号搜|公众号里"
    r"|私信我|私信领|私信回复|私信发|加V|加v|VX|vx|QQ群|QQ号|淘宝店|扫码|二维码"
    r"|主页加|评论区留言.{0,4}发你|想要的.{0,4}私我"
)

# 2 承诺性表述：金融营销的硬禁区，也是"非持牌变相营销"最直接的证据
GUARANTEE = ["保本","保本保息","稳赚","稳赚不赔","只赚不亏","零风险","必涨","必赚","躺赚",
             "包赚","包赚不赔","保证收益","承诺收益","锁定收益","确定收益","一定赚",
             "肯定会涨","闭眼买","不会亏","绝对安全"]
# 「无风险」单用不算：无风险利率/无风险收益率是标准术语，只作黄档人判
GUARANTEE_SOFT = ["无风险"]

# 3 情绪煽动 + 紧迫感（2026-08 起专项管控）
EMO_RE = re.compile(
    r"再不.{0,4}就晚|错过就没|错过.{0,3}再等|最后.{0,2}机会|来不及了|赶紧上车"
    r"|现在不.{0,3}就|越早越.{0,3}|一定会涨|后悔一辈子|最后一次"
)


# ===== V3.2 平台风控词表 =====
# 判定模型：指向证券 + 价值判断 + 支撑决策。下面抓后两个要素的语言痕迹。

SEC_HARD = ["股价","市值","市盈率","市净率","市销率","估值","目标价","目标市值",
            "低估","高估","重新定价","价值重估","估值修复","上涨空间","市值空间",
            "拐点","爆发","超预期"]
SEC_SOFT = ["值得关注","值得研究","想象空间","天花板","性价比","弹性","还有空间",
            "才刚开始","放量"]

PREDICT_HARD = ["所以接下来","这意味着","有望","将迎来","即将","拐点已现",
                "才刚刚开始","还没结束"]
PREDICT_SOFT = ["未来会","大概率","预期","会继续","将持续","一定会"]

# ===== V3.7 涉外框架 =====
# 判定：这条稿子的对手是物理，还是国家。与证券指向是两套东西，不能合并。
# 只把"形状本身就是判定入口"的词放硬档；脱钩/断供/封锁都有合法工程语义，
# 硬杀会误伤（历史成稿里"怕断供所以多备库存"出现过两次，都是纯产业逻辑）。
FOREIGN_RED = ["卡脖子","弯道超车","大国博弈","科技战","贸易战","举国体制",
               "国家意志","实体清单","管制清单"]
FOREIGN_YELLOW = ["断供","脱钩","封锁","制裁","出口管制","美国","美方","白宫",
                  "五角大楼","荷兰","日本","ASML","国产替代","自主可控","逆袭","翻盘"]

# 国别并置成对照句：美国X，中国Y。顿号不算分隔符——"中国大陆、中国台湾、韩国、美国"
# 是产能分布的正常并列，不能误判成对照。
FOREIGN_PAIR = re.compile(
    r"(?:美国|美方|白宫|华盛顿|五角大楼)[^，。；、！？\n]{0,12}[，；]\s*(?:中国|我国|国产|大陆|中企)"
    r"|(?:中国|我国|国产|大陆|中企)[^，。；、！？\n]{0,12}[，；]\s*(?:美国|美方|白宫|华盛顿|五角大楼)"
)
# 「脱钩」只抓政治语义，不抓"电流和力脱钩"这类工程表述
FOREIGN_DEHOOK = re.compile(r"(?:中美|两国|经济|技术|供应链|产业).{0,4}脱钩")
# 口语化对抗：口播里最顺嘴的那一类，公众号少见、短视频高发。
# 只收"人家/别人/外面"这几个把外部力量人格化的主语，不收"客户/对方"（商务语境太常见）。
FOREIGN_QUIPU = re.compile(r"(?:人家|别人|外面).{0,6}(?:不卖|不给你|掐住|卡死|锁死)")

# 「下一个」单用误报太多（下一个卡点/下一个环节），只抓它接公司类名词的形态
NEXT_RE = re.compile(r"下一个(?:时代|巨头|龙头|茅台|宁德|苹果|特斯拉|英伟达|赢家|标的|独角兽|十倍股)")

# 财务归因：这是最强的「个股分析」特征，比有没有买卖词更准
ATTR_RE = re.compile(
    r"业绩(?:增长|提升)?(?:主要)?(?:来自|得益于|源于)"
    r"|(?:净利润|净利|营收|营业收入|毛利|毛利率|利润)(?:增长|提升|下滑|下降)?(?:主要)?(?:来自|得益于|源于|是因为)"
    r"|盈利能力(?:改善|提升)"
    r"|贡献了.{0,8}(?:利润|营收|收入)"
)

# 盈利/估值口径词：计数用。目标 ≤1 次/篇，多了就说明稿子在讲公司而不是讲东西
FIN_RE = re.compile(
    r"营业收入|净利润|归母|扣非|毛利率|净利率|毛利|营收|净利|增速|同比|环比|现金流|资产负债率|应收账款|存货周转"
)

UNITNUM = re.compile(r"\d+(?:\.\d+)?\s*(?:亿|万|%|倍|片|套|台|年|月|天|个|家|条|块|元|纳米|成)")
CN_NUM = re.compile(r"[一二三四五六七八九十百千万零两几]{1,4}(?:亿|万|%|倍|片|套|台|年|月|天|个|家|条|块|元|纳米|成)")
CN_PCT = re.compile(r"百分之[一二三四五六七八九十百]+")

# 五段占比（145/190/165/190/160 ÷ 850）。比例制：不看字数，只看占比
QUOTA_RATIO = {"1": 0.171, "2": 0.223, "3": 0.194, "4": 0.223, "5": 0.189}
# 短版（≤90s，抖音 45–65s 为主）：配额按手册真实样稿校准（房贷 65s 那条：段2 30%、段5 47%）。
# 段 5 是载荷最重的一段（三个问题 + 金句 + 内容钩），家庭账尤其如此。
# 短版占比只做"防止某一段吃掉全片"的粗检查，所以容差放到 ±50%，不做精调。
QUOTA_SHORT = {"1": 0.13, "2": 0.28, "3": 0.16, "4": 0.10, "5": 0.33}
TOL = 0.35
TOL_SHORT = 0.50
SHORT_MAX = 460        # 字。90s ≈ 428 字，留余量；超过按长版算，可用 --tier 强制覆盖
RATE = 285  # 字/分钟

def load(path):
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"^---[\s\S]*?---\s*", "", t)
    parts = re.split(r"【\s*(\d)\s*[^】]*】", t)
    segs = {}
    if len(parts) > 1:
        for i in range(1, len(parts), 2):
            segs[parts[i]] = parts[i+1]
        body = "".join(parts[i+1] for i in range(1, len(parts), 2))
    else:
        body = t
    return body, segs

def nums_in(s):
    return len(UNITNUM.findall(s)) + len(CN_NUM.findall(s)) + len(CN_PCT.findall(s))

def scan(body, words):
    """最长优先命中，避免「估值修复」同时报出「估值」和「估值修复」两个词。"""
    hits, masked = [], body
    for w in sorted(words, key=len, reverse=True):
        if w in masked:
            hits.append(w)
            masked = masked.replace(w, "\u0000")
    return hits

def main(path, tier=None):
    body, segs = load(path)
    total = L(body)
    if tier not in ("short", "long"):
        tier = "short" if total <= SHORT_MAX else "long"
    quota = QUOTA_SHORT if tier == "short" else QUOTA_RATIO
    tol = TOL_SHORT if tier == "short" else TOL
    tier_cn = "短版 ≤90s" if tier == "short" else "长版 3min+"
    cl = [L(x) for x in CLAUSE.split(body) if L(x) > 0]
    med = st.median(cl)
    c16 = sum(1 for x in cl if x <= 16) / len(cl) * 100
    tr = len(TRANS_RE.findall(body))
    tr_int = total / tr if tr else 9999
    nums = nums_in(body)
    num_pk = nums / total * 1000
    mins = total / RATE

    rows = []          # (名称, 判定G/Y/R/·, 实测, 目标)
    def add(name, ok, detail, target):
        rows.append((name, ok, detail, target))

    # 1 字数：只报，不判
    add("字数 / 时长", "·", f"{total} 字 ≈ {int(mins)}分{int(mins % 1 * 60):02d}秒（{tier_cn}）", "不设上限")

    # 1b 固定签名（L1 红线：每期必出、一字不改，删了就是不放行）
    SIG = "我是半只肥猫，关注我，带你看懂产业里那些不声不响的卡点。"
    sig_full = SIG in body
    if sig_full:
        add("固定签名", "G", "在位，一字不改", "每期必出")
    elif "我是半只肥猫" in body:
        add("固定签名", "R", "被改字了 → 必须原样", "一字不改")
    else:
        add("固定签名", "R", "缺失 → L1 红线，每期必出", "每期必出")

    # 2 一口气
    add("一口气中位", "G" if med <= 10 else ("Y" if med <= 11.5 else "R"), f"{med:.1f} 字", "≤10")

    # 3 ≤16 字占比
    add("≤16字占比", "G" if c16 >= 78 else ("Y" if c16 >= 72 else "R"), f"{c16:.1f}%", "≥78%")

    # 4 转折间隔（篇幅越长越要守住）
    add("转折间隔", "G" if tr_int <= 90 else ("Y" if tr_int <= 130 else "R"), f"{tr_int:.0f} 字（{tr} 次）", "≤90 字")

    # 5 数字密度
    add("带单位数字", "G" if num_pk >= 12 else ("Y" if num_pk >= 8 else "R"), f"{num_pk:.1f} /千字", "≥12/千字")

    # 6 五段占比
    if segs and total:
        bad, allowed = [], []
        for k, v in segs.items():
            n = L(v); r = quota.get(k)
            if not r:
                continue
            # 短版允许段 4 为 0：家庭账题材常常没有"人"，差额并进段 5
            if tier == "short" and k == "4" and n / total < 0.04:
                allowed.append("段4:0%（短版允许无人）")
                continue
            if abs(n / total - r) > r * tol:
                bad.append(f"段{k}:{n/total*100:.0f}%/应{r*100:.0f}%")
        detail = f"全部在 ±{int(tol*100)}% 内" if not bad else "偏离：" + "、".join(bad)
        if allowed:
            detail += "；" + "、".join(allowed)
        add("五段占比", "G" if not bad else "Y", detail, "按占比，不看字数")
    else:
        add("五段占比", "·", "未检测到【1】~【5】段标记，跳过", "需要分段标注")

    # 7 AI 腔
    hit = [w for w in BAN_AI if w in body]
    add("AI 模板腔", "G" if not hit else "R", "无" if not hit else "命中：" + "、".join(hit), "0 处")

    # 8 买卖词
    hitb = [w for w in BUY if w in body]
    add("买卖建议词", "G" if not hitb else "R", "无" if not hitb else "命中：" + "、".join(hitb), "0 处")

    # 9 价格区间
    hp = PRICE.findall(body)
    add("价格/区间", "G" if not hp else "R", "无" if not hp else f"命中：{hp}", "0 处")

    # ===== V3.2 平台风控四项 =====
    # 10 证券指向词（硬档红，软档黄）
    h_hard = scan(body, SEC_HARD)
    h_soft = scan(body, SEC_SOFT)
    if h_hard:
        add("证券指向词", "R", "硬：" + "、".join(h_hard), "0 处")
    elif h_soft:
        add("证券指向词", "Y", "软：" + "、".join(h_soft) + "（人判：判断对象是东西吗）", "0 处")
    else:
        add("证券指向词", "G", "无", "0 处")

    # 11 预测句式（硬档红，软档黄）
    p_hard = scan(body, PREDICT_HARD) + NEXT_RE.findall(body)
    p_soft = scan(body, PREDICT_SOFT)
    if p_hard:
        add("预测句式", "R", "硬：" + "、".join(p_hard), "0 处")
    elif p_soft:
        add("预测句式", "Y", "软：" + "、".join(p_soft), "0 处")
    else:
        add("预测句式", "G", "无", "0 处")

    # 12 财务归因（最强的个股分析特征）
    ha = ATTR_RE.findall(body)
    add("财务归因句", "G" if not ha else "R",
        "无" if not ha else "命中：" + "；".join(ha), "0 处")

    # 13 盈利 / 估值口径（视频口径目标 0–1 次：讲东西，不讲财务结果）
    hf = FIN_RE.findall(body)
    nf = len(hf)
    uniq = sorted(set(hf))
    add("盈利/估值口径", "G" if nf <= 1 else ("Y" if nf <= 3 else "R"),
        f"{nf} 次" + ("" if not uniq else "（" + "、".join(uniq) + "）"), "≤1 次")

    # ===== V3.3 合规三查（与证券指向无关，产业稿同样会踩）=====
    # 14 站外导流：硬档（导流动作）红；裸品牌名黄，人判是否新闻引用
    h_div = DIVERT_RE.findall(body)
    if h_div:
        add("站外导流", "R", "命中：" + "、".join(sorted(set(h_div))), "0 处")
    else:
        soft_div = [w for w in ("公众号", "微信", "QQ") if w in body]
        add("站外导流", "G" if not soft_div else "Y",
            "无" if not soft_div else "出现品牌名（人判：是新闻还是导流）：" + "、".join(soft_div),
            "0 处")

    # 15 承诺性表述（硬档红；「无风险」黄，术语可能合法）
    h_gua = scan(body, GUARANTEE)
    h_gua_s = scan(body, GUARANTEE_SOFT)
    if h_gua:
        add("承诺性表述", "R", "命中：" + "、".join(h_gua), "0 处")
    elif h_gua_s:
        add("承诺性表述", "Y", "命中：" + "、".join(h_gua_s) + "（人判：是术语还是承诺）", "0 处")
    else:
        add("承诺性表述", "G", "无", "0 处")

    # 16 情绪煽动 / 紧迫感
    h_emo = EMO_RE.findall(body)
    add("情绪煽动", "G" if not h_emo else "R", "无" if not h_emo else "命中：" + "、".join(set(h_emo)), "0 处")

    # ===== V3.7 涉外框架（另一套判定：对手是物理，还是国家）=====
    # 短视频有三个暴露面：口播被 ASR 转文字、字幕被 OCR、封面 OCR 权重最高。
    # 所以同样一句对照，在短视频是"三处同时命中"，比公众号更重。
    f_red = (scan(body, FOREIGN_RED) + FOREIGN_PAIR.findall(body)
             + FOREIGN_DEHOOK.findall(body) + FOREIGN_QUIPU.findall(body))
    f_yel = scan(body, FOREIGN_YELLOW)
    if f_red:
        add("涉外框架", "R", "硬：" + "、".join(f_red), "0 处")
    elif f_yel:
        add("涉外框架", "Y", "软：" + "、".join(f_yel) + "（人判：对手是物理还是国家）", "0 处")
    else:
        add("涉外框架", "G", "无", "0 处")

    print("=" * 66)
    print(f"QC REPORT · {os.path.basename(path)} · V3.7 · {tier_cn}")
    print("=" * 66)
    ic = {"G": "绿", "Y": "黄", "R": "红", "·": "参考"}
    for n, s, d, t in rows:
        print(f"[{ic[s]}] {pad(n, 20)} {pad(d, 62)} 目标 {t}")

    # 段落体检：谁最可能在注水
    if segs and total:
        print("-" * 66)
        print("段落体检（找注水，不是找超字数）")
        info = []
        for k in sorted(segs):
            sk = segs[k]; n = L(sk)
            dn = nums_in(sk); tn = len(TRANS_RE.findall(sk))
            dens = (dn + tn) / n * 1000 if n else 0
            info.append((k, n, dn, tn, dens))
            print(f"  段{k}  {n:>4} 字（占比 {n/total*100:>4.0f}%）  "
                  f"数字 {dn:>2}  转折 {tn:>2}  密度 {dens:>5.1f}/千字")
        # 段 2 / 段 3 是唯一允许砍的位置（1 开头、4 人、5 封顶不砍）
        cand = [x for x in info if x[0] in ("2", "3")] or info
        weak = min(cand, key=lambda x: x[4])
        print(f"  → 最可能注水：段{weak[0]}（密度 {weak[4]:.1f}/千字）")
        print(f"    密度只在同一稿内部横比，不跨稿比；段1/4/5 不参与砍，砍了掉完播和转发。")
        print(f"    先问一句：删掉这一段，观众少知道了哪一件具体的事？")
        print(f"    答不出 → 删。答得出 → 留，时长不用管。")

    # ===== V3.2 段 5 专项：判断落点 = 判罚落点 =====
    s5 = segs.get("5", "")
    if s5:
        d5h = scan(s5, SEC_HARD) + scan(s5, PREDICT_HARD) + NEXT_RE.findall(s5)
        d5s = scan(s5, SEC_SOFT) + scan(s5, PREDICT_SOFT)
        d5a = ATTR_RE.findall(s5)
        print("-" * 66)
        if d5h or d5a:
            print("段 5 专项（判断落点 = 判罚落点）  🔴 有雷")
            if d5h: print(f"  硬档命中：{'、'.join(d5h)}")
            if d5a: print(f"  财务归因：{'；'.join(d5a)}")
            print("  → 改法：把判断对象从「这家公司」移到「这件东西」。")
            print("     ✗ 这套工艺让它拿到定价权，接下来份额会继续抬")
            print("     ✓ 这套工艺的良率瓶颈在第三道工序，现在还没过去")
        elif d5s:
            print("段 5 专项（判断落点 = 判罚落点）  🟡 人判")
            print(f"  软档命中：{'、'.join(d5s)}")
            print("  → 只要判断对象是工艺/成本/场景，不是公司价值，可放行。")
        else:
            print("段 5 专项（判断落点 = 判罚落点）  🟢 干净")
            print("  判断落在东西上，不构成价值判断。")

    # ===== V3.3 结构与收口四查（提示，不计入绿黄红）=====
    if segs and total:
        print("-" * 66)
        print("结构与收口（提示项，不计入绿黄红）")
        s1, s2, s3, s4 = segs.get("1", ""), segs.get("2", ""), segs.get("3", ""), segs.get("4", "")

        # 1 段 1 有没有具体数字（钩子缺数字 = 认知门槛过高）
        n1 = nums_in(s1)
        print(f"  段1 钩子数字  {n1} 个   " + ("🟢 有抓手" if n1 else "🟡 一个数都没有，前 3 秒靠什么停人？"))

        # 2 段 2 模式（V3.4）：只做提示，不做绿黄红判定
        ch = bool(re.search(r"第[一二三]步", s2))
        pa = bool(re.search(r"第[一二三](?:个|条|是|，|、)", s2))
        if ch and pa:
            m2 = "🟡 混用（既有「第一步」也有「第一/第二」）→ 要么全递进，要么全并列"
        elif ch:
            m2 = "链式（递进）"
        elif pa:
            m2 = "并列（清单）"
        else:
            m2 = "未识别（无编号）"
        print(f"  段2 模式  {m2}   → 声明的是哪种？写出来的是不是同一种？")

        # 2 段 3 参数是否给全（观众能不能自己复算）
        n3 = nums_in(s3)
        print(f"  段3 可复算参数  {n3} 个   " +
              ("🟢 够复算" if n3 >= 3 else "🟡 少于 3 个，观众算不出来——把单价/年限/利率/工时这类参数补上"))

        # 3 段 4 人梁档位（引号 = 有原话，A 档；无引号 = B 档，须在放行单记一行）
        q4 = ('「' in s4) or ('“' in s4) or ('"' in s4)
        if not s4.strip():
            print("  段4 人梁  🟡 段 4 为空   → 短版家庭账可接受（差额并进段 5）；长版不可接受")
        else:
            print("  段4 人梁  " + ("🟢 A 档：有引号原话" if q4 else "🟡 B 档：无原话，放行单必须写一行「只能做认知型」"))

        # 4 段 5 收口是不是内容钩（不是行为钩）。签名在上方「固定签名」项单独判，这里不重复。
        # 手册禁的是"只用行为钩收口"，不是禁签名。签名里的关注引导可与内容钩共存。
        hook = re.search(r"下期|下次|下一条|下一集|接下来算|下一篇", s5) if s5 else None
        bad_act = re.search(r"点赞|三连|评论区聊聊|评论区见|求关注|点个关注|记得关注|双击", s5) if s5 else None
        if bad_act:
            print("  段5 收口  🔴 出现求赞求评   → 删掉，行为钩换来的是虚荣指标不是粉丝")
        elif hook and sig_full:
            print("  段5 收口  🟢 内容钩 + 固定签名（完整收口）")
        elif hook:
            print("  段5 收口  🟡 有内容钩、签名待补   → 见上方「固定签名」一项")
        elif sig_full:
            print("  段5 收口  🟡 有签名、缺内容钩   → 前面补一句：下期我们算 ___")
        else:
            print("  段5 收口  🟡 没有钩   → 补一句内容钩：下期我们算 ___")

    g = sum(1 for r in rows if r[1] == "G")
    y = sum(1 for r in rows if r[1] == "Y")
    r = sum(1 for r in rows if r[1] == "R")
    print("-" * 66)
    print(f"绿 {g} / 黄 {y} / 红 {r}（字数不计入；结构与收口为提示项）")
    if r > 0:
        print("结论：不放行（有红线项，必须修）")
    elif y > 2:
        print("结论：不放行（黄项过多，需返工）")
    elif y > 0:
        print("结论：条件放行（黄项可接受，需在放行单注明）")
    else:
        print("结论：放行")
    print("=" * 66)

if __name__ == "__main__":
    argv = sys.argv[1:]
    tier = None
    files = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a.startswith("--tier="):
            tier = a.split("=", 1)[1]
        elif a == "--tier" and i + 1 < len(argv):
            tier = argv[i + 1]; i += 1
        elif not a.startswith("--"):
            files.append(a)
        i += 1
    main(files[0] if files else "draft.md", tier)

