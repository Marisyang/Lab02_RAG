# Lab02 RAG 混合检索与消融

本地实验包含 BM25、2048 维哈希 TF-IDF、图谱一跳扩展和 RRF 融合。语料有 15 个知识点、4 门课程。项目只使用 Python 3.9+ 标准库。

## 运行

Windows 可双击 `start_lab2.bat`。也可在项目目录运行：

```sh
python server.py
```

打开 http://127.0.0.1:8765/ 。网页可切换课程与检索模式、查看各路分值和排名、运行评测。新课程“数字媒体设计基础”提供练习和即时反馈，答题状态只保留在当前页面。

## 复现评测

```sh
python evaluate.py
python -m unittest -v
```

- `data/queries.json`：10 条查询及预期知识点 ID。
- `results/summary.csv`、`results/details.csv`：本机实测的汇总和逐题结果。
- `data/kg_mycourse.json`：新增课程语料和练习。
- `no_graph` 融合 BM25 和向量，`no_vector` 融合 BM25 和图谱。

本次六种配置的 Top-1 和 Top-3 均为 8/10。耗时为单次本机运行数据，重新运行会覆盖 CSV。
