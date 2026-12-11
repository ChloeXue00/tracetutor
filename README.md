# TraceTutor

当技术支持人员手边只有几条产品文档时，TraceTutor 返回可直接核对的短答案和对应来源。文档缺失、版本不符或冲突无解时，模型返回结构化拒答。输入使用显式提供的证据包，避免把检索效果混入后训练评测。

## 运行本地 Demo

打开 `demo.html` 可查看本次模型的实际响应、原始证据和预期答案。可用 Python 3 与本机 Ollama 中已安装的 `qwen3.5:9b` 重跑。

```bash
python3 trace_tutor.py check
python3 trace_tutor.py evaluate --model qwen3.5:9b --output baseline-qwen35.json
python3 render_demo.py baseline-qwen35.json demo.html
python3 prepare_sft.py sft-smoke.jsonl
```

2026-11-26 本地实跑 16 条原创合成工单，10 条应回答，6 条应拒答。Qwen3.5 9B 的 JSON 格式 16/16，决策 15/16，答案与引用均正确 14/16。在 6 条应拒答案例里误答 1 条。两条偏差分别来自跨文档查找只完成第一跳，以及把未验证留言用作答案。原始输出与预期均在 `baseline-qwen35.json`。

2026-11-27 用同一组工单复跑，增加证据链查找、来源可信度规则及 Ollama 输出约束后达到 16/16，拒答误答从 1/6 降至 0/6。[本地回归记录](qwen-dev/README.md)

`exact_match` 要求决策、字面值和引用集合全部匹配。`answered_on_abstain` 统计信息不足仍作答的情况。工单、产品和训练样本均为原创合成数据。正式对照集 `nemotron-holdout.json` 已冻结，共 24 条，回答与拒答各 12 条。导出脚本检查 72 条 SFT 样本的题面、来源 ID 和来源文本与对照集及本地回归题没有重合。24 条对照集的模型评测仍待运行。
