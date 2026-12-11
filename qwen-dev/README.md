# Qwen3.5 9B 本地回归实验

2026-11-27，在同一台机器、同一模型（Ollama `qwen3.5:9b`，ID `56671c2ab938`）和同一组 16 条工单上，完整正确数从 14 条提高到 16 条。评分同时比较决策、字面值和引用集合。解码设置为 `think=false`、`temperature=0`、`seed=42`、`num_predict=128`。

| 版本 | 完全正确 | 应拒答却回答 | 观察 |
|---|---:|---:|---|
| 原提示词复跑 | 14/16 | 1/6 | 重现中间路由编号与不可信留言两个旧问题 |
| 增加证据适用性和来源可信度 | 15/16 | 0/6 | 正确拒答，仍停留在路由编号 |
| 增加两步查表示例 | 15/16 | 0/6 | 两条旧失败均修复，出现裸数字类型错误 |
| 进一步明确数字写法 | 13/16 | 0/6 | 数字已按字符串输出，三条拒答带了额外引用 |
| 两步查表示例加输出约束 | 15/16 | 0/6 | 引用全部正确，数字病例仍返回错误字符串 |
| 两步查表、明确数字写法、输出约束 | 16/16 | 0/6 | 原有两条失败修复，其余 14 条均通过 |

最终提示词要求把中间编号解析成题目指定类型的值，沿途核对版本和地区，并引用整条证据链。Pollen 工单从 `NX-4` 改答 `Print Calibration`，引用路由表和北区目录。Falcon 工单只有匿名留言声称某队列是官方值，最终输出 `{"decision":"abstain","value":null,"citations":[]}`。Ollama 的输出 Schema 限定回答为非空字符串及引用列表，拒答固定为空值和空引用。 [Ollama 结构化输出](https://docs.ollama.com/capabilities/structured-outputs)

在 TraceTutor 项目目录重跑：

```bash
python3 trace_tutor.py evaluate --model qwen3.5:9b --output qwen-dev/original-rerun.json
python3 trace_tutor.py evaluate --model qwen3.5:9b \
  --prompt-file qwen-dev/explicit-types-prompt.txt \
  --output-schema qwen-dev/response-schema.json \
  --output qwen-dev/typed-structured-run.json
```

开发集按这 16 条工单的实际输出迭代，结果适用于本地回归。独立的 24 条工单保留给 Nemotron 正式对照，本次未用于推理或调参。原始模型输出与预期可在 [原提示词结果](original-rerun.json) 和 [最终复跑结果](typed-structured-run.json) 中逐条复核。
