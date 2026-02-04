# ACW_V2 — LLM-Powered CFD Optimization Agent (Phase 2)

An AI-powered CFD (Computational Fluid Dynamics) optimization agent orchestrated with **LangGraph**, with **AWS Bedrock (Claude 3.7 Sonnet)** driving the agent’s decisions. Includes session persistence + optional **LangSmith** tracing for observability.  
> Project tagline: “Second attempt at the agent CFD workflow, now using anthropic’s MCP.”


## What this does

This project runs an iterative aerodynamic optimization loop:

1) **Generate geometry** (trust-region style parameter changes)  
2) **Evaluate** via a CFD simulator (currently a physics-based mock)  
3) **Decide next action** (generate vs evaluate vs converge) using an LLM  
4) **Converge** based on diminishing returns / max iterations / validity constraints

The agent is **constraint-aware** (e.g., regenerates if **Cl < 0.30**) and persists artifacts per run.


## Status

**Phase 2: COMPLETE ✅**  
Phase 2 adds **AWS Bedrock integration**, **LLM-driven decisions**, **retry logic**, **message history**, and **LangSmith tracing** (optional).  

Planned next: **Phase 3** (FastAPI endpoints + realtime updates + dockerized backend).


## Key features

### Phase 1 ✅
- Project structure + typed state schema
- Mock tools:
  - Geometry generator
  - Physics-based CFD simulator
- CSV-based session history
- LangGraph state machine + CLI runner

### Phase 2 ✅ (NEW)
- **AWS Bedrock** integration (Claude 3.7 Sonnet)
- LLM-powered agent planning + context-aware decisions
- Robust structured output parsing + retry logic (3 attempts)
- Message history stored in state
- Optional **LangSmith** tracing for end-to-end visibility


## Architecture (high-level)

LangGraph flow:

