"""
LangGraph orchestrator for the 11-agent article processing pipeline.
Uses real `langgraph.graph.StateGraph` when `langgraph` is installed (prod requirements),
and executes the exact same ordered deterministic graph in minimal Phase 1 environments.
"""

from app.pipeline.agents import (
    agent_1_source_discovery,
    agent_2_content_extraction,
    agent_3_location_intelligence,
    agent_4_classification,
    agent_5_dedup_clustering,
    agent_6_verification_triage,
    agent_7_summarization,
    agent_8_translation_stub,
    agent_9_audio_stub,
    agent_10_recommendation_hook,
    agent_11_editorial_gate,
)
from app.pipeline.state import ArticlePipelineState

PIPELINE_STEPS = [
    ("source_discovery", agent_1_source_discovery),
    ("content_extraction", agent_2_content_extraction),
    ("location_intelligence", agent_3_location_intelligence),
    ("classification", agent_4_classification),
    ("dedup_clustering", agent_5_dedup_clustering),
    ("verification_triage", agent_6_verification_triage),
    ("summarization", agent_7_summarization),
    ("translation_ready", agent_8_translation_stub),
    ("audio_ready", agent_9_audio_stub),
    ("recommendation_ready", agent_10_recommendation_hook),
    ("editorial_gate", agent_11_editorial_gate),
]


def _build_langgraph():
    try:
        from langgraph.graph import END, StateGraph

        builder = StateGraph(ArticlePipelineState)
        for name, fn in PIPELINE_STEPS:
            builder.add_node(name, fn)
        builder.set_entry_point(PIPELINE_STEPS[0][0])
        for idx in range(len(PIPELINE_STEPS) - 1):
            builder.add_edge(PIPELINE_STEPS[idx][0], PIPELINE_STEPS[idx + 1][0])
        builder.add_edge(PIPELINE_STEPS[-1][0], END)
        return builder.compile()
    except ImportError:
        return None


_COMPILED_GRAPH = _build_langgraph()


def run_article_pipeline(initial_state: ArticlePipelineState) -> ArticlePipelineState:
    state: ArticlePipelineState = {**initial_state, "trace": []}
    if _COMPILED_GRAPH is not None:
        state["pipeline_engine"] = "langgraph"
        return _COMPILED_GRAPH.invoke(state)

    state["pipeline_engine"] = "deterministic-sequential"
    for _, step_fn in PIPELINE_STEPS:
        state = step_fn(state)
    return state
