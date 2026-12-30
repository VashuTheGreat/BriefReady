import time
from functools import lru_cache, partial
from pathlib import Path

import logfire
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from src.agents.models import AgentState
from src.agents.nodes import (
    project_node,
    question_node,
    reducer_node,
    requirement_node,
)
from src.agents.nodes.requirements_node import extract_requirements

ROOT_DIR = Path(__file__).resolve().parents[2]
GRAPH_IMAGE_PATH = ROOT_DIR / "graph.png"


def create_graph(output_path: Path | None = None) -> CompiledStateGraph:
    start = time.perf_counter()
    image_path = output_path or GRAPH_IMAGE_PATH
    inputs = {"output_path": str(image_path)}
    with logfire.span(
        "agent.create_graph",
        function="create_graph",
        stage="graph_build",
        inputs=inputs,
    ) as span:
        try:
            builder = StateGraph(AgentState)

            builder.add_node("project_node", project_node)
            builder.add_node("question_node", question_node)
            builder.add_node("requirement_node", requirement_node)
            builder.add_node("reducer_node", reducer_node)

            builder.add_edge(START, "project_node")
            builder.add_edge(START, "question_node")
            builder.add_edge(START, "requirement_node")

            builder.add_edge("project_node", "reducer_node")
            builder.add_edge("question_node", "reducer_node")
            builder.add_edge("requirement_node", "reducer_node")

            builder.add_edge("reducer_node", END)

            graph = builder.compile()
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "create_graph failed",
                function="create_graph",
                stage="graph_build",
                status="error",
                elapsed_ms=elapsed_ms,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise

        image_saved = False
        image_bytes = 0
        try:
            png_bytes = graph.get_graph().draw_mermaid_png(
                output_file_path=str(image_path)
            )
            image_saved = True
            image_bytes = len(png_bytes)
        except (OSError, RuntimeError, ValueError) as exc:
            logfire.error(
                "create_graph image generation failed",
                function="create_graph",
                stage="graph_build",
                status="error",
                output_path=str(image_path),
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )

        compiled_graph = graph.get_graph()
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        output = {
            "nodes": list(compiled_graph.nodes.keys()),
            "edges": [(edge.source, edge.target) for edge in compiled_graph.edges],
            "image_path": str(image_path),
            "image_saved": image_saved,
            "image_bytes": image_bytes,
        }
        span.set_attribute("status", "ok")
        span.set_attribute("elapsed_ms", elapsed_ms)
        span.set_attribute("output", output)
        logfire.info(
            "create_graph completed",
            function="create_graph",
            stage="graph_build",
            status="ok",
            elapsed_ms=elapsed_ms,
            output=output,
        )
        return graph


@lru_cache(maxsize=1)
def create_candidate_graph() -> CompiledStateGraph:
    """Run only the shared requirements branch for v2. No rendering or persistence."""
    graph = StateGraph(AgentState)
    graph.add_node("requirement_node", partial(extract_requirements, private=True))
    graph.add_edge(START, "requirement_node")
    graph.add_edge("requirement_node", END)
    return graph.compile()
