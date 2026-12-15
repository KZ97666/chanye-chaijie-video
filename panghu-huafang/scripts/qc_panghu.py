#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
qc_panghu.py · 胖虎的花房 专属合规 + 防串台 + 真人感质检脚本
用法: python3 qc_panghu.py <script.md> [--lib <半只肥猫成稿目录>]

红灯（不放行）：原有合规/防串台项 + 2026-12-07 新增「缺 ai_declare 声明」。
黄灯（放行但需逐条说明）：2026-12-07 新增 套话开头 / 与主号近 30 天主体重叠 / 单段口播数字过密。
规则依据：references/传播力与真人感升级.md
"""
import sys, re, os, glob, time

SIG = "这里是胖虎的花房，下期见。"
CROSS_BLEED = ["半只肥猫", "逻辑黑箱", "罗辑黑箱", "不声不响的卡点", "排雷三问", "第二笔硬账"]
BAN_AI = ["随着","值得注意的是","不难发现","众所周知","让我们拭目以待","综上","总而言之","赋能","抓手","闭环","底层逻辑","堪称"]
BUY = ["买入","卖出","增持","减持","目标价","建议关注","值得配置","可以布局","抄底","上车"]
SEC_HARD = ["股价","市值","市盈率","市净率","市销率","估值","目标市值","低估","高估","重新定价","价值重估","估值修复","上涨空间","拐点","爆发","超预期"]
PREDICT_HARD = ["所以接下来","这意味着","有望","将迎来","即将","拐点已现","才刚刚开始","还没结束"]
FOREIGN_RED = ["卡脖子","弯道超车","大国博弈","科技战","贸易战","举国体制","国家意志","实体清单","管制清单"]
DIVERT_RE = re.compile(r"加微信|微信联系|微信号|关注公众号|私信我|私信领|加V|VX|QQ群|扫码|二维码|主页加")
GUARANTEE = ["保本","稳赚","只赚不亏","零风险","必涨","必赚","躺赚","保证收益","确定收益","闭眼买","绝对安全"]

# 2026-12-07 新增
CLICHE_OPEN = re.compile(r"(最近刷到|今天刷到|都在刷|你敢信吗|你知道[^。？]{0,20}吗|你见过[^。？]{0,20}吗|你发现没有)")
BIG_NUM = re.compile(r"([0-9零一二三四五六七八九十百千两点]+(?:亿|万)|百分之[零一二三四五六七八九十点]+|\d+(?:\.\d+)?%)")
DEFAULT_LIB = os.path.expanduser("~/WorkBuddy/公众号成稿")


def main(path, lib):
    raw = open(path, encoding="utf-8").read()
    fm = re.match(r"^---([\s\S]*?)---\s*", raw)
    txt = raw[fm.end():] if fm else raw
    reds, yellows = [], []

    def check_list(name, words):
        hits = [w for w in words if w in txt]
        if hits:
            reds.append(f"[红] {name}: {', '.join(hits)}")
        else:
            print(f"[绿] {name}: 通过")

    if txt.rstrip().endswith(SIG):
        print("[绿] 胖虎的花房专属署名: 在位")
    else:
        reds.append(f"[红] 胖虎的花房专属署名缺失（需含：{SIG}）")

    # AI 标识声明（法规要求，缺失判红）
    if fm and re.search(r"^[ \t]*ai_declare[ \t]*:[ \t]*[^\s#]+", fm.group(1), re.M):
        print("[绿] AI 生成合成内容声明（ai_declare）: 在位")
    else:
        reds.append("[红] 缺 AI 声明：script.md 顶部 frontmatter 需写 ai_declare（如：配音为AI合成；画面含AI生成插画），发布时后台同步勾选")

    check_list("防串台检查（严禁半只肥猫口头禅）", CROSS_BLEED)
    check_list("AI模板腔", BAN_AI)
    check_list("买卖建议词", BUY)
    check_list("证券指向硬词", SEC_HARD)
    check_list("预测句式", PREDICT_HARD)
    check_list("涉外红线词", FOREIGN_RED)
    check_list("承诺性表述", GUARANTEE)
    if DIVERT_RE.search(txt):
        reds.append("[红] 命中站外导流词")
    else:
        print("[绿] 站外导流检查: 通过")

    # —— 黄灯：真人感与传播力 ——
    spoken = [l.strip() for l in txt.split("\n")
              if l.strip() and not l.strip().startswith(("#", "【", ">", "<!--", "|", "-"))]
    if spoken:
        m = CLICHE_OPEN.search(spoken[0][:60])
        if m:
            yellows.append(f"[黄] 套话开头「{m.group(1)}」：换物件/数字/场景/吐槽四型之一")
    for i, seg in enumerate(re.split(r"\n\s*\n", txt)):
        body = "\n".join(l for l in seg.split("\n")
                         if not l.strip().startswith(("#", "【", ">", "<!--", "|")))
        n = len(BIG_NUM.findall(body))
        if n > 2:
            yellows.append(f"[黄] 第 {i+1} 段口播念出 {n} 个大数字（建议 ≤2，其余上屏或删）")
    if os.path.isdir(lib):
        cutoff = time.time() - 30 * 86400
        subjects = set()
        for f in glob.glob(os.path.join(lib, "*.md")):
            if os.path.getmtime(f) >= cutoff:
                name = os.path.basename(f).split("：")[0]
                if 2 <= len(name) <= 6:
                    subjects.add(name)
        hit = sorted(s for s in subjects if s in txt)
        if hit:
            yellows.append(f"[黄] 与主号近 30 天写过的主体重叠：{'、'.join(hit)}（间隔 ≥7 天、换生活化切口、不复用主号标题数字）")

    for y in yellows:
        print(y)
    if reds:
        print("\n".join(reds))
        print("结论：不放行（有红线项）")
        sys.exit(1)
    if yellows:
        print(f"结论：放行（{len(yellows)} 个黄灯，交付时逐条说明已改或保留理由）")
    else:
        print("结论：放行（胖虎的花房全绿通过）")


if __name__ == "__main__":
    args = sys.argv[1:]
    lib = DEFAULT_LIB
    if "--lib" in args:
        lib = args[args.index("--lib") + 1]
    main([a for a in args if not a.startswith("--") and a != lib][0], lib)
