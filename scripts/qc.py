#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
qc.py · 口播稿定量质检 V4.1（科技为主 · 深度传播 · 财务为辅）
用法: python3 qc.py <稿子.md> [--tier short|long]
稿子格式: 保持段号兼容 —— 短版用 【1 物理钩子】【2 技术死穴】【3 硬核破局】【5 商业盖章】
          长版用 【1 物理钩子】【2 技术死穴】【3 硬核破局】【4 人】【5 商业盖章】
          （兼容旧段名【1 落差】【2 拆解】【3 算账】【4 人】【5 封顶】）

==============================
V4.1 深度传播升级（在 V4.0 双轨数字守门基础上新增 4 项「写给耳朵听」硬检）：
1. 专业英文缩写种类上限：短版 ≤2 种绿 / 3 黄 / >3 红；长版 ≤4 种绿 / 5–6 黄 / >6 红
   （排除 AI/5G/3D/224G 等常见词，防满口术语听不懂）。
2. 抽象书面/PPT 腔拦截：命中「该方案/相关技术/实现高效/显著提升/整体解决方案」等直接判黄/红，
   逼出具体物件和物理动词。
3. 廉价震惊体/假互动拦截：命中「震惊/吓哭/90%的人不知道/你怎么看/评论区告诉我」直接判红，
   保住理性克制的深度调性。
4. 感知尺度参考体检（提示项不判红）：检查是否把冷冰冰的参数翻译成身体可感知的画面参照。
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

# ===== 合规三查（封号级）=====
DIVERT_RE = re.compile(
    r"加微信|微信联系|微信搜|微信号|加我微信|关注公众号|公众号回复|公众号搜|公众号里"
    r"|私信我|私信领|私信回复|私信发|加V|加v|VX|vx|QQ群|QQ号|淘宝店|扫码|二维码"
    r"|主页加|评论区留言.{0,4}发你|想要的.{0,4}私我"
)
GUARANTEE = ["保本","保本保息","稳赚","稳赚不赔","只赚不亏","零风险","必涨","必赚","躺赚",
             "包赚","包赚不赔","保证收益","承诺收益","锁定收益","确定收益","一定赚",
             "肯定会涨","闭眼买","不会亏","绝对安全"]
GUARANTEE_SOFT = ["无风险"]
EMO_RE = re.compile(
    r"再不.{0,4}就晚|错过就没|错过.{0,3}再等|最后.{0,2}机会|来不及了|赶紧上车"
    r"|现在不.{0,3}就|越早越.{0,3}|一定会涨|后悔一辈子|最后一次"
)

# ===== 平台风控词表 =====
SEC_HARD = ["股价","市值","市盈率","市净率","市销率","估值","目标价","目标市值",
            "低估","高估","重新定价","价值重估","估值修复","上涨空间","市值空间",
            "拐点","爆发","超预期"]
SEC_SOFT = ["值得关注","值得研究","想象空间","天花板","性价比","弹性","还有空间",
            "才刚开始","放量"]
PREDICT_HARD = ["所以接下来","这意味着","有望","将迎来","即将","拐点已现",
                "才刚刚开始","还没结束"]
PREDICT_SOFT = ["未来会","大概率","预期","会继续","将持续","一定会"]

# ===== 涉外框架 =====
FOREIGN_RED = ["卡脖子","弯道超车","大国博弈","科技战","贸易战","举国体制",
               "国家意志","实体清单","管制清单"]
FOREIGN_YELLOW = ["断供","脱钩","封锁","制裁","出口管制","美国","美方","白宫",
                  "五角大楼","荷兰","日本","ASML","国产替代","自主可控","逆袭","翻盘"]
FOREIGN_PAIR = re.compile(
    r"(?:美国|美方|白宫|华盛顿|五角大楼)[^，。；、！？\n]{0,12}[，；]\s*(?:中国|我国|国产|大陆|中企)"
    r"|(?:中国|我国|国产|大陆|中企)[^，。；、！？\n]{0,12}[，；]\s*(?:美国|美方|白宫|华盛顿|五角大楼)"
)
FOREIGN_DEHOOK = re.compile(r"(?:中美|两国|经济|技术|供应链|产业).{0,4}脱钩")
FOREIGN_QUIPU = re.compile(r"(?:人家|别人|外面).{0,6}(?:不卖|不给你|掐住|卡死|锁死)")
NEXT_RE = re.compile(r"下一个(?:时代|巨头|龙头|茅台|宁德|苹果|特斯拉|英伟达|赢家|标的|独角兽|十倍股)")

