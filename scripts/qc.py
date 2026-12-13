#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
qc.py · 口播稿定量质检 V5.3（爆款八条 · 跟拍爆款 · 不限时长 · 尽量还原原文 · 2026-12-13 用户定案）
用法: python3 qc.py <稿子.md> [--tier short|long] [--brand heixiang|feimao] [--source 原作.txt]
稿子格式: 【1 钩子】【2 第一站·XX】…【N 揭晓与收尾】（第 1 段=钩子，最后一段=揭晓与收尾，不限段数）
手册: ~/.gemini/config/skills/_video-core/docs/SCRIPT-PLAYBOOK.md

V5.2 相对 V5.0：
- 取消 2–4 分钟时长硬限制，按原文体量自然展开（支持 ≥10 段，长稿数字上限按篇幅弹性放宽）。
- 跟拍以「尽量还原原文」为主，--source 8 字片段重复度放宽至 ≤60%（≤40% 绿 / 40–60% 黄 / >60% 红）。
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
    parts = re.split(r"【\s*(\d+)\s*[^】]*】", t)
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


# =====================================================================
# V5.0 跟拍爆款新增词表（2026-12-13 用户定案）
# =====================================================================
BANNED_V5 = ["死穴", "物理反派", "反派", "物理墙", "硬核", "死死摁住", "离谱", "癫", "炸裂",
             "王炸", "颠覆", "杀疯了", "慢着", "先别急着欢呼", "关注我", "带你看懂"]
# 证券指向：保留硬红（直接指向交易），其余降为黄灯人判
SEC_HARD_V5 = ["目标价", "目标市值", "低估", "高估", "上涨空间", "市值空间", "估值修复", "价值重估", "重新定价"]
SEC_SOFT_V5 = ["股价", "市值", "市盈率", "市净率", "市销率", "估值", "拐点", "爆发", "超预期"] + SEC_SOFT
ANALOGY_RE = re.compile(r"就像|好比|像是|相当于|你可以把.{0,8}理解成|说白了|打个比方|类似于|跟.{1,6}一样")
TRANSLATE_RE = re.compile(r"倍|相当于|差了|一半|翻了|是.{0,6}的.{0,3}(?:几|[一二三四五六七八九十两\d]+)倍|每.{0,4}100|100.{0,4}里|几成|[一二三四五六七八九两]成|代")
CALLBACK_RE = re.compile(r"回到开头|回头看|所以你看|所以回到|开头那个|开头的问题|所以下次")
NEXT_Q_RE = re.compile(r"那[^。！？\n]{0,20}？")
BRANDS = {"heixiang": "逻辑黑箱", "feimao": "半只肥猫"}
OTHER_BRANDS = ["逻辑黑箱", "半只肥猫", "胖虎的花房"]
LABEL_RE = re.compile(r"【\s*(\d+)\s*([^】]*)】")


HUMAN_RE = re.compile(r"说实话|老实说|我算了|我发现|我第一次|没想到|我个人|我当时|我记得|我也觉得|我一开始|我查了|我翻")
HYPE_TONE_RE = re.compile(r"恐怖|可怕|吓人|惊人|疯狂|彻底|史诗级|碾压|血洗|暴打|狂飙|天塌|完蛋|必死|一夜之间|全网都")


def shingles(s, n=8):
    s = "".join(c for c in s if c not in PUNCT)
    return {s[i:i + n] for i in range(max(0, len(s) - n + 1))}


def first_sentence(s):
    s = s.strip()
    m = re.split(r"[。！？?!\n]", s, maxsplit=1)
    return m[0] if m else s


