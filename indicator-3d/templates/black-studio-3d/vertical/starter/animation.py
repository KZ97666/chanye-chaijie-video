"""为本集建模。stage.py 在 Blender 内注入 studio，每帧先隐藏上一帧的缓存组。"""


def cover(st):
    # 1080 × 1440 透明层。上方为账号、集号和指标名留白。
    raise NotImplementedError("为本集设计独立的封面主体")


def draw(st, t, plan):
    # 每单位 100 px。时间 t 是正片秒数。可用 st.item + st.put 复用网格。
    raise NotImplementedError("用本集算例和 plan 的真实词时驱动动作")