# ===== 财务归因与盈利/估值口径 =====
ATTR_RE = re.compile(
    r"业绩(?:增长|提升)?(?:主要)?(?:来自|得益于|源于)"
    r"|(?:净利润|净利|营收|营业收入|毛利|毛利率|利润)(?:增长|提升|下滑|下降)?(?:主要)?(?:来自|得益于|源于|是因为)"
    r"|盈利能力(?:改善|提升)"
    r"|贡献了.{0,8}(?:利润|营收|收入)"
)
FIN_RE = re.compile(
    r"营业收入|净利润|归母|扣非|毛利率|净利率|毛利|营收|净利|增速|同比|环比|现金流|资产负债率|应收账款|存货周转"
)

# ===== V4.0 双轨数字分类器（工程/物理 vs 财务/商业）=====
# 日期/年份/序数掩码（避免把 2026年 / 12月初 / 7月起 / 10月份 / 5G 误算成指标数字）
DATE_MASK_RE = re.compile(
    r"(?:19|20)\d{2}\s*年|"
    r"(?:今年|去年|明年|前)?\d{1,2}\s*月(?:初|中|底|份|起|以来)?|"
    r"[一二三四]季度(?:末|初)?|"
    r"\b[3456]G\b|"
    r"第[一二三四五六七八九十\d]+(?:步|期|个|条|代|道|名|阶段|批)"
)

# 统一抓取带单位的数字表达（范围表达如「1到2米」「10到20个百分点」只计 1 次）
NUM_TOKEN_RE = re.compile(
    r"(?:"
    # 1) 阿拉伯数字（可含范围 1到2 / 10-20）+ 单位
    r"\d+(?:\.\d+)?(?:\s*(?:到|至|-|~)\s*\d+(?:\.\d+)?)?\s*"
    r"(?:万亿(?:元|美元)?|多?亿元|多?万元|亿美元|万美元|美元|块钱|元|"
    r"多?万\s*(?:像素|颗|片|套|台|条|件|吨|次|个|名|人)|"
    r"多?亿\s*(?:像素|颗|片|套|台|条|件|吨|次|个)?|"
    r"多?万|多?千|多?百|"
    r"℃|摄氏度|开尔文|度|"
    r"nm|μm|um|mm|cm|km|纳米|微米|毫米|厘米|公里|米|"
    r"kW|MW|GW|mW|W|千瓦|兆瓦|吉瓦|毫瓦|瓦|"
    r"kV|mV|V|千伏|毫伏|伏|mA|A|毫安|安|"
    r"THz|GHz|MHz|kHz|Hz|吉赫|兆赫|赫兹|"
    r"Tbps|Gbps|Mbps|kbps|bps|"
    r"TB|GB|MB|KB|PB|字节|"
    r"ms|μs|ns|ps|毫秒|微秒|纳秒|小时|分钟|秒|"
    r"GPa|MPa|Pa|帕|rpm|转|"
    r"kg|mg|千克|公斤|吨|毫升|升|克|"
    r"个百分点|%|倍|成|层|颗|片|根|条|台|套|枚|座|家|个工|名|人|个月|年|天)"
    r"|"
    # 2) 高频规格简写如 224G / 112G / 448G（排除 5G 已掩码）
    r"\d{2,4}G(?![A-Za-z])"
    r"|"
    # 3) 中文分数/精度尺度（十万分之一、五万分之一、千分之一、百分之三十）
    r"[一二三四五六七八九十百千万亿]+分之[一二三四五六七八九十百]+"
    r"|"
    # 4) 中文成数与典型物理量级（四成、七成、五成半、几百层、几微米、几厘米、上千度、近百亿、几十米、两三米）
    r"(?:近|超|上|几)?[一二三四五六七八九十两百千万]{1,3}成半?"
    r"|(?:近|超|上|几)[一二三四五六七八九十两百千万]{0,2}(?:亿元|万元|亿|万|层|微米|纳米|毫米|厘米|米|度|瓦|千瓦|倍)"
    r"|[两三四五六七八九十百千万]{1,2}(?:亿元|万元|亿|层|微米|纳米|毫米|厘米|米|倍)"
    r")"
)

