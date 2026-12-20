import logging
import time
from html import escape

import streamlit as st


STAGES = {
    "search": "Search",
    "reader": "Read",
    "writer": "Write",
    "critic": "Review",
}

st.set_page_config(
    page_title="Research Agent",
    page_icon=":material/description:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.html("""
<style>
.stApp {
    --paper: #fffefa;
    --canvas: #f5f3ed;
    --ink: #202923;
    --muted: #526257;
    --line: #cdd5cb;
    --green: #214b3b;
    --sage: #e8ede4;
    background: var(--canvas);
    color: var(--ink);
    color-scheme: light;
}
[data-testid="stHeader"], footer { display: none; }
.stApp [data-testid="stMainBlockContainer"] {
    max-width: 1500px;
    padding: 1.75rem clamp(1rem, 3vw, 3rem) 3rem;
}
.stApp :is(h1, h2, h3, h4, p, li, label, summary) { color: var(--ink); }
.stApp a { color: var(--green); text-underline-offset: 0.18em; }

.st-key-research_header {
    border-bottom: 1px solid var(--line);
    margin-bottom: 0.35rem;
    padding-bottom: 0.95rem;
}
.st-key-research_header h1 {
    font-size: clamp(1.4rem, 3vw, 2rem);
    font-weight: 700;
    letter-spacing: -0.045em;
    line-height: 1.15;
    margin: 0;
    padding: 0;
}
.st-key-research_header [data-testid="stMarkdownContainer"] h1 span {
    color: var(--green);
}

.st-key-research_form { margin-bottom: 0.4rem; }
.st-key-research_form [data-testid="stForm"] { padding: 0; }
.st-key-research_form [data-testid="stWidgetLabel"] p { font-weight: 650; }
.st-key-research_form [data-baseweb="input"] {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 8px;
}
.st-key-research_form input {
    background: var(--paper);
    color: var(--ink);
    caret-color: var(--green);
    min-height: 3rem;
}
.st-key-research_form input::placeholder { color: var(--muted); opacity: 1; }

.st-key-research_form button,
.st-key-report_panel [data-testid="stDownloadButton"] button {
    border-radius: 8px;
    min-height: 2.65rem;
    padding-inline: 1rem;
    transition: background-color 120ms ease, border-color 120ms ease;
}
.st-key-research_form button {
    min-height: 3rem;
    border: 1px solid var(--green);
    background: var(--green);
    color: white;
}
.st-key-research_form button:hover:not(:disabled) {
    background: #173b2d;
    border-color: #173b2d;
}
.st-key-research_form button:disabled {
    background: var(--sage);
    border-color: var(--line);
    color: var(--muted);
}
.st-key-research_form button p { color: inherit; font-weight: 650; }
.st-key-research_form [data-baseweb="input"]:focus-within,
.st-key-research_form button:focus-visible,
.st-key-report_panel :is(button, summary):focus-visible {
    outline: 2px solid var(--green);
    outline-offset: 2px;
}

.st-key-report_panel,
.st-key-progress_panel {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: clamp(1rem, 2vw, 1.75rem);
}
.st-key-report_panel h2,
.st-key-progress_panel h2,
.st-key-progress_panel h3 {
    font-size: clamp(1.15rem, 1.7vw, 1.45rem);
    font-weight: 700;
    letter-spacing: -0.035em;
    line-height: 1.2;
    margin: 0;
    padding: 0;
}
.st-key-report_panel [data-testid="stDownloadButton"] button {
    background: var(--paper);
    border: 1px solid var(--muted);
    color: var(--ink);
}
.st-key-report_panel [data-testid="stDownloadButton"] button:hover {
    background: var(--sage);
    border-color: var(--green);
}
.st-key-report_panel hr,
.st-key-progress_panel hr {
    border-color: var(--line);
    margin: 0;
}
.st-key-report_body [data-testid="stMarkdownContainer"] p,
.st-key-report_body [data-testid="stMarkdownContainer"] li {
    line-height: 1.65;
    overflow-wrap: anywhere;
}
.st-key-report_body :is(h1, .report-topic) {
    font-family: Georgia, "Times New Roman", serif;
    font-size: clamp(2rem, 4vw, 3.5rem);
    font-weight: 500;
    letter-spacing: -0.055em;
    line-height: 1.08;
    margin: 0 0 0.6rem;
    padding: 0;
    overflow-wrap: anywhere;
}
.st-key-report_body :is(h2, h3):not(.report-topic) {
    font-size: 1.25rem;
    letter-spacing: -0.025em;
    padding-block: 0.6rem 0.35rem;
}
.st-key-report_panel .report-placeholder {
    color: var(--muted);
    min-height: 7rem;
    margin: 0;
}
.st-key-report_panel details {
    border: 0;
    border-top: 1px solid var(--line);
    border-radius: 0;
    background: transparent;
}
.st-key-report_panel details summary {
    min-height: 2.75rem;
    padding-inline: 0;
    color: var(--ink);
}
.st-key-report_panel details summary:hover { color: var(--green); }
.st-key-report_panel details summary p { font-weight: 650; }
.st-key-report_panel [data-testid="stText"] {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

ol.research-steps {
    list-style: none;
    position: relative;
    padding: 0;
    margin: 0.2rem 0;
    display: grid;
    gap: 0.7rem;
}
ol.research-steps::before {
    content: "";
    position: absolute;
    top: 1rem;
    bottom: 1rem;
    left: 0.65rem;
    width: 1px;
    background: var(--line);
}
.research-step {
    display: grid;
    grid-template-columns: 1.35rem 1fr auto;
    align-items: center;
    gap: 0.75rem;
    min-height: 2.1rem;
}
.step-marker {
    width: 1.35rem;
    height: 1.35rem;
    border: 1px solid var(--line);
    border-radius: 50%;
    display: grid;
    place-items: center;
    background: var(--paper);
    color: white;
    font-size: 0.85rem;
    line-height: 1;
    z-index: 0;
}
.step-status { color: var(--muted); font-size: 0.88rem; }
.is-complete .step-marker { background: var(--green); border-color: var(--green); }
:is(.is-complete, .is-active) .step-status { color: var(--green); }
.is-active .step-marker { border: 5px solid var(--green); }
.is-failed .step-marker { background: #8a372a; border-color: #8a372a; }
.is-failed .step-status { color: #8a372a; }

@media (max-width: 750px) {
    .st-key-research_workspace > [data-testid="stHorizontalBlock"],
    .st-key-research_form [data-testid="stHorizontalBlock"] {
        flex-direction: column;
    }
    .st-key-research_workspace > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
    .st-key-research_form [data-testid="stColumn"] {
        width: 100% !important;
        flex: 1 1 auto !important;
    }
}
</style>
""")


def start_research():
    topic = st.session_state.topic_input.strip()
    st.session_state.topic_required = not topic
    if topic:
        st.session_state.run_topic = topic
        st.session_state.results = {}
        st.session_state.failed_stage = None
        st.session_state.running = True


def show_progress(slot, results, active_stage=None, failed_stage=None):
    rows = []
    for stage, label in STAGES.items():
        state, status, marker = "waiting", "Waiting", ""
        if stage in results:
            state, status, marker = "complete", "Complete", "✓"
        elif stage == active_stage:
            state, status = "active", "Running"
        elif stage == failed_stage:
            state, status, marker = "failed", "Failed", "!"

        rows.append(
            f'<li class="research-step is-{state}">'
            f'<span class="step-marker" aria-hidden="true">{marker}</span>'
            f'<strong>{label}</strong><span class="step-status">{status}</span>'
            '</li>'
        )

    slot.html('<ol class="research-steps" aria-live="polite">' + "".join(rows) + "</ol>")


def show_report(topic, results, running):
    report = results.get("writer")
    with st.container(key="report_panel"):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            st.markdown("## Research report")
            if report:
                st.download_button(
                    "Download .md",
                    data=report,
                    file_name=f"research_report_{int(time.time())}.md",
                    mime="text/markdown",
                    icon=":material/download:",
                    on_click="ignore",
                )

        st.divider()
        if report:
            with st.container(key="report_body"):
                if not report.lstrip().startswith("# "):
                    st.html(f'<h3 class="report-topic">{escape(topic)}</h3>')
                st.markdown(report)
        else:
            message = "Enter a topic and run research to create a report."
            if running:
                message = "Your report will appear here after the writing step."
            elif st.session_state.failed_stage:
                message = "Run research again to generate a report."
            st.html(f'<p class="report-placeholder">{message}</p>')

        for key, label in (("search", "Search results"), ("reader", "Extracted content")):
            if key in results:
                with st.expander(label):
                    st.text(str(results[key]))


def run_research(topic, results, progress):
    stage = "search"
    try:
        from agents.agents import build_reader_agent, build_search_agent, critic_chain, writer_chain

        search_response = build_search_agent().invoke({
            "messages": [
                ("user", f"Find recent, reliable and detailed information about: {topic}")
            ]
        })
        results["search"] = search_response["messages"][-1].content

        stage = "reader"
        show_progress(progress, results, active_stage=stage)
        reader_response = build_reader_agent().invoke({
            "messages": [(
                "user",
                f"Based on the following search results about '{topic}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{results['search']}"
            )]
        })
        results["reader"] = reader_response["messages"][-1].content

        stage = "writer"
        show_progress(progress, results, active_stage=stage)
        results["writer"] = writer_chain.invoke({
            "topic": topic,
            "research": (
                f"SEARCH RESULTS:\n{results['search']}\n\n"
                f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
            ),
        })

        stage = "critic"
        show_progress(progress, results, active_stage=stage)
        results["critic"] = critic_chain.invoke({"report": results["writer"]})
    except Exception as exc:
        st.session_state.failed_stage = stage
        logging.getLogger(__name__).error(
            "Research failed during %s (%s)", STAGES[stage], type(exc).__name__
        )
    finally:
        st.session_state.running = False
        # Restore the submitted topic after the form is enabled again.
        st.session_state.restore_topic = True

    st.rerun()


st.session_state.setdefault("results", {})
st.session_state.setdefault("running", False)
st.session_state.setdefault("run_topic", "")
st.session_state.setdefault("failed_stage", None)
st.session_state.setdefault("topic_required", False)
results = st.session_state.results
running = st.session_state.running
if st.session_state.pop("restore_topic", False):
    st.session_state.topic_input = st.session_state.run_topic

with st.container(key="research_header"):
    st.markdown("# :material/description: Research Agent")

with st.container(key="research_form"):
    with st.form("topic_form", border=False):
        field, action = st.columns([5, 1], vertical_alignment="bottom")
        field.text_input(
            "Research topic",
            placeholder="How do cities reduce extreme heat?",
            key="topic_input",
            disabled=running,
        )
        action.form_submit_button(
            "Run research",
            type="primary",
            width="stretch",
            disabled=running,
            on_click=start_research,
        )

if st.session_state.topic_required:
    st.warning("Enter a research topic to continue.")
if failed_stage := st.session_state.failed_stage:
    st.error(f"The {STAGES[failed_stage].lower()} step failed. Run research to try again.")

with st.container(key="research_workspace"):
    report_column, progress_column = st.columns([2.1, 1], gap="medium")

    with report_column:
        show_report(st.session_state.run_topic, results, running)

    with progress_column, st.container(key="progress_panel"):
        st.markdown("## Research progress")
        progress = st.empty()
        show_progress(
            progress,
            results,
            active_stage="search" if running else None,
            failed_stage=failed_stage,
        )

        if "critic" in results:
            st.divider()
            st.markdown("### Review notes")
            st.markdown(results["critic"])

if running:
    run_research(st.session_state.run_topic, results, progress)