def main(path, tier=None, brand="heixiang", source=None):
    body, segs = load(path)
    raw = open(path, encoding="utf-8").read()
    GOLD = "〔金句〕"
    gold_lines = []
    for ln in re.split(r"[\n]", raw):
        if GOLD in ln:
            for piece in re.split(r"(?<=[。！？])", ln):
                if GOLD in piece:
                    gold_lines.append(piece.replace(GOLD, "").strip())
    body = body.replace(GOLD, "")
    segs = {k: v.replace(GOLD, "") for k, v in segs.items()}
    labels = LABEL_RE.findall(raw)
    total = L(body)
    if tier not in ("short", "long"):
        tier = "short" if total <= SHORT_MAX else "long"
    tier_cn = "短版" if tier == "short" else "完整版（不限时长）"
    brand_cn = BRANDS.get(brand, "逻辑黑箱")

    cl = [L(x) for x in CLAUSE.split(body) if L(x) > 0]
    med = st.median(cl) if cl else 0
    c16 = sum(1 for x in cl if x <= 16) / len(cl) * 100 if cl else 0
    mins = total / RATE

    tech_all, fin_all = classify_numbers(body)
    n_all = len(tech_all) + len(fin_all)

    rows = []
    def add(name, ok, detail, target):
        rows.append((name, ok, detail, target))

    add("字数 / 时长", "·", f"{total} 字 ≈ {int(mins)}分{int(mins % 1 * 60):02d}秒（{tier_cn}）",
        "不限时长，按原文自然展开")

    # ---------- A. 结构：跟着走骨架 ----------
    keys = sorted(segs.keys(), key=int)
    if not keys:
        add("段落结构", "R", "未检测到【数字 名称】段标记", "【1 钩子】…【N 揭晓与收尾】")
        s1, sN = body, ""
    else:
        s1, sN = segs.get(keys[0], ""), segs.get(keys[-1], "")
        n_mid = len(keys) - 2
        need = 2 if tier == "short" else 3
        add("段落结构", "G" if n_mid >= need else ("Y" if n_mid >= need - 1 else "R"),
            f"{len(keys)} 段（中间站点 {max(n_mid,0)} 段）", f"站点 ≥{need} 段")
        r1 = L(s1) / total if total else 0
        add("钩子段占比", "G" if r1 <= 0.20 else ("Y" if r1 <= 0.26 else "R"), f"{r1*100:.0f}%", "≤20%")
        rN = L(sN) / total if total else 0
        add("收尾段占比", "G" if 0.05 <= rN <= 0.30 else "Y", f"{rN*100:.0f}%", "5–30%")

    # ---------- B. 钩子 ----------
    fs = first_sentence(s1)
    has_you = "你" in fs
    first3 = s1[:60]
    q_early = ("？" in first3) or ("?" in first3) or bool(re.search(r"吗|呢|什么|哪|谁|怎么|为什么|多少", first3))
    contrast = bool(re.search(r"反|却|竟|但|可|偏偏|不是|只有|居然", fs))
    hits = [n for n, ok in (("有你", has_you), ("有问题", q_early), ("有反差", contrast)) if ok]
    if has_you and q_early:
        hk = "G"
    elif hits:
        hk = "Y"
    else:
        hk = "R"
    add("钩子抓手", hk, f"首句：{fs[:20]}｜" + ("、".join(hits) or "无你/无问题/无反差"),
        "首句有\"你\" + 前 60 字问出问题")
    acr1 = sorted({a for a in ACRONYM_RE.findall(s1) if a not in COMMON_ACRONYMS and not a.islower()})
    add("钩子段零缩写", "G" if not acr1 else "R", "无" if not acr1 else "命中：" + "、".join(acr1), "0 个")
    flip = bool(re.search(r"你可能|可能会说|你以为|很多人以为|没错|对，|不是，|但这只是", s1))
    add("常识答案 + 翻转", "G" if flip else "Y", "有" if flip else "缺\"你可能以为……没错，但……\"", "建议有")

    # ---------- C. 推进与可听性 ----------
    nq = body.count("？") + body.count("?")
    need_q = max(2, round(total / 160)) if tier == "long" else 2
    add("问题密度", "G" if nq >= need_q else ("Y" if nq >= need_q * 0.6 else "R"),
        f"{nq} 个问号（约每 {total // max(nq,1)} 字一个）", f"≥{need_q} 个")
    na = len(ANALOGY_RE.findall(body))
    need_a = 1 if tier == "short" else 3
    add("生活化比喻", "G" if na >= need_a else "Y", f"{na} 处", f"≥{need_a} 处")
    add("一口气中位", "G" if med <= 12 else ("Y" if med <= 14 else "R"), f"{med:.1f} 字", "≤12")
    add("≤16字占比", "G" if c16 >= 70 else ("Y" if c16 >= 62 else "R"), f"{c16:.1f}%", "≥70%")

    # ---------- D. 数字（放宽，查翻译；超长稿按篇幅弹性放宽） ----------
    cap_g, cap_r = (10, 14) if tier == "short" else (max(30, round(total / 35)), max(40, round(total / 25)))
    add("全片数字总量", "G" if n_all <= cap_g else ("Y" if n_all <= cap_r else "R"),
        f"{n_all} 个（工程 {len(tech_all)} / 财务 {len(fin_all)}）", f"≤{cap_g} 个")
    nt = len(TRANSLATE_RE.findall(body))
    need_t = max(1, n_all // 4)
    add("数字翻译", "G" if nt >= need_t else "Y", f"{nt} 处倍数/对比/换算", f"≥{need_t} 处")

    # ---------- E. 收尾 ----------
    cb = bool(CALLBACK_RE.search(sN)) or ("所以" in sN)
    add("结尾回答开头", "G" if cb else "Y", "有回扣" if cb else "缺\"所以回到开头……\"", "必须回扣")
    bad_act = re.search(r"点赞|三连|评论区聊聊|评论区见|求关注|点个关注|记得关注|双击", body)
    add("求赞求关注", "G" if not bad_act else "R", "无" if not bad_act else f"命中：{bad_act.group(0)}", "0 处")

    # ---------- F. 品牌隔离 ----------
    others = [b for b in OTHER_BRANDS if b != brand_cn and b in body]
    add("账号串台", "G" if not others else "R", "无" if not others else "出现：" + "、".join(others),
        f"只署 {brand_cn}")

    # ---------- G. 禁用词与 AI 腔 ----------
    hb = scan(body, BANNED_V5)
    add("V5 禁用词", "G" if not hb else "R", "无" if not hb else "命中：" + "、".join(hb), "0 处")
    hit = [w for w in BAN_AI if w in body]
    add("AI 模板腔", "G" if not hit else "R", "无" if not hit else "命中：" + "、".join(hit), "0 处")
    hit_abs = scan(body, ABSTRACT_PPT)
    add("抽象PPT腔", "G" if not hit_abs else ("Y" if len(hit_abs) == 1 else "R"),
        "无" if not hit_abs else "命中：" + "、".join(hit_abs), "0 处")
    hit_hype = sorted(set(CHEAP_HYPE_RE.findall(body)))
    add("震惊体/假互动", "G" if not hit_hype else "R", "无" if not hit_hype else "命中：" + "、".join(hit_hype), "0 处")
    acros = sorted({a for a in ACRONYM_RE.findall(body) if a not in COMMON_ACRONYMS and not a.islower()})
    cap_a = 3 if tier == "short" else 6
    add("专业英文缩写", "G" if len(acros) <= cap_a else ("Y" if len(acros) <= cap_a + 2 else "R"),
        "无" if not acros else f"{len(acros)} 种（{'、'.join(acros[:8])}）", f"≤{cap_a} 种")

    # ---------- G2. 爆款八条（V5.3） ----------
    n_you = body.count("你")
    need_you = 3 if tier == "short" else 8
    add("观众视角\"你\"", "G" if n_you >= need_you else "Y", f"{n_you} 次", f"≥{need_you} 次")
    human = HUMAN_RE.findall(body)
    need_h = 1 if tier == "short" else 2
    add("真人表达", "G" if len(human) >= need_h else "Y",
        "无" if not human else f"{len(human)} 处（{'、'.join(sorted(set(human))[:4])}）", f"≥{need_h} 处")
    if not gold_lines:
        add("可复述金句", "Y", "未用〔金句〕标出", "标 1–2 句，≤25 字")
    else:
        too_long = [g for g in gold_lines if L(g) > 25]
        add("可复述金句", "G" if not too_long and len(gold_lines) <= 3 else "Y",
            f"{len(gold_lines)} 句" + (f"；超 25 字：{too_long[0][:16]}…" if too_long else ""), "1–2 句，≤25 字")
    hyp = len(HYPE_TONE_RE.findall(body))
    add("吓唬/夸大腔", "G" if hyp == 0 else ("Y" if hyp <= 2 else "R"),
        "无" if hyp == 0 else f"{hyp} 处（{'、'.join(sorted(set(HYPE_TONE_RE.findall(body)))[:5])}）", "0 处")

    # ---------- H. 封号级红线（保留） ----------
    hitb = [w for w in BUY if w in body]
    add("买卖建议词", "G" if not hitb else "R", "无" if not hitb else "命中：" + "、".join(hitb), "0 处")
    hp = PRICE.findall(body)
    add("价格/区间", "G" if not hp else "R", "无" if not hp else f"命中：{hp}", "0 处")
    h_div = DIVERT_RE.findall(body)
    add("站外导流", "G" if not h_div else "R", "无" if not h_div else "命中：" + "、".join(sorted(set(h_div))), "0 处")
    h_gua = scan(body, GUARANTEE)
    add("承诺性表述", "G" if not h_gua else "R", "无" if not h_gua else "命中：" + "、".join(h_gua), "0 处")
    h_emo = EMO_RE.findall(body)
    add("情绪煽动", "G" if not h_emo else "R", "无" if not h_emo else "命中：" + "、".join(set(h_emo)), "0 处")
    nx = NEXT_RE.findall(body)
    add("\"下一个XX\"", "G" if not nx else "R", "无" if not nx else "命中：" + "、".join(nx), "0 处")

    # ---------- I. 降为黄灯的人判项 ----------
    sh, ss = scan(body, SEC_HARD_V5), scan(body, SEC_SOFT_V5)
    add("证券指向词", "R" if sh else ("Y" if ss else "G"),
        ("硬：" + "、".join(sh)) if sh else (("软：" + "、".join(ss) + "（人判）") if ss else "无"), "硬词 0 处")
    fr = scan(body, FOREIGN_RED) + FOREIGN_PAIR.findall(body)
    add("涉外框架", "Y" if fr else "G", "无" if not fr else "命中：" + "、".join(fr) + "（人判：克制陈述可放行）", "人判")
    ph = scan(body, PREDICT_HARD)
    add("预测句式", "Y" if ph else "G", "无" if not ph else "命中：" + "、".join(ph) + "（人判）", "人判")

    # ---------- J. 跟拍原创度 ----------
    if source:
        try:
            src = open(source, encoding="utf-8").read()
            a, b = shingles(body), shingles(src)
            ov = len(a & b) / len(a) * 100 if a else 0
            add("跟拍重复度", "G" if ov <= 40 else ("Y" if ov <= 60 else "R"),
                f"{ov:.1f}%（8 字片段与原作重合）", "≤60%（≤40% 最佳）")
        except OSError:
            add("跟拍重复度", "R", f"读不到原作：{source}", "提供 source.txt")
    else:
        add("跟拍重复度", "·", "未提供 --source（跟拍稿必须提供）", "≤60%")

    # ---------- 输出 ----------
    print("=" * 76)
    print(f"QC REPORT · {os.path.basename(path)} · V5.3 爆款文案 · {tier_cn} · {brand_cn}")
    print("=" * 76)
    ic = {"G": "绿", "Y": "黄", "R": "红", "·": "参考"}
    for n, s, d, t in rows:
        print(f"[{ic[s]}] {pad(n, 16)} {pad(d, 58)} 目标 {t}")

    if segs and total:
        print("-" * 76)
        print("段落体检（每站四件套：数字 / 比喻 / 推进问题）")
        lab = {k: v for k, v in labels}
        for k in keys:
            sk = segs[k]; n = L(sk)
            tk, fk = classify_numbers(sk)
            q = sk.count("？") + sk.count("?")
            an = len(ANALOGY_RE.findall(sk))
            mid = k not in (keys[0], keys[-1])
            miss = []
            if mid:
                if not (tk or fk): miss.append("缺数字")
                if not an: miss.append("缺比喻")
                if not q and not NEXT_Q_RE.search(sk): miss.append("缺推进问题")
            flag = ("  ← " + "/".join(miss)) if miss else ""
            print(f"  段{k} {pad(lab.get(k, '').strip()[:10], 20)} {n:>4} 字  数字 {len(tk)+len(fk):>2}  "
                  f"比喻 {an:>2}  问号 {q:>2}{flag}")

    g = sum(1 for r in rows if r[1] == "G")
    y = sum(1 for r in rows if r[1] == "Y")
    r = sum(1 for r in rows if r[1] == "R")
    print("-" * 76)
    print(f"绿 {g} / 黄 {y} / 红 {r}")
    if r > 0:
        print("结论：不放行（有红项，必须修）")
    elif y > 4:
        print("结论：不放行（黄项过多，需返工）")
    elif y > 0:
        print("结论：条件放行（黄项需人工复核）")
    else:
        print("结论：放行")
    print("=" * 76)
    return r


if __name__ == "__main__":
    argv = sys.argv[1:]
    opts = {"tier": None, "brand": "heixiang", "source": None}
    files = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a.startswith("--") and "=" in a:
            k, v = a[2:].split("=", 1); opts[k] = v
        elif a in ("--tier", "--brand", "--source") and i + 1 < len(argv):
            opts[a[2:]] = argv[i + 1]; i += 1
        elif not a.startswith("--"):
            files.append(a)
        i += 1
    red = main(files[0] if files else "draft.md", opts["tier"], opts["brand"], opts["source"])
    sys.exit(1 if red else 0)
