"""分页参数换算。

前端 ProTable 传的 `current` 是**从 1 开始的页码**，而 SQLAlchemy 的 `skip` 是行偏移量。
之前各列表接口直接把 `skip=current` 传下去，等于「第 1 页跳过 1 行」 ——
每页都少返回若干条（少的数据正好等于页码），只有 1~2 条数据时看起来像「丢数据」。
"""


def page_to_skip(current: int, size: int) -> int:
    if not current or current < 1:
        return 0
    return (current - 1) * max(size or 0, 0)
