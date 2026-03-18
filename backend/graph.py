from langgraph.graph import END, StateGraph

from agents.director import run_director
from agents.librarian import run_librarian
from agents.manim_coder import run_manim_coder
from agents.screenwriter import run_screenwriter
from state import VideoGenState


def route_after_manim(state: VideoGenState) -> str:
    if state["status"] == "assembling":
        return "director"
    if state["status"] == "failed":
        return END
    return "manim_coder"


def build_graph():
    graph = StateGraph(VideoGenState)
    graph.add_node("librarian", run_librarian)
    graph.add_node("screenwriter", run_screenwriter)
    graph.add_node("manim_coder", run_manim_coder)
    graph.add_node("director", run_director)

    graph.set_entry_point("librarian")
    graph.add_edge("librarian", "screenwriter")
    graph.add_edge("screenwriter", "manim_coder")
    graph.add_conditional_edges("manim_coder", route_after_manim)
    graph.add_edge("director", END)

    return graph.compile()
