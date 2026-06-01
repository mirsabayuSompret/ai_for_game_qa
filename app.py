import streamlit as st
import pandas as pd
import time
from storage import Storage
from ai_agent import AIAgent


st.set_page_config(page_title="AI Game QA", layout="wide")

storage = Storage("ai_qa.db")

if "agent" not in st.session_state:
    st.session_state.agent = AIAgent(storage)


def start_agent():
    st.session_state.agent.start()


def stop_agent():
    st.session_state.agent.stop()


with st.sidebar:
    st.header("Controller")
    running = st.button("Start Agent", on_click=start_agent)
    st.button("Stop Agent", on_click=stop_agent)
    st.markdown("---")
    step_delay = st.slider("Step delay (s)", 0.1, 5.0, 1.0, 0.1)
    st.session_state.agent.step_delay = step_delay
    st.markdown("---")
    if st.button("Clear DB"):
        storage.clear()
        st.success("Cleared events and bugs")

tabs = st.tabs(["Live Monitor", "Reports", "About"])

with tabs[0]:
    st.subheader("Live Monitor")
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("**Recent events**")
        events = storage.get_events(200)
        if events:
            df = pd.DataFrame(events)
            df["ts"] = pd.to_datetime(df["ts"])
            st.dataframe(df.sort_values("ts", ascending=False).reset_index(drop=True))
        else:
            st.info("No events yet. Start the agent to generate test activity.")

    with col2:
        bugs = storage.get_bugs()
        st.metric("Total bugs", len(bugs))
        sev_counts = pd.Series([b["severity"] for b in bugs]).value_counts() if bugs else pd.Series()
        st.write(sev_counts.to_dict())

    if st.button("Refresh"):
        st.experimental_rerun()

with tabs[1]:
    st.subheader("Bug Reports")
    bugs = storage.get_bugs()
    if not bugs:
        st.info("No bugs reported yet.")
    else:
        df = pd.DataFrame(bugs)
        df["ts"] = pd.to_datetime(df["ts"])
        df = df.sort_values("ts", ascending=False).reset_index(drop=True)
        sev_filter = st.multiselect("Filter severity", options=df["severity"].unique().tolist(), default=df["severity"].unique().tolist())
        dff = df[df["severity"].isin(sev_filter)]
        st.dataframe(dff)
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Export CSV", csv, file_name="bug_reports.csv")

with tabs[2]:
    st.write("AI for Games QA — MVP")
    st.write("Use the controller in the sidebar to start the simulated agent. The agent will generate events and occasional bug reports.")
