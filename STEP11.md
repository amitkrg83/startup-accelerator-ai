# Step 11 · Founder desk

Use Python 3.12 and the virtual environment from your existing startup-accelerator-ai project. This add-on includes a standalone demo. Azure mode uses your own Step 9 workflow and Step 10 instrumentation.

1. Copy app.py, demo_graph.py and test_ui.py beside main.py in the project root. The included monitoring.py is the Step 10 copy. Keep your existing copy if you already have it. There is no need to edit main.py.
2. Run python -m unittest -v test_ui from the project root. These three offline tests use simulated events. The manual-review message is expected.
3. Run python -m streamlit run app.py --server.address localhost and open http://localhost:8501.
4. Choose Offline demo, set Maximum revisions to 2 and click Run demo. Compare the two scorecards in Peer review and select slide 9 in Pitch deck. Set the limit to 0 and rerun to demonstrate manual review. The fixed case uses abbreviated slide content, simulated scores and simulated token counts. It never contacts Azure or ChromaDB.
5. Choose Azure workflow and supply a startup domain, for example AI payment reconciliation for community banks. Enable memory only after configuring Step 8. Select Generate pitch. Actual calls incur charges. Watch the active node in the status panel. An approval on the first draft is valid.
6. Under Downloads save the Markdown pitch, HTML trace or full ZIP. The ZIP contains the run state and may include prior memory content. Review it before sharing. The Step 10 monitor writes separate logs under logs/ui. Step 9 still overwrites the fixed JSON files in outputs.
7. Stop Streamlit with Control+C. Keep .env, logs, outputs and chroma_db out of source control. This is a local, single-user demo. Use one active run at a time with synthetic data. A founder ID only filters memory. It is not an authentication control.

Tested with Streamlit 1.68.0 and LangGraph 1.3.3. For a standalone offline demo, run python -m pip install streamlit==1.68.0 langgraph==1.3.3. The Azure workflow requires the rest of your Step 10 project, including workflows/graph.py, config, agents, models, prompts, memory and .env. If a workflow fails, use the failure report and check the terminal. If metrics are empty, confirm that all 11 nodes use register and that the five chat calls and embedding call use record_usage.
