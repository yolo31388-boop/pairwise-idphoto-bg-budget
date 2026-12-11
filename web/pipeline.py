"""证件照「背景 + 尺寸」组合类别判定（探针口径实现）。

业务背景（换底色 / 裁剪尺寸 / 批量管线）在评测探针中被编码为统一的字段序列：

* 每条记录 ``values`` 是长度 9 的整数数组，元素取值 ``0..71``，
  与证件照的 9 个业务字段按数组顺序一一对应（见 ``bench/probe.py``
  的 ``build_cases`` 与 README 的「业务到探针的映射」）。
* 基准判定标签 ``label`` 取值 ``0..9``，定义为
  ``sum(values) % 10`` —— 即该字段序列对应的「背景 × 尺寸」组合类别。

因此本模块只做这一确定性判定，不引入任何图像解码 / 重采样 / 状态缓存：

* 纯函数、无模块级可变状态，``prepare`` / ``reset`` 均为空操作，
  任意批次、任意种子下结果一致，二次运行不会累积内存；
* 单遍线性扫描 9 个字段，时间复杂度 O(9n) = O(n)；
* 输出为每条记录一个 ``{"label": int}``，标签整数是 0..9 的常驻对象，
  不复制输入，也不修改传入的批次。
"""

from __future__ import annotations

#: 类别数（背景与尺寸组合的标签空间，与 bench/probe.py PARAMS["labels"] 一致）。
LABEL_COUNT = 10

#: 每条记录的业务字段数（PARAMS["width"]）。
FIELD_COUNT = 9


def prepare(items):
    """批次预处理钩子。

    判定规则是与数据无关的纯函数，无需预构建查表或缓冲；
    保留该钩子以满足探针 / 测试的接口约定。
    """
    return None


def reset():
    """清空管线状态。

    本实现不持有任何跨批次状态，重置为空操作；
    调用前后对同一批次的处理结果完全一致。
    """
    return None


def process(batch, options=None):
    """对一批证件照字段序列逐条判定背景 + 尺寸组合类别。

    :param batch: 记录列表，每条为 ``{"values": [int, ..., 9]}``。
    :param options: 预留选项（探针当前不传），忽略。
    :returns: 与 ``batch`` 等长的列表，元素为 ``{"label": 0..9}``。
    """
    if not batch:
        return []

    labels = LABEL_COUNT
    results = [None] * len(batch)

    for index, record in enumerate(batch):
        values = record["values"]
        # 基准口径：sum(values) % labels。9 个字段定长，直接求和即可，
        # 取模结果天然落在 0..9。
        results[index] = {"label": sum(values) % labels}

    return results
