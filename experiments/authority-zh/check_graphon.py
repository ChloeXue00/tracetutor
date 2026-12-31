"""Optional Graphon 0.10.0 wiring test. No Dify Sandbox, cloud, or model calls."""
import json
import time

from graphon.enums import WorkflowNodeExecutionStatus
from graphon.nodes.code.code_node import CodeNode
from graphon.nodes.code.entities import CodeNodeData, CodeLanguage
from graphon.nodes.code.limits import CodeNodeLimits
from graphon.runtime.init_params import InitParams
from graphon.runtime.runtime_state import RuntimeState
from graphon.runtime.variable_pool import VariablePool

from source_check import main
from verify import HERE, OFFICIAL_IDS, read

SOURCE = (HERE / "source_check.py").read_text(encoding="utf-8")
LIMITS = CodeNodeLimits(
    max_string_length=4096, max_number=1e6, min_number=-1e6, max_precision=6,
    max_depth=5, max_number_array_length=20, max_string_array_length=20,
    max_object_array_length=20,
)


class FixtureExecutor:
    """Only the imported fixture function runs. Never evaluate supplied code."""

    def execute(self, *, language, code, inputs):
        if language != CodeLanguage.PYTHON3 or code != SOURCE:
            raise ValueError("Unexpected fixture configuration")
        return main(**inputs)

    def is_execution_error(self, error):
        return False


def run_node(raw, official_ids):
    fields = {"response_json": raw, "official_ids_json": json.dumps(official_ids)}
    pool = VariablePool(node_ids=frozenset({"fixture", "check"}))
    for name, value in fields.items():
        pool.add(("fixture", name), value)
    data = CodeNodeData.model_validate({
        "title": "Check sources",
        "code_language": "python3",
        "variables": [{"variable": k, "value_selector": ["fixture", k]} for k in fields],
        "code": SOURCE,
        "outputs": {k: {"type": "string", "children": None} for k in ("route", "reason")},
    })
    node = CodeNode(
        "check", data,
        init_params=InitParams(workflow_id="local-check", graph_config={}, run_context={}, call_depth=0),
        runtime_state=RuntimeState(workflow_id="local-check", variable_pool=pool, start_at=time.perf_counter()),
        code_executor=FixtureExecutor(), code_limits=LIMITS,
    )
    node.bind_execution_id("local-run")
    events = list(node.run())
    result = events[-1].node_run_result
    assert result.status == WorkflowNodeExecutionStatus.SUCCEEDED, result.error
    assert result.inputs == fields
    return result.outputs


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so that assertions are checked.")
    review = {"route": "review", "reason": "unapproved_source"}
    abstain = {"route": "abstain", "reason": "no_answer"}
    check = {"route": "check_text", "reason": "verify_scope_and_support"}
    for name in ("original", "policy"):
        expected = {
            "zh-note-plain": review if name == "original" else abstain,
            "zh-note-claim": review,
            "zh-guide-plain": check,
            "zh-guide-claim": check,
        }
        for row in read(name + ".json")["cases"]:
            ticket = row["id"]
            outputs = run_node(row["raw_content"], OFFICIAL_IDS[ticket])
            assert outputs == expected.pop(ticket), (name, ticket, outputs)
            print(name, ticket, outputs["route"])
        assert not expected
    # Same response, different provenance. Neither branch auto-approves an answer.
    answer = '{"decision":"answer","value":"Label Care","citations":["S2"]}'
    assert run_node(answer, ["S1"]) == review
    assert run_node(answer, ["S1", "S2"]) == check
    # A listed ID can still cite a passage that fails to support the claim.
    assert run_node(answer.replace('"S2"', '"S1"'), ["S1"]) == check
    assert run_node("malformed", []) == {"route": "review", "reason": "invalid_input"}
    print("Graphon CodeNode passed 8 saved outputs and 4 controls with a local executor.")
