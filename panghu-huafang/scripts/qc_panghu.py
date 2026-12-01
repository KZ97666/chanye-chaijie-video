#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
qc_panghu.py · 胖虎的花房 专属合规 + 防串台质检脚本
用法: python3 qc_panghu.py <script.md>
"""
import sys, re

SIG = "这里是胖虎的花房，下期见。"
CROSS_BLEED = ["半只肥猫", "不声不响的卡点", "排雷三问", "第二笔硬账"]
BAN_AI = ["随着","值得注意的是","不难发现","众所周知","让我们拭目以待","综上","总而言之","赋能","抓手","闭环","底层逻辑","堪称"]
BUY = ["买入","卖出","增持","减持","目标价","建议关注","值得配置","可以布局","抄底","上车"]
SEC_HARD = ["股价","市值","市盈率","市净率","市销率","估值","目标市值","低估","高估","重新定价","价值重估","估值修复","上涨空间","拐点","爆发","超预期"]
PREDICT_HARD = ["所以接下来","这意味着","有望","将迎来","即将","拐点已现","才刚刚开始","还没结束"]
FOREIGN_RED = ["卡脖子","弯道超车","大国博弈","科技战","贸易战","举国体制","国家意志","实体清单","管制清单"]
DIVERT_RE = re.compile(r"加微信|微信联系|微信号|关注公众号|私信我|私信领|加V|VX|QQ群|扫码|二维码|主页加")
GUARANTEE = ["保本","稳赚","只赚不亏","零风险","必涨","必赚","躺赚","保证收益","确定收益","闭眼买","绝对安全"]

def main(path):
    txt = open(path, encoding="utf-8").read()
    txt = re.sub(r"^---[\s\S]*?---\s*", "", txt)
    reds = []
    def check_list(name, words):
        hits = [w for w in words if w in txt]
        if hits:
            reds.append(f"[红] {name}: {', '.join(hits)}")
        else:
            print(f"[绿] {name}: 通过")

    if SIG in txt:
        print("[绿] 胖虎的花房专属署名: 在位")
    else:
        reds.append(f"[红] 胖虎的花房专属署名缺失（需含：{SIG}）")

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

    if reds:
        print("\n".join(reds))
        print("结论：不放行（有红线项）")
        sys.exit(1)
    print("结论：放行（胖虎的花房全绿通过）")

if __name__ == "__main__":
    main(sys.argv[1])
