"""Portable black-studio project contract (Extended copy for EP06-15). No network access."""

from pathlib import Path
import math, json, hashlib, re
from decimal import Decimal as D, ROUND_HALF_UP

HOME = Path(__file__).resolve().parent
FPS = 24
HEAD = 12
SPEAKER = "multi_male_dayi_v3_uranus_bigtts"
MODEL = "doubao-seed-tts-3.0"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def write(p, obj):
    Path(p).write_text(
        json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def digest(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def stamp(t):
    n = round(t * 1000)
    return "%02d:%02d:%02d,%03d" % (n // 3600000, n // 60000 % 60, n // 1000 % 60, n % 1000)


def subtitles(cues):
    return "".join(
        f"{i + 1}\n{stamp(a)} --> {stamp(b)}\n{txt}\n\n" for i, (a, b, txt) in enumerate(cues)
    ).encode("utf-8-sig")


def check_cues(cues, duration):
    require(cues, "字幕为空")
    prev = HEAD / FPS
    for i, (a, b, text) in enumerate(cues, 1):
        require(
            prev <= a < b <= duration + 0.001 and round(a * 1000) < round(b * 1000),
            f"字幕 {i} 越界或重叠",
        )
        require(text.strip() and "\n" not in text and "\r" not in text, f"字幕 {i} 空行或意外断句")
        prev = b


def _q2(v):
    return str(v.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def _ema_series(closes, n):
    require(n >= 1 and len(closes) >= 1, "EMA 周期或序列无效")
    a_num, a_den, prev_w = D(2), D(n + 1), D(n - 1)
    cur = closes[0]
    out = [cur]
    for c in closes[1:]:
        cur = (a_num * c + prev_w * cur) / a_den
        out.append(cur)
    return out


def _sma_last(closes, n):
    require(n >= 1 and len(closes) >= n, f"SMA({n}) 预热样本不足")
    return sum(closes[-n:]) / D(n)


def check_numbers(data):
    results = []
    for row in data:
        kind = row["type"]
        raw = row["input"]
        if kind == "day":
            values = [D(str(v)) for v in raw]
            require(all(v.is_finite() for v in values) and len(values) == 3, "day 参数错误")
            prev, o, c = values
            require(min(values) > 0, "模拟价格须为正")
            pct = ((c - prev) * 100 / prev).quantize(D(".01"), rounding=ROUND_HALF_UP)
            out = ["阳" if c > o else "阴" if c < o else "平", str(pct)]
        elif kind == "ratio":
            values = [D(str(v)) for v in raw]
            require(all(v.is_finite() for v in values) and len(values) == 2, "ratio 参数错误")
            a, b = values
            require(a > 0 and b >= 0, "数量或分母无效")
            out = [format((b / a).normalize(), "f")]
        elif kind == "week":
            values = [D(str(v)) for v in raw]
            require(all(v.is_finite() for v in values), "非有限数")
            require(len(values) >= 4 and len(values) % 4 == 0, "每个交易日按开、高、低、收填写")
            for o, h, l, c in zip(*[values[j::4] for j in range(4)]):
                require(0 < l <= min(o, c) <= max(o, c) <= h, "高低价顺序不成立")
            out = [str(v) for v in (values[0], max(values[1::4]), min(values[2::4]), values[-1])]
        elif kind == "diff_pct":
            # [base, target] -> [diff, pct]
            values = [D(str(v)) for v in raw]
            require(len(values) == 2 and all(v.is_finite() for v in values) and values[0] > 0, "diff_pct 参数无效")
            base, target = values
            diff = target - base
            pct = (diff * D(100)) / base
            out = [_q2(diff), _q2(pct)]
        elif kind == "ema":
            # {"period": N, "closes": [...]} -> [last_ema]
            n = int(raw["period"])
            closes = [D(str(v)) for v in raw["closes"]]
            require(all(v.is_finite() and v > 0 for v in closes), "ema 序列无效")
            out = [_q2(_ema_series(closes, n)[-1])]
        elif kind == "double_ema":
            # {"period": N, "closes": [...]} -> [ema1_last, ema2_last]
            n = int(raw["period"])
            closes = [D(str(v)) for v in raw["closes"]]
            require(all(v.is_finite() and v > 0 for v in closes), "double_ema 序列无效")
            e1 = _ema_series(closes, n)
            e2 = _ema_series(e1, n)
            out = [_q2(e1[-1]), _q2(e2[-1])]
        elif kind == "multi_ma":
            # {"periods": [14,28,57,114], "closes": [...]} -> [ma_avg]
            periods = [int(p) for p in raw["periods"]]
            closes = [D(str(v)) for v in raw["closes"]]
            require(periods and all(v.is_finite() and v > 0 for v in closes), "multi_ma 序列无效")
            mas = [_sma_last(closes, p) for p in periods]
            avg = sum(mas) / D(len(mas))
            out = [_q2(avg)]
        elif kind == "vwap":
            # {"trades": [[price, qty], ...]} -> [cum_amt, cum_qty, vwap]
            trades = raw["trades"]
            require(trades, "vwap 成交为空")
            amt = D(0)
            qty = D(0)
            for p, q in trades:
                dp, dq = D(str(p)), D(str(q))
                require(dp > 0 and dq > 0, "vwap 价格数量须为正")
                amt += dp * dq
                qty += dq
            out = [_q2(amt), str(int(qty)) if qty == int(qty) else str(qty), _q2(amt / qty)]
        elif kind == "cost_basis":
            # {"init_qty": q0, "init_price": p0, "ops": [[qty_delta, price, fee], ...]}
            # Net cash outflow divided by ending qty (only valid if end_qty > 0)
            q0 = D(str(raw["init_qty"]))
            p0 = D(str(raw["init_price"]))
            require(q0 > 0 and p0 > 0, "初始持仓无效")
            qty = q0
            net_cash = q0 * p0
            total_fee = D(0)
            for dq_r, pr_r, fee_r in raw["ops"]:
                dq, pr, fee = D(str(dq_r)), D(str(pr_r)), D(str(fee_r))
                require(pr > 0 and fee >= 0 and qty + dq >= 0, "持仓变动无效")
                qty += dq
                net_cash += dq * pr + fee
                total_fee += fee
            require(qty > 0, "期末数量须为正才可算均价")
            out = [str(int(qty)), _q2(net_cash), _q2(total_fee), _q2(net_cash / qty)]
        elif kind == "turnover":
            # [volume, float_shares] -> [turnover_pct]
            values = [D(str(v)) for v in raw]
            require(len(values) == 2 and values[1] > 0 and values[0] >= 0, "换手率分母无效")
            pct = (values[0] * D(100)) / values[1]
            out = [_q2(pct)]
        elif kind == "kdj_j":
            # {"hlc": [[h, l, c], ...], "n": 9, "k0": 50, "d0": 50} -> [k, d, j]
            hlc = [[D(str(x)) for x in row_hlc] for row_hlc in raw["hlc"]]
            n = int(raw.get("n", 9))
            require(len(hlc) >= n and n >= 1, "KDJ 样本不足")
            k = D(str(raw.get("k0", 50)))
            d = D(str(raw.get("d0", 50)))
            for i in range(n - 1, len(hlc)):
                win = hlc[i - n + 1 : i + 1]
                hh = max(x[0] for x in win)
                ll = min(x[1] for x in win)
                c = hlc[i][2]
                require(hh >= ll and ll <= c <= hh, "KDJ 高低收顺序不成立")
                rsv = D(50) if hh == ll else (c - ll) * D(100) / (hh - ll)
                k = (D(2) * k + rsv) / D(3)
                d = (D(2) * d + k) / D(3)
            j = D(3) * k - D(2) * d
            out = [_q2(k), _q2(d), _q2(j)]
        elif kind == "vol_ratio":
            # {"history": [...], "today": v} -> [avg_hist, ratio]
            hist = [D(str(v)) for v in raw["history"]]
            today = D(str(raw["today"]))
            require(hist and all(v > 0 for v in hist) and today >= 0, "量能序列无效")
            avg = sum(hist) / D(len(hist))
            out = [_q2(avg), _q2(today / avg)]
        else:
            raise ValueError("需为本期公式新增独立验算 " + kind)
        require(out == row["expect"], f"{kind} 计算得到 {out}，稿件为 {row['expect']}")
        results.append(out)
    require(results, "请先补齐算例")
    return results


def slug(name):
    require(
        re.fullmatch("[a-z][a-z0-9_]{0,47}", name) is not None, "段名须为小写英文、下划线和数字"
    )
    return name