# 明确纯金额单位
MONEY_UNIT_RE = re.compile(r"(?:万亿|亿元|万元|亿美元|万美元|美元|块钱|元)$")
# 裸亿/万（不接物理实体量词）
BARE_BIG_MONEY_RE = re.compile(r"(?:亿|万)$")
# 明确硬物理/工程单位（自带物理量纲，通常归科技轨，除非直接谈单价/元）
HARD_TECH_UNIT_RE = re.compile(
    r"(?:℃|摄氏度|开尔文|度|nm|μm|um|mm|cm|km|纳米|微米|毫米|厘米|公里|米|"
    r"kW|MW|GW|mW|W|千瓦|兆瓦|吉瓦|毫瓦|瓦|kV|mV|V|千伏|伏|mA|A|毫安|安|"
    r"THz|GHz|MHz|kHz|Hz|吉赫|兆赫|赫兹|Tbps|Gbps|Mbps|bps|TB|GB|MB|KB|PB|字节|"
    r"ms|μs|ns|ps|毫秒|微秒|纳秒|秒|GPa|MPa|Pa|帕|rpm|像素|层|颗|片|根|枚|\d{2,4}G)$"
)
# 财务 / 商业上下文词（用于拦截「伪科技真商业」，如：价值量翻6倍、全球七成份额、30亿订单、占比0.4%、出货大涨330%）
FIN_CTX_RE = re.compile(
    r"营收|营业收入|收入|净利|净利润|利润|结余|毛利|毛利率|净利率|销售额|"
    r"卖了|多卖|卖出|订单|签单|合同|份额|市占率|市场占比|占比|价值量|单价|售价|"
    r"成本|投入|砸下|花掉|花了|花费|烧钱|烧了|研发投入|研发费|折旧|存货|库存|"
    r"现金|净流出|净流入|市值|股价|估值|回款|应收|盈利|赚了|多赚|亏了|亏损|"
    r"资金|金额|出货大涨|大涨超|扩产账|账|口袋里的钱|花出去|真金白银|长尾急单"
)
# 科技/良率/精准率上下文（保护「99.98% 精准率」「良率拉升 10到20个百分点」「十万分之一漏液率」等不误判为财务）
TECH_PCT_CTX_RE = re.compile(
    r"良率|精准率|准确率|漏液率|损耗|衰减|效率|转化率|透过率|反射率|纯度|误差|公差|"
    r"产能|稼动|跑满|升温|降温|降频|散热|导热|算力|频率|速率|带宽|延迟|电流|电压|功耗|像素|针脚"
)

# 技术过程动词参考词表（仅做参考提示，不判红黄）
TECH_VERBS = [
    "刻","光刻","蚀刻","镀","镀膜","焊","焊接","键合","压","冲压","热压","涂","涂布",
    "烧","烧结","退火","淬火","拉","拉丝","切","切割","抛","抛光","研磨","封","封装",
    "冷","冷却","散热","导热","传","传导","导电","绝缘","屏蔽","衰减","反弹","降频",
    "掉压","挤","贴","对准","校准","检测","全检","抓拍","磨合","调","装配","流片",
    "掺杂","注入","沉积","蒸镀","外延","固化","剥离","走线","飞线","转换","击穿","拽塌"
]

# ===== V4.1 写给耳朵听 + 拒绝廉价爆款 =====
# 1) 抽象书面/PPT 腔（画不出具体画面，逼出具体物件和动作）
ABSTRACT_PPT = [
    "该方案","该技术","该产品","该领域","相关技术","相关方案","相关产品",
    "实现高效","显著提升","有效降低","大幅提升","整体解决方案","综合解决方案",
    "广泛应用","深度融合","全面升级","协同效应","降本增效","核心竞争力"
]
# 2) 廉价震惊体 / 假互动（伤信任、拉低深度）
CHEAP_HYPE_RE = re.compile(
    r"震惊全网|吓哭|吓傻|90%的人.{0,4}不知道|绝大多数人.{0,4}不知道|你绝对想不到"
    r"|你怎么看|你觉得呢|评论区告诉我|评论区打在|扣个1|打在公屏"
)
# 3) 专业英文缩写提取（排除 AI / 5G / 4G / 3D / APP / PC / TV / IT / 单位符号）
ACRONYM_RE = re.compile(r"(?<![A-Za-z0-9])([A-Z][A-Za-z]{1,6})(?![A-Za-z0-9])")
COMMON_ACRONYMS = {
    "AI","IT","PC","TV","OK","APP","CEO","CFO","CTO","USD","RMB",
    "MW","GW","KW","kW","mW","kV","mV","mA","Hz","kHz","MHz","GHz","THz",
    "KB","MB","GB","TB","PB","Mbps","Gbps","Tbps","Pa","MPa","GPa"
}
# 4) 感知尺度/生活化参照参考词（提示项，不判红）
SENSORY_RE = re.compile(
    r"头发丝|芝麻|名片|A4纸|指甲|电磁炉|微波炉|吹风机|电影|足球场|篮球场|硬币|书本|针尖|米粒|水滴|水龙头|水管|蓄水池|高速公路|立交桥|血管|毛细血管|放大镜|显微镜|相当于|顶得上|等于|比.{1,5}还(?:细|薄|小|热|快|烫)|做.{1,4}扔"
)

# 五段占比（保留 1/2/3/4/5 段号兼容旧稿与脚本）
# 长版 3min+：1 物理钩子 / 2 技术死穴 / 3 硬核破局 / 4 人与产线 / 5 商业盖章与收口
QUOTA_RATIO = {"1": 0.15, "2": 0.25, "3": 0.22, "4": 0.20, "5": 0.18}
# 短版 ≤90s（四拍允许段4为空）：1 物理钩子 / 2 技术死穴 / 3 硬核破局 / 5 商业盖章与收口
QUOTA_SHORT = {"1": 0.13, "2": 0.32, "3": 0.30, "4": 0.00, "5": 0.25}
TOL = 0.35
TOL_SHORT = 0.50
SHORT_MAX = 460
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

def classify_numbers(text):
    """返回 (tech_hits, fin_hits)，每项为匹配文本。同一通信速率型号（如 224G）全片只计 1 次。"""
    masked = DATE_MASK_RE.sub(lambda m: " " * len(m.group(0)), text)
    tech_hits, fin_hits = [], []
    seen_spec = set()
    for m in NUM_TOKEN_RE.finditer(masked):
        tok = m.group(0).strip()
        if not tok:
            continue
        # 过滤口语虚指
        if tok in ("一个", "一条", "一台", "一套", "一年", "一天", "一家", "一名", "一人", "一种", "几名", "几人"):
            continue
        # 同一规格代号（如 224G / 112G）反复指代同一器件，不重复叠加听觉数字负担
        if re.fullmatch(r"\d{2,4}G", tok):
            if tok in seen_spec:
                continue
            seen_spec.add(tok)
        s, e = m.start(), m.end()
        left = text[max(0, s - 12):s]
        right = text[e:min(len(text), e + 10)]
        ctx = left + tok + right

        # 1) 硬金额单位 → 必定财务
        if MONEY_UNIT_RE.search(tok):
            fin_hits.append(tok)
            continue
        # 2) 裸「亿/万」（前面已排除「万颗/万像素/万套」等物理量词组合）→ 默认财务（除非紧跟非金额实体量词）
        if BARE_BIG_MONEY_RE.search(tok):
            if re.match(r"^(?:颗|片|套|台|像素|次|条|根|层|倍|伏|瓦|赫|种|类|款|项|件|组|道|个|家|名|人)", right):
                tech_hits.append(tok)
            else:
                fin_hits.append(tok)
            continue
        # 3) 明确硬物理/工程单位 → 归工程轨（除非紧贴「单价/售价/花/成本」谈钱）
        if HARD_TECH_UNIT_RE.search(tok):
            if re.search(r"(?:单价|售价|花了|花费)", left[-6:]):
                fin_hits.append(tok)
            else:
                tech_hits.append(tok)
            continue
        # 4) 中性单位（%、倍、成、套、台、条、年、个月、分数等）→ 按局部上下文定性
        has_fin = bool(FIN_CTX_RE.search(ctx))
        has_tech = bool(TECH_PCT_CTX_RE.search(ctx))
        if has_fin and not has_tech:
            fin_hits.append(tok)
        elif has_fin and has_tech:
            # 若财务词离数字更近（±6字内），判财务；否则判工程
            near = text[max(0, s - 6):min(len(text), e + 6)]
            if FIN_CTX_RE.search(near) and not TECH_PCT_CTX_RE.search(near):
                fin_hits.append(tok)
            else:
                tech_hits.append(tok)
        else:
            tech_hits.append(tok)
    # 工程/物理数字按文本去重保序（同一物理锚点如「1米」「几微米」「224G」首尾回扣只算 1 个认知负担）；
    # 财务/商业数字不去重（防止同一笔钱车轱辘反复念）
    tech_uniq = list(dict.fromkeys(tech_hits))
    return tech_uniq, fin_hits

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
    med = st.median(cl) if cl else 0
    c16 = sum(1 for x in cl if x <= 16) / len(cl) * 100 if cl else 0
    tr = len(TRANS_RE.findall(body))
    tr_int = total / tr if tr else 9999
    mins = total / RATE

    tech_all, fin_all = classify_numbers(body)
    n_tech, n_fin = len(tech_all), len(fin_all)
    n_all = n_tech + n_fin

    rows = []          # (名称, 判定G/Y/R/·, 实测, 目标)
    def add(name, ok, detail, target):
        rows.append((name, ok, detail, target))

    # 1 字数：只报，不判
    add("字数 / 时长", "·", f"{total} 字 ≈ {int(mins)}分{int(mins % 1 * 60):02d}秒（{tier_cn}）", "不设上限")

    # 1b 落款校验（V4.0 按短/长版分离）
    LONG_SIG = "我是半只肥猫，关注我，带你看懂产业里那些不声不响的卡点。"
    SHORT_SIG_RE = re.compile(r"我是半只肥猫[，,]?\s*下期(?:拆|看|讲|聊|算)")
    if tier == "short":
        sig_short_ok = bool(SHORT_SIG_RE.search(body))
        sig_long_ok = LONG_SIG in body
        if sig_short_ok:
            add("短版极简落款", "G", "在位（我是半只肥猫，下期拆XXX。）", "短版极简")
        elif sig_long_ok:
            add("短版极简落款", "Y", "用了长版签名 → 短版建议改极简：我是半只肥猫，下期拆XXX。", "短版极简")
        elif "我是半只肥猫" in body:
            add("短版极简落款", "Y", "有署名但缺下期内容钩 → 改为：我是半只肥猫，下期拆XXX。", "短版极简")
        else:
            add("短版极简落款", "R", "缺失 → 结尾必加：我是半只肥猫，下期拆XXX。", "短版极简")
        sig_full = sig_short_ok or sig_long_ok
    else:
        sig_full = LONG_SIG in body
        if sig_full:
            add("长版固定签名", "G", "在位，一字不改", "每期必出")
        elif "我是半只肥猫" in body:
            add("长版固定签名", "R", "被改字了 → 长版必须原样固定签名", "一字不改")
        else:
            add("长版固定签名", "R", "缺失 → L1 红线，每期必出", "每期必出")

    # 2 一口气
    add("一口气中位", "G" if med <= 10 else ("Y" if med <= 11.5 else "R"), f"{med:.1f} 字", "≤10")

    # 3 ≤16 字占比
    add("≤16字占比", "G" if c16 >= 78 else ("Y" if c16 >= 72 else "R"), f"{c16:.1f}%", "≥78%")

    # 4 转折间隔
    add("转折间隔", "G" if tr_int <= 90 else ("Y" if tr_int <= 130 else "R"), f"{tr_int:.0f} 字（{tr} 次）", "≤90 字")

    # 5 V4.0 全片数字总量硬上限（取代旧版 ≥12/千字）
    if tier == "short":
        tot_st = "G" if 2 <= n_all <= 5 else ("Y" if n_all in (1, 6, 7) else "R")
        tot_tgt = "2–5 个"
    else:
        tot_st = "G" if 4 <= n_all <= 10 else ("Y" if n_all in (2, 3, 11, 12, 13) else "R")
        tot_tgt = "4–10 个"
    add("全片数字总量", tot_st, f"共 {n_all} 个（工程 {n_tech} / 财务 {n_fin}）", tot_tgt)

    # 5b V4.0 财务/商业数字硬上限（短版 ≤1，长版 ≤2）
    if tier == "short":
        fin_st = "G" if n_fin <= 1 else ("Y" if n_fin == 2 else "R")
        fin_tgt = "≤1 个（目标0-1）"
    else:
        fin_st = "G" if n_fin <= 2 else ("Y" if n_fin == 3 else "R")
        fin_tgt = "≤2 个"
    fin_preview = "" if not fin_all else "（" + "、".join(fin_all[:5]) + ("…" if len(fin_all) > 5 else "") + "）"
    add("财务/商业数字", fin_st, f"{n_fin} 个{fin_preview}", fin_tgt)

    # 5c V4.0 工程/物理数字下限（确保以科技为主）
    if tier == "short":
        tech_st = "G" if n_tech >= 2 else ("Y" if n_tech == 1 else "R")
        tech_tgt = "≥2 个"
    else:
        tech_st = "G" if n_tech >= 4 else ("Y" if n_tech >= 2 else "R")
        tech_tgt = "≥4 个"
    tech_preview = "" if not tech_all else "（" + "、".join(tech_all[:5]) + ("…" if len(tech_all) > 5 else "") + "）"
    add("工程/物理数字", tech_st, f"{n_tech} 个{tech_preview}", tech_tgt)

    # 5d V4.0 段 1 禁财务数字开场（红线）
    s1 = segs.get("1", "")
    if s1:
        _, fin_s1 = classify_numbers(s1)
        add("段1 禁财务开场", "G" if not fin_s1 else "R",
            "干净（纯物理/技术钩子）" if not fin_s1 else "命中财务数：" + "、".join(fin_s1),
            "0 个财务数")

    # 6 段落占比
    if segs and total:
        bad, allowed = [], []
        for k, v in segs.items():
            n = L(v); r = quota.get(k)
            if r is None:
                continue
            if tier == "short" and k == "4":
                if n / total < 0.04:
                    allowed.append("段4:0%（短版四拍）")
                    continue
                else:
                    allowed.append(f"段4:{n/total*100:.0f}%（短版含段4）")
                    continue
            if r > 0 and abs(n / total - r) > r * tol:
                bad.append(f"段{k}:{n/total*100:.0f}%/应{r*100:.0f}%")
        detail = f"全部在 ±{int(tol*100)}% 内" if not bad else "偏离：" + "、".join(bad)
        if allowed:
            detail += "；" + "、".join(allowed)
        add("段落占比", "G" if not bad else "Y", detail, "按占比，不看字数")
    else:
        add("段落占比", "·", "未检测到【1】~【5】段标记，跳过", "需要分段标注")

    # 7 AI 腔
    hit = [w for w in BAN_AI if w in body]
    add("AI 模板腔", "G" if not hit else "R", "无" if not hit else "命中：" + "、".join(hit), "0 处")

    # 8 买卖词
    hitb = [w for w in BUY if w in body]
    add("买卖建议词", "G" if not hitb else "R", "无" if not hitb else "命中：" + "、".join(hitb), "0 处")

    # 9 价格区间
    hp = PRICE.findall(body)
    add("价格/区间", "G" if not hp else "R", "无" if not hp else f"命中：{hp}", "0 处")

    # 10 证券指向词
    h_hard = scan(body, SEC_HARD)
    h_soft = scan(body, SEC_SOFT)
    if h_hard:
        add("证券指向词", "R", "硬：" + "、".join(h_hard), "0 处")
    elif h_soft:
        add("证券指向词", "Y", "软：" + "、".join(h_soft) + "（人判：判断对象是东西吗）", "0 处")
    else:
        add("证券指向词", "G", "无", "0 处")

    # 11 预测句式
    p_hard = scan(body, PREDICT_HARD) + NEXT_RE.findall(body)
    p_soft = scan(body, PREDICT_SOFT)
    if p_hard:
        add("预测句式", "R", "硬：" + "、".join(p_hard), "0 处")
    elif p_soft:
        add("预测句式", "Y", "软：" + "、".join(p_soft), "0 处")
    else:
        add("预测句式", "G", "无", "0 处")

    # 12 财务归因
    ha = ATTR_RE.findall(body)
    add("财务归因句", "G" if not ha else "R",
        "无" if not ha else "命中：" + "；".join(ha), "0 处")

    # 13 盈利 / 估值口径词
    hf = FIN_RE.findall(body)
    nf = len(hf)
    uniq = sorted(set(hf))
    add("盈利/估值口径", "G" if nf <= 1 else ("Y" if nf <= 3 else "R"),
        f"{nf} 次" + ("" if not uniq else "（" + "、".join(uniq) + "）"), "≤1 次")

    # 14 站外导流
    h_div = DIVERT_RE.findall(body)
    if h_div:
        add("站外导流", "R", "命中：" + "、".join(sorted(set(h_div))), "0 处")
    else:
        soft_div = [w for w in ("公众号", "微信", "QQ") if w in body]
        add("站外导流", "G" if not soft_div else "Y",
            "无" if not soft_div else "出现品牌名（人判：是新闻还是导流）：" + "、".join(soft_div),
            "0 处")

    # 15 承诺性表述
    h_gua = scan(body, GUARANTEE)
    h_gua_s = scan(body, GUARANTEE_SOFT)
    if h_gua:
        add("承诺性表述", "R", "命中：" + "、".join(h_gua), "0 处")
    elif h_gua_s:
        add("承诺性表述", "Y", "命中：" + "、".join(h_gua_s) + "（人判：是术语还是承诺）", "0 处")
    else:
        add("承诺性表述", "G", "无", "0 处")

    # 16 情绪煽动
    h_emo = EMO_RE.findall(body)
    add("情绪煽动", "G" if not h_emo else "R", "无" if not h_emo else "命中：" + "、".join(set(h_emo)), "0 处")

    # 17 涉外框架
    f_red = (scan(body, FOREIGN_RED) + FOREIGN_PAIR.findall(body)
             + FOREIGN_DEHOOK.findall(body) + FOREIGN_QUIPU.findall(body))
    f_yel = scan(body, FOREIGN_YELLOW)
    if f_red:
        add("涉外框架", "R", "硬：" + "、".join(f_red), "0 处")
    elif f_yel:
        add("涉外框架", "Y", "软：" + "、".join(f_yel) + "（人判：对手是物理还是国家）", "0 处")
    else:
        add("涉外框架", "G", "无", "0 处")

    # ===== V4.1 写给耳朵听 + 深度调性三项 =====
    # 18 专业英文缩写种类上限（听觉减负）
    raw_acros = [a for a in ACRONYM_RE.findall(body) if a not in COMMON_ACRONYMS and not a.islower()]
    uniq_acros = sorted(set(raw_acros))
    n_acro = len(uniq_acros)
    if tier == "short":
        ac_st = "G" if n_acro <= 2 else ("Y" if n_acro == 3 else "R")
        ac_tgt = "≤2 种"
    else:
        ac_st = "G" if n_acro <= 4 else ("Y" if n_acro <= 6 else "R")
        ac_tgt = "≤4 种"
    add("专业英文缩写", ac_st,
        "无" if not uniq_acros else f"{n_acro} 种（{'、'.join(uniq_acros[:6])}）", ac_tgt)

    # 19 抽象书面/PPT 腔（防画不出具体画面）
    hit_abs = scan(body, ABSTRACT_PPT)
    add("抽象PPT腔", "G" if not hit_abs else ("Y" if len(hit_abs) == 1 else "R"),
        "无" if not hit_abs else "命中：" + "、".join(hit_abs), "0 处")

    # 20 廉价震惊体 / 假互动
    hit_hype = sorted(set(CHEAP_HYPE_RE.findall(body)))
    add("震惊体/假互动", "G" if not hit_hype else "R",
        "无" if not hit_hype else "命中：" + "、".join(hit_hype), "0 处")

    print("=" * 72)
    print(f"QC REPORT · {os.path.basename(path)} · V4.1（科技深度/财务为辅）· {tier_cn}")
    print("=" * 72)
    ic = {"G": "绿", "Y": "黄", "R": "红", "·": "参考"}
    for n, s, d, t in rows:
        print(f"[{ic[s]}] {pad(n, 18)} {pad(d, 56)} 目标 {t}")

    # 段落体检：按工程数 / 财务数 / 转折分列
    if segs and total:
        print("-" * 72)
        print("段落体检（科技为主 · 查结构失衡与财务扎堆）")
        for k in sorted(segs):
            sk = segs[k]; n = L(sk)
            tk, fk = classify_numbers(sk)
            tn = len(TRANS_RE.findall(sk))
            flag = "  ← ⚠️ 财务扎堆" if len(fk) >= (1 if k == "1" else 2) else ""
            print(f"  段{k}  {n:>4} 字（占比 {n/total*100:>4.0f}%）  "
                  f"工程数 {len(tk):>2}  财务数 {len(fk):>2}  转折 {tn:>2}{flag}")

    # 段 5 专项：判断落点 = 判罚落点
    s5 = segs.get("5", "")
    if s5:
        d5h = scan(s5, SEC_HARD) + scan(s5, PREDICT_HARD) + NEXT_RE.findall(s5)
        d5s = scan(s5, SEC_SOFT) + scan(s5, PREDICT_SOFT)
        d5a = ATTR_RE.findall(s5)
        print("-" * 72)
        if d5h or d5a:
            print("段 5 专项（判断落点 = 判罚落点）  🔴 有雷")
            if d5h: print(f"  硬档命中：{'、'.join(d5h)}")
            if d5a: print(f"  财务归因：{'；'.join(d5a)}")
            print("  → 改法：把判断对象从「这家公司」移到「这件东西/这道工序」。")
        elif d5s:
            print("段 5 专项（判断落点 = 判罚落点）  🟡 人判")
            print(f"  软档命中：{'、'.join(d5s)}")
            print("  → 只要判断对象是工艺/物理瓶颈，不是公司价值，可放行。")
        else:
            print("段 5 专项（判断落点 = 判罚落点）  🟢 干净")
            print("  判断落在东西/工序上，不构成价值判断。")

    # 结构与技术质感（提示项，不计入绿黄红）
    if segs and total:
        print("-" * 72)
        print("科技质感与收口（提示项，不计入绿黄红）")
        s2, s3, s4 = segs.get("2", ""), segs.get("3", ""), segs.get("4", "")

        # 1) 段 1 钩子体检
        t1, f1 = classify_numbers(s1)
        print(f"  段1 物理钩子  工程数 {len(t1)} / 财务数 {len(f1)}   " +
              ("🟢 纯科技开场（自检：前3秒有具象硬件/画面冲突吗？）" if not f1
               else "🔴 开场即抛财务数 → 换成物理极限或反常识工程画面"))

        # 2) 段 3 破局硬支撑
        t3, f3 = classify_numbers(s3)
        print(f"  段3 硬核破局  工程数 {len(t3)} / 财务数 {len(f3)}   " +
              ("🟢 工程参数扎实" if len(t3) >= 1 and len(f3) <= 1
               else ("🟡 财务数偏多 → 用物理尺度/工艺动作替代金额" if len(f3) > 1
                     else "🟡 缺工程锚点 → 补 1 个良率/精度/功耗/尺寸等物理尺度")))

        # 3) 技术过程动词（参考）
        v_hits = scan(body, TECH_VERBS)
        print(f"  技术过程动词  {len(v_hits)} 个   " +
              (f"🟢 画面感足（{'、'.join(v_hits[:8])}）" if len(v_hits) >= 4
               else f"🟡 偏少（{'、'.join(v_hits) or '无'}）→ 多写刻/镀/焊/冷却/衰减/封装等物理动作"))

        # 3b) 感知尺度参照（参考）
        s_hits = sorted(set(SENSORY_RE.findall(body)))
        print(f"  感知尺度翻译  {len(s_hits)} 处   " +
              (f"🟢 有身体感知画面（{'、'.join(s_hits[:5])}）" if s_hits
               else "🟡 暂无生活参照 → 把晦涩参数译成头发丝/电磁炉/名片/做10扔8等画面"))

        # 4) 段 4（长版人梁 / 短版可省略）
        if tier == "long":
            q4 = ('「' in s4) or ('“' in s4) or ('"' in s4)
            if not s4.strip():
                print("  段4 人与产线  🟡 长版缺段 4")
            else:
                print("  段4 人与产线  " + ("🟢 A 档：有引号原话" if q4 else "🟡 B 档：无原话"))

        # 5) 段 5 收口
        hook = re.search(r"下期|下次|下一条|下一集|下一篇", s5) if s5 else None
        bad_act = re.search(r"点赞|三连|评论区聊聊|评论区见|求关注|点个关注|记得关注|双击", s5) if s5 else None
        if bad_act:
            print("  段5 收口      🔴 出现求赞求评 → 删掉，用内容钩替代行为钩")
        elif hook and sig_full:
            print("  段5 收口      🟢 内容钩 + 落款完整")
        elif hook:
            print("  段5 收口      🟡 有内容钩，落款待核（见上方落款项）")
        else:
            print("  段5 收口      🟡 缺下期内容钩 → 补一句：下期拆XXX")

    g = sum(1 for r in rows if r[1] == "G")
    y = sum(1 for r in rows if r[1] == "Y")
    r = sum(1 for r in rows if r[1] == "R")
    print("-" * 72)
    print(f"绿 {g} / 黄 {y} / 红 {r}（字数不计入；科技质感与收口为提示项）")
    if r > 0:
        print("结论：不放行（有红线项，必须修）")
    elif y > 2:
        print("结论：不放行（黄项过多，需返工）")
    elif y > 0:
        print("结论：条件放行（黄项可接受，需人工复核）")
    else:
        print("结论：放行")
    print("=" * 72)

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
