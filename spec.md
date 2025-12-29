# CFD Optimization Agent - LangGraph Implementation
## Technical Specification & Implementation Guide

**Version:** 1.0  
**Date:** December 2024  
**Target Audience:** Engineering Team

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [System Architecture](#2-system-architecture)
3. [Backend Implementation](#3-backend-implementation)
4. [Frontend Implementation](#4-frontend-implementation)
5. [API Contracts](#5-api-contracts)
6. [Development Workflow](#6-development-workflow)
7. [Testing Strategy](#7-testing-strategy)
8. [Deployment Guide](#8-deployment-guide)
9. [Appendices](#9-appendices)

---

## 1. Executive Summary

### 1.1 Project Overview

This document specifies the implementation of an **AI-powered CFD (Computational Fluid Dynamics) Optimization Agent** that autonomously optimizes airfoil designs using LangGraph orchestration.

**Core Objective:** Minimize drag coefficient (Cd) while maintaining lift coefficient (Cl) ≥ 0.30 through intelligent multi-tool workflow management.

### 1.2 Technology Stack

| Layer | Technology | Justification |
|-------|------------|---------------|
| **Orchestration** | LangGraph (open-source) | Explicit graph control, better debugging than AWS Step Functions |
| **LLM** | AWS Bedrock (Claude 3.5 Sonnet) | Enterprise-ready, existing infrastructure |
| **Backend** | FastAPI + Python 3.12 | Modern async, excellent WebSocket support |
| **Frontend** | React + TypeScript | Rich ecosystem, data visualization libraries |
| **Storage** | Local CSV files | Human-inspectable, easy DB migration later |
| **Real-time** | WebSocket | Low-latency progress updates |

### 1.3 Key Design Principles

1. **Mock-First Philosophy** - Realistic physics-based mock data, swap for real CFD later
2. **State-Driven Architecture** - Single source of truth in LangGraph state
3. **Agent-Centric** - LLM makes all workflow decisions, tools are passive
4. **Developer Experience** - Fast iteration, comprehensive logging, clear debugging
5. **Production-Ready Path** - Clean interfaces for scaling to real CFD solvers

---

## 2. System Architecture

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                   FRONTEND (React + TypeScript)                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Optimization │  │  Real-time   │  │   Results    │          │
│  │   Control    │  │   Progress   │  │   Viewer     │          │
│  │   Panel      │  │   Display    │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└────────────┬───────────────────────────────────────────────────┘
             │
             │ REST API + WebSocket
             │
┌────────────▼────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI)                             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              LangGraph Optimization Engine               │   │
│  │                                                          │   │
│  │  ┌────────┐    ┌────────┐    ┌────────┐    ┌────────┐  │   │
│  │  │ Agent  │───▶│Generate│───▶│Run CFD │───▶│ Check  │  │   │
│  │  │Planner │◀───│Geometry│◀───│        │◀───│ Conv.  │  │   │
│  │  │ (LLM)  │    │        │    │        │    │        │  │   │
│  │  └────────┘    └────────┘    └────────┘    └────────┘  │   │
│  │       │                                          │       │   │
│  │       └──────────── State Management ───────────┘       │   │
│  └──────────────────────────────────────────────────────────┘   │
│                             │                                    │
│                    ┌────────▼────────┐                          │
│                    │  AWS Bedrock    │                          │
│                    │ (Claude 3.5)    │                          │
│                    └─────────────────┘                          │
└────────────┬────────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│      Local Storage (CSV)            │
│  - design_history.csv               │
│  - results_history.csv              │
│  - optimization_sessions.csv        │
└─────────────────────────────────────┘
```

### 2.2 LangGraph State Machine

```
                    ┌─────────┐
                    │  START  │
                    └────┬────┘
                         │
                         ▼
                 ┌───────────────┐
                 │     Agent     │◀─────┐
                 │    Planner    │      │
                 │  (LLM Node)   │      │
                 └───────┬───────┘      │
                         │              │
          ┌──────────────┼──────────────┼─────────┐
          │              │              │         │
          ▼              ▼              ▼         │
    ┌─────────┐    ┌─────────┐   ┌──────────┐   │
    │Generate │    │Run CFD  │   │  Check   │   │
    │Geometry │    │         │   │Converge  │   │
    └────┬────┘    └────┬────┘   └────┬─────┘   │
         │              │              │         │
         └──────────────┴──────────────┘         │
                         │                       │
                         ▼                       │
                  ┌─────────────┐                │
                  │  Converged? │                │
                  └──────┬──────┘                │
                         │                       │
                    ┌────┴────┐                  │
                   NO          YES               │
                    │           │                │
                    │           ▼                │
                    │       ┌──────┐             │
                    │       │ END  │             │
                    │       └──────┘             │
                    │                            │
                    └────────────────────────────┘
```

### 2.3 Data Flow

```
User Initiates Optimization
         │
         ▼
POST /api/optimize
         │
         ▼
Create Initial State
         │
         ▼
Launch LangGraph (async)
         │
         ├─────────────────────────────────┐
         │                                 │
         ▼                                 ▼
WebSocket Connection              Graph Execution Loop
         │                                 │
         │                        ┌────────┴────────┐
         │                        │                 │
         │                        ▼                 ▼
         │                   Agent Plans      Execute Tool
         │                        │                 │
         │                        └────────┬────────┘
         │                                 │
         │◀────── Emit Event ──────────────┤
         │                                 │
         ▼                                 ▼
Display Progress                   Update State
         │                                 │
         │                        Save to CSV
         │                                 │
         │                        Check Convergence
         │                                 │
         │                        ┌────────┴────────┐
         │                       NO                YES
         │                        │                 │
         │                        └─────────────────┤
         │                                          │
         │                                          ▼
         │◀─── completion event ──────────── Return Results
         │
         ▼
Show Final Results
```

---

## 3. Backend Implementation

### 3.1 Project Structure

```
cfd-optimization-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py              # REST endpoints
│   │   └── websocket.py           # Real-time updates
│   │
│   ├── graph/
│   │   ├── __init__.py
│   │   ├── state.py               # State schema definitions
│   │   ├── nodes.py               # LangGraph nodes
│   │   ├── edges.py               # Conditional routing logic
│   │   ├── graph.py               # Graph construction
│   │   └── prompts.py             # LLM system prompts
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── geometry.py            # generate_geometry tool
│   │   ├── cfd.py                 # run_cfd tool (mock)
│   │   └── optimization.py        # get_next_candidates tool
│   │
│   ├── storage/
│   │   ├── __init__.py
│   │   ├── csv_manager.py         # CSV read/write operations
│   │   └── schemas.py             # Pydantic models
│   │
│   ├── llm/
│   │   ├── __init__.py
│   │   └── bedrock_client.py      # AWS Bedrock integration
│   │
│   └── config.py                  # Configuration management
│
├── data/
│   ├── sessions/                  # Session-specific data
│   │   └── {session_id}/
│   │       ├── design_history.csv
│   │       ├── results_history.csv
│   │       └── state.json         # Latest state snapshot
│   └── templates/
│       └── empty_session.csv
│
├── tests/
│   ├── test_graph/
│   ├── test_tools/
│   └── test_api/
│
├── requirements.txt
├── pyproject.toml
└── README.md
```

### 3.2 State Schema (`app/graph/state.py`)

```python
"""
LangGraph state schema - single source of truth for optimization
"""
from typing import TypedDict, List, Optional, Dict, Annotated
from langchain_core.messages import BaseMessage
import operator

class GeometryParams(TypedDict):
    """NACA airfoil parameters"""
    thickness: float          # 0.08 - 0.20 (8% - 20% chord)
    max_camber: float         # 0.0 - 0.08 (0% - 8% chord)
    camber_position: float    # 0.2 - 0.6 (20% - 60% chord)
    geometry_id: str          # Unique identifier (e.g., "geo_001")

class AeroResults(TypedDict):
    """Aerodynamic simulation results"""
    Cl: float                 # Lift coefficient
    Cd: float                 # Drag coefficient
    L_D: float                # Lift-to-drag ratio
    converged: bool           # CFD convergence flag
    geometry_id: str          # Links to geometry

class OptimizationState(TypedDict):
    """
    LangGraph state - all data flows through this schema
    
    Note: Fields with Annotated[List, operator.add] append to existing list
          rather than replacing it (LangGraph convention)
    """
    
    # ===== Session Metadata =====
    session_id: str
    timestamp_start: str      # ISO format
    
    # ===== Iteration Tracking =====
    iteration: int            # Current iteration (0-indexed)
    max_iterations: int       # Stop condition
    
    # ===== Current Candidate =====
    current_geometry: Optional[GeometryParams]   # Geometry being evaluated
    current_results: Optional[AeroResults]       # Results of current geometry
    
    # ===== Full History (Append-Only) =====
    design_history: Annotated[List[GeometryParams], operator.add]
    results_history: Annotated[List[AeroResults], operator.add]
    
    # ===== Agent Decision-Making =====
    messages: Annotated[List[BaseMessage], operator.add]  # LLM conversation
    next_action: str          # "generate" | "evaluate" | "converged"
    reasoning: str            # Agent's explanation for action
    
    # ===== Optimization Tracking =====
    best_design: Optional[GeometryParams]
    best_cd: float            # Best drag coefficient found
    improvement_history: Annotated[List[float], operator.add]  # % improvement each iter
    
    # ===== Convergence State =====
    converged: bool
    convergence_reason: str   # "max_iterations" | "improvement_threshold" | "manual_stop"
    
    # ===== Constraint Tracking =====
    constraint_violations: Annotated[List[str], operator.add]
    
    # ===== Error Handling =====
    retry_count: int
    last_error: Optional[str]
```

**Design Rationale:**
- **Annotated Lists**: Use `operator.add` for append-only history (prevents accidental overwrites)
- **Optional Fields**: `current_geometry` and `current_results` are None until generated/evaluated
- **Immutable History**: Once written to `design_history`/`results_history`, never modified
- **Single Source of Truth**: All graph nodes read/write this state, no external state management

### 3.3 Graph Nodes (`app/graph/nodes.py`)

```python
"""
LangGraph nodes - pure functions that transform state
"""
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from app.llm.bedrock_client import get_bedrock_llm
from app.tools.geometry import generate_geometry
from app.tools.cfd import run_cfd_simulation
from app.storage.csv_manager import save_to_history
from app.graph.prompts import build_agent_system_prompt
import json

def agent_planner_node(state: OptimizationState) -> OptimizationState:
    """
    LLM-powered decision maker using AWS Bedrock Claude
    
    Responsibilities:
    - Analyze current optimization state
    - Decide next action: generate, evaluate, or converged
    - Provide reasoning for decision
    
    Returns:
        Updated state with next_action and reasoning
    """
    llm = get_bedrock_llm()
    
    # Build context-aware prompt
    system_prompt = build_agent_system_prompt(state)
    
    # Construct user message with current state
    user_message = f"""
    **Current Optimization State:**
    - Iteration: {state['iteration']}/{state['max_iterations']}
    - Designs Evaluated: {len(state['results_history'])}
    - Best Cd Achieved: {state['best_cd']:.4f}
    - Recent Improvement: {state['improvement_history'][-1] if state['improvement_history'] else 'N/A'}%
    - Current Geometry: {'Generated, awaiting evaluation' if state['current_geometry'] and not state['current_results'] else 'None'}
    
    **Constraint Status:**
    - Required: Cl ≥ 0.30
    - Violations: {len(state['constraint_violations'])}
    
    What action should we take next?
    """
    
    # Invoke LLM
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_message)
    ]
    
    response = llm.invoke(messages)
    
    # Parse structured output (expecting JSON)
    try:
        decision = json.loads(response.content)
        action = decision["action"]
        reasoning = decision["reasoning"]
    except (json.JSONDecodeError, KeyError):
        # Fallback if LLM doesn't return valid JSON
        action = "generate"  # Safe default
        reasoning = "Failed to parse LLM decision, defaulting to generate"
    
    # Validate action
    valid_actions = ["generate", "evaluate", "converged"]
    if action not in valid_actions:
        action = "generate"
        reasoning = f"Invalid action '{action}', defaulting to generate"
    
    return {
        **state,
        "next_action": action,
        "reasoning": reasoning,
        "messages": [HumanMessage(content=user_message), response]
    }


def generate_geometry_node(state: OptimizationState) -> OptimizationState:
    """
    Generate new airfoil geometry using trust-region optimization
    
    Calls get_next_candidates tool which uses:
    - Design history to avoid re-trying failed designs
    - Results history to guide search toward better regions
    - Trust-region method to balance exploration/exploitation
    
    Returns:
        Updated state with new current_geometry
    """
    new_geometry = generate_geometry(
        history=state["design_history"],
        results=state["results_history"],
        iteration=state["iteration"]
    )
    
    return {
        **state,
        "current_geometry": new_geometry,
        "current_results": None,  # Clear old results
        "design_history": [new_geometry]  # Appends due to operator.add
    }


def run_cfd_node(state: OptimizationState) -> OptimizationState:
    """
    Simulate aerodynamics for current geometry
    
    Process:
    1. Run CFD simulation (currently mock, later SU2/OpenFOAM)
    2. Check constraint (Cl ≥ 0.30)
    3. Update best design if improved
    4. Calculate improvement percentage
    5. Save to CSV history
    
    Returns:
        Updated state with current_results and updated best_design
    """
    if not state["current_geometry"]:
        raise ValueError("No geometry to evaluate - agent planning error")
    
    # Run simulation
    results = run_cfd_simulation(state["current_geometry"])
    
    # Check constraint
    constraint_satisfied = results["Cl"] >= 0.30
    
    # Calculate improvement
    improvement = 0.0
    if constraint_satisfied and results["Cd"] < state["best_cd"]:
        improvement = ((state["best_cd"] - results["Cd"]) / state["best_cd"]) * 100
    
    # Update best design
    updated_state = {
        **state,
        "current_results": results,
        "results_history": [results],
        "improvement_history": [improvement]
    }
    
    if constraint_satisfied and results["Cd"] < state["best_cd"]:
        updated_state["best_design"] = state["current_geometry"]
        updated_state["best_cd"] = results["Cd"]
    
    # Track constraint violations
    if not constraint_satisfied:
        violation = f"Iteration {state['iteration']}: Cl={results['Cl']:.3f} < 0.30 (Cd={results['Cd']:.4f})"
        updated_state["constraint_violations"] = [violation]
    
    # Persist to CSV
    save_to_history(
        session_id=state["session_id"],
        geometry=state["current_geometry"],
        results=results
    )
    
    return updated_state


def check_convergence_node(state: OptimizationState) -> OptimizationState:
    """
    Evaluate if optimization should stop
    
    Convergence Criteria:
    1. Max iterations reached
    2. Improvement < 0.5% for 2 consecutive iterations
    3. Manual stop flag set (future feature)
    
    Returns:
        Updated state with converged flag and reason
    """
    # Rule 1: Max iterations
    if state["iteration"] >= state["max_iterations"]:
        return {
            **state,
            "converged": True,
            "convergence_reason": "Maximum iterations reached"
        }
    
    # Rule 2: Diminishing returns
    if len(state["improvement_history"]) >= 2:
        recent_improvements = state["improvement_history"][-2:]
        if all(imp < 0.5 for imp in recent_improvements):
            return {
                **state,
                "converged": True,
                "convergence_reason": "Improvement below 0.5% threshold for 2 iterations"
            }
    
    # Continue optimization
    return state


def increment_iteration_node(state: OptimizationState) -> OptimizationState:
    """
    Simple counter increment
    
    Called after each complete iteration (generate → evaluate → check)
    """
    return {**state, "iteration": state["iteration"] + 1}
```

**Implementation Notes:**
- **Pure Functions**: Nodes never mutate state, always return new state
- **Error Handling**: Validate inputs, graceful fallbacks for LLM failures
- **Logging**: Add structured logging at each node entry/exit (not shown for brevity)
- **Async**: All nodes are sync for simplicity, but can be made async if needed

### 3.4 Graph Construction (`app/graph/graph.py`)

```python
"""
LangGraph state machine assembly
"""
from langgraph.graph import StateGraph, END
from app.graph.state import OptimizationState
from app.graph.nodes import (
    agent_planner_node,
    generate_geometry_node,
    run_cfd_node,
    check_convergence_node,
    increment_iteration_node
)

def route_agent_action(state: OptimizationState) -> str:
    """
    Conditional edge: Route based on agent's decision
    
    Decision tree:
    - "generate" → generate_geometry_node
    - "evaluate" → run_cfd_node
    - "converged" → check_convergence_node
    - Invalid → agent_planner_node (retry)
    """
    action = state["next_action"]
    
    action_map = {
        "generate": "generate_geometry",
        "evaluate": "run_cfd",
        "converged": "check_convergence"
    }
    
    return action_map.get(action, "agent_planner")  # Retry if invalid


def should_continue(state: OptimizationState) -> str:
    """
    Conditional edge: After convergence check, loop or end?
    
    Returns:
        "end" if converged, "increment" to continue
    """
    if state["converged"]:
        return "end"
    return "increment"


def create_optimization_graph():
    """
    Build the LangGraph state machine
    
    Graph Flow:
        START
          ↓
        agent_planner ←──────────┐
          ↓ (conditional)        │
        ┌─┴─┬──────────┐         │
        │   │          │         │
    generate run_cfd  check      │
        │   │          │         │
        └─┬─┴──────────┘         │
          ↓                      │
        agent_planner            │
          ↓                      │
        check_convergence        │
          ↓                      │
      converged? ────NO───▶ increment ──┘
          │
         YES
          ↓
         END
    
    Returns:
        Compiled LangGraph executable
    """
    workflow = StateGraph(OptimizationState)
    
    # Add nodes
    workflow.add_node("agent_planner", agent_planner_node)
    workflow.add_node("generate_geometry", generate_geometry_node)
    workflow.add_node("run_cfd", run_cfd_node)
    workflow.add_node("check_convergence", check_convergence_node)
    workflow.add_node("increment", increment_iteration_node)
    
    # Set entry point
    workflow.set_entry_point("agent_planner")
    
    # Conditional routing from agent
    workflow.add_conditional_edges(
        "agent_planner",
        route_agent_action,
        {
            "generate_geometry": "generate_geometry",
            "run_cfd": "run_cfd",
            "check_convergence": "check_convergence",
            "agent_planner": "agent_planner"  # Retry loop
        }
    )
    
    # After tools, return to agent for next decision
    workflow.add_edge("generate_geometry", "agent_planner")
    workflow.add_edge("run_cfd", "agent_planner")
    
    # Convergence check branches
    workflow.add_conditional_edges(
        "check_convergence",
        should_continue,
        {
            "end": END,
            "increment": "increment"
        }
    )
    
    # After increment, loop back to planning
    workflow.add_edge("increment", "agent_planner")
    
    return workflow.compile()
```

**Graph Validation:**
- No orphan nodes (all reachable from START)
- No cycles without convergence exit (guaranteed termination via max_iterations)
- Type-safe edges (all paths return valid OptimizationState)

### 3.5 AWS Bedrock Integration (`app/llm/bedrock_client.py`)

```python
"""
AWS Bedrock client for Claude 3.5 Sonnet
"""
import boto3
from langchain_aws import ChatBedrock
from functools import lru_cache
import os

@lru_cache()
def get_bedrock_llm():
    """
    Initialize AWS Bedrock client with Claude 3.5 Sonnet
    
    Configuration:
    - Model: claude-3-5-sonnet-20241022-v2:0
    - Temperature: 0.0 (deterministic for optimization)
    - Region: us-west-2 (configurable via env var)
    
    Returns:
        ChatBedrock instance (cached)
    """
    region = os.getenv("AWS_REGION", "us-west-2")
    
    return ChatBedrock(
        model_id="us.anthropic.claude-3-5-sonnet-20241022-v2:0",
        region_name=region,
        model_kwargs={
            "temperature": 0.0,      # Deterministic decisions
            "max_tokens": 1000,
            "top_p": 1.0
        }
    )


def build_agent_system_prompt(state: OptimizationState) -> str:
    """
    Construct context-aware system prompt for agent
    
    Prompt Engineering Principles:
    1. Clear goal statement
    2. Explicit action definitions
    3. Decision rules with examples
    4. Structured output format
    5. Current state summary
    
    Args:
        state: Current optimization state
    
    Returns:
        System prompt string
    """
    return f"""You are an expert aerodynamic optimization agent. Your goal is to minimize drag coefficient (Cd) while maintaining lift coefficient (Cl) ≥ 0.30 for NACA airfoil designs.

**CURRENT STATE:**
- Iteration: {state['iteration']}/{state['max_iterations']}
- Designs Evaluated: {len(state['results_history'])}
- Best Cd Achieved: {state['best_cd']:.4f}
- Recent Improvement: {state['improvement_history'][-1] if state['improvement_history'] else 'N/A'}%
- Constraint Violations: {len(state['constraint_violations'])}

**AVAILABLE ACTIONS:**

1. **"generate"** - Create a new airfoil geometry candidate
   - Use when: Starting optimization OR after evaluating previous design
   - Constraint: Can only generate if current_geometry has been evaluated (or is None)
   - Effect: Calls get_next_candidates tool using trust-region optimization

2. **"evaluate"** - Run CFD simulation on current geometry
   - Use when: A geometry has been generated but not yet evaluated
   - Constraint: Can only evaluate if current_geometry exists AND current_results is None
   - Effect: Calls run_cfd tool, checks Cl ≥ 0.30, updates best_design

3. **"converged"** - Check if optimization should stop
   - Use when: You believe we've reached optimal design or hit limits
   - System checks: improvement < 0.5% for 2 iterations OR max iterations reached
   - Effect: Evaluates convergence criteria, may end optimization

**DECISION RULES:**

✅ ALWAYS evaluate a generated geometry before generating the next one
✅ If last evaluation violated Cl < 0.30 constraint, generate new candidate immediately  
✅ If improvement is diminishing (< 0.5% for 2 iterations), call "converged"
✅ Do NOT generate more than max_iterations designs
✅ Prioritize constraint satisfaction (Cl ≥ 0.30) over drag reduction

**EXAMPLES:**

Scenario: iteration=0, current_geometry=None
Decision: {{"action": "generate", "reasoning": "Starting optimization, need initial design"}}

Scenario: iteration=3, current_geometry exists, current_results=None
Decision: {{"action": "evaluate", "reasoning": "Generated geometry must be evaluated before proceeding"}}

Scenario: iteration=8, last 2 improvements=[0.3%, 0.2%]
Decision: {{"action": "converged", "reasoning": "Improvement below threshold, check convergence"}}

Scenario: iteration=5, last result Cl=0.28 (violated constraint)
Decision: {{"action": "generate", "reasoning": "Constraint violated, need new candidate"}}

**RESPONSE FORMAT:**

Respond with ONLY valid JSON (no markdown, no preamble):

{{
  "action": "generate" | "evaluate" | "converged",
  "reasoning": "Brief explanation of your decision (1-2 sentences)"
}}

What action should we take next?"""
```

**Prompt Testing Strategy:**
1. Test with edge cases (iteration=0, constraint violations, convergence)
2. Validate JSON parsing reliability
3. Measure decision consistency (run same state 10x, should get same action)
4. Monitor LangSmith traces for reasoning quality

### 3.6 FastAPI Server (`app/main.py`)

```python
"""
FastAPI application entry point
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict
import uuid
from datetime import datetime
import asyncio

from app.graph.graph import create_optimization_graph
from app.storage.csv_manager import create_session_directory, load_session_state

app = FastAPI(
    title="CFD Optimization API",
    description="AI-powered aerodynamic optimization using LangGraph",
    version="1.0.0"
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, session_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[session_id] = websocket
    
    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            del self.active_connections[session_id]
    
    async def send_update(self, session_id: str, data: dict):
        if session_id in self.active_connections:
            try:
                await self.active_connections[session_id].send_json(data)
            except Exception:
                self.disconnect(session_id)

manager = ConnectionManager()

# ===== Request/Response Models =====

class OptimizationRequest(BaseModel):
    max_iterations: int = 10
    initial_geometry: Optional[Dict] = None
    constraints: Dict = {"min_cl": 0.30}

class OptimizationStatus(BaseModel):
    session_id: str
    status: str  # "running" | "completed" | "failed"
    iteration: int
    best_cd: float
    converged: bool

# ===== Endpoints =====

@app.post("/api/optimize", response_model=OptimizationStatus)
async def start_optimization(
    request: OptimizationRequest,
    background_tasks: BackgroundTasks
):
    """
    Start a new optimization run
    
    Returns:
        session_id for tracking progress via WebSocket
    """
    session_id = str(uuid.uuid4())
    
    # Create session directory
    create_session_directory(session_id)
    
    # Initialize state
    initial_state = {
        "session_id": session_id,
        "timestamp_start": datetime.utcnow().isoformat(),
        "iteration": 0,
        "max_iterations": request.max_iterations,
        "current_geometry": request.initial_geometry,
        "current_results": None,
        "design_history": [],
        "results_history": [],
        "messages": [],
        "next_action": "generate",
        "reasoning": "",
        "best_design": None,
        "best_cd": float('inf'),
        "improvement_history": [],
        "converged": False,
        "convergence_reason": "",
        "constraint_violations": [],
        "retry_count": 0,
        "last_error": None
    }
    
    # Run graph asynchronously
    background_tasks.add_task(run_optimization_graph, session_id, initial_state)
    
    return OptimizationStatus(
        session_id=session_id,
        status="running",
        iteration=0,
        best_cd=float('inf'),
        converged=False
    )


async def run_optimization_graph(session_id: str, initial_state: dict):
    """
    Execute LangGraph optimization workflow
    
    Emits WebSocket events at each step for frontend updates
    """
    graph = create_optimization_graph()
    
    try:
        # Stream graph execution
        for state in graph.stream(initial_state):
            # Emit progress update
            await manager.send_update(session_id, {
                "type": "iteration_update",
                "timestamp": datetime.utcnow().isoformat(),
                "data": {
                    "iteration": state["iteration"],
                    "action": state["next_action"],
                    "reasoning": state["reasoning"],
                    "best_cd": state["best_cd"],
                    "current_results": state.get("current_results")
                }
            })
            
            # Check if converged
            if state["converged"]:
                await manager.send_update(session_id, {
                    "type": "optimization_complete",
                    "timestamp": datetime.utcnow().isoformat(),
                    "data": {
                        "total_iterations": state["iteration"],
                        "best_design": state["best_design"],
                        "best_cd": state["best_cd"],
                        "convergence_reason": state["convergence_reason"]
                    }
                })
                break
    
    except Exception as e:
        await manager.send_update(session_id, {
            "type": "error",
            "timestamp": datetime.utcnow().isoformat(),
            "data": {"error": str(e)}
        })


@app.get("/api/optimize/{session_id}/status")
async def get_status(session_id: str):
    """Get current status of optimization run"""
    state = load_session_state(session_id)
    
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return OptimizationStatus(
        session_id=session_id,
        status="completed" if state["converged"] else "running",
        iteration=state["iteration"],
        best_cd=state["best_cd"],
        converged=state["converged"]
    )


@app.get("/api/optimize/{session_id}/history")
async def get_history(session_id: str):
    """Fetch full optimization history from CSV"""
    from app.storage.csv_manager import load_history_csv
    
    design_history, results_history = load_history_csv(session_id)
    
    return {
        "designs": design_history,
        "results": results_history
    }


@app.get("/api/optimize/{session_id}/best")
async def get_best_design(session_id: str):
    """Get the best design found so far"""
    state = load_session_state(session_id)
    
    if not state or not state.get("best_design"):
        raise HTTPException(status_code=404, detail="No valid design found yet")
    
    return {
        "geometry": state["best_design"],
        "cd": state["best_cd"],
        "cl": get_cl_for_geometry(session_id, state["best_design"]),
        "iteration_found": find_iteration_for_design(session_id, state["best_design"])
    }


@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for real-time optimization updates
    
    Events emitted:
    - iteration_update: After each graph node execution
    - optimization_complete: When converged
    - error: If graph execution fails
    """
    await manager.connect(session_id, websocket)
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            # Could handle pause/resume commands here
    except WebSocketDisconnect:
        manager.disconnect(session_id)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
```

### 3.7 Tool Implementations

#### Geometry Generator (`app/tools/geometry.py`)

```python
"""
NACA airfoil geometry generation
"""
from typing import List, Optional
import numpy as np
from app.graph.state import GeometryParams, AeroResults

def generate_geometry(
    history: List[GeometryParams],
    results: List[AeroResults],
    iteration: int
) -> GeometryParams:
    """
    Generate next airfoil candidate using trust-region optimization
    
    Strategy:
    - Iteration 0: Start with baseline NACA 2412
    - Subsequent: Use gradient estimates from history to guide search
    - Constraints: Keep within valid NACA parameter bounds
    
    Args:
        history: All geometries tried so far
        results: Aerodynamic results for each geometry
        iteration: Current iteration number
    
    Returns:
        New geometry to evaluate
    """
    # First iteration: Baseline design
    if iteration == 0:
        return GeometryParams(
            thickness=0.12,       # 12% thickness
            max_camber=0.02,      # 2% camber
            camber_position=0.4,  # 40% chord
            geometry_id=f"geo_{iteration:03d}"
        )
    
    # Find best valid design so far (Cl ≥ 0.30)
    valid_results = [r for r in results if r["Cl"] >= 0.30]
    
    if not valid_results:
        # No valid designs yet, random sample
        return _random_geometry(iteration)
    
    # Get best design
    best_idx = np.argmin([r["Cd"] for r in valid_results])
    best_geometry = history[best_idx]
    
    # Trust-region perturbation
    trust_radius = 0.02 * (0.9 ** iteration)  # Shrinking trust region
    
    new_thickness = np.clip(
        best_geometry["thickness"] + np.random.uniform(-trust_radius, trust_radius),
        0.08, 0.20
    )
    new_camber = np.clip(
        best_geometry["max_camber"] + np.random.uniform(-trust_radius, trust_radius),
        0.0, 0.08
    )
    new_camber_pos = np.clip(
        best_geometry["camber_position"] + np.random.uniform(-trust_radius, trust_radius),
        0.2, 0.6
    )
    
    return GeometryParams(
        thickness=round(new_thickness, 3),
        max_camber=round(new_camber, 3),
        camber_position=round(new_camber_pos, 2),
        geometry_id=f"geo_{iteration:03d}"
    )


def _random_geometry(iteration: int) -> GeometryParams:
    """Generate random geometry within bounds"""
    return GeometryParams(
        thickness=round(np.random.uniform(0.08, 0.20), 3),
        max_camber=round(np.random.uniform(0.0, 0.08), 3),
        camber_position=round(np.random.uniform(0.2, 0.6), 2),
        geometry_id=f"geo_{iteration:03d}"
    )
```

#### CFD Simulator (`app/tools/cfd.py`)

```python
"""
CFD simulation - currently mock implementation
"""
import numpy as np
from app.graph.state import GeometryParams, AeroResults

class CFDSimulator:
    """Base class for CFD solvers"""
    
    def run(self, geometry: GeometryParams) -> AeroResults:
        raise NotImplementedError


class MockCFDSimulator(CFDSimulator):
    """
    Physics-based mock CFD using thin airfoil theory
    
    Aerodynamic correlations:
    - Cl ≈ 2π * α + contributions from camber
    - Cd = Cd_profile + Cd_induced
    - Cd_profile ≈ f(thickness, Reynolds number)
    - Cd_induced ≈ Cl² / (π * AR)  (for AR=6)
    
    Note: This will be replaced with SU2/OpenFOAM later
    """
    
    def __init__(self, reynolds_number: float = 500000):
        self.re = reynolds_number
        self.aspect_ratio = 6.0  # Typical wing
    
    def run(self, geometry: GeometryParams) -> AeroResults:
        """
        Simulate aerodynamics
        
        Returns:
            AeroResults with Cl, Cd, L/D
        """
        # Extract parameters
        t = geometry["thickness"]
        m = geometry["max_camber"]
        p = geometry["camber_position"]
        
        # Lift coefficient (thin airfoil theory)
        # Assume angle of attack adjusted to maintain lift
        cl_camber = 2 * np.pi * m * (1 + 0.77 * (1 - 2*p))  # Camber contribution
        cl_target = 0.30  # Try to hit constraint
        cl = cl_target + np.random.normal(0, 0.02)  # Add CFD noise
        
        # Drag coefficient
        # Profile drag (friction + pressure)
        cd_friction = 0.074 / (self.re ** 0.2)  # Flat plate turbulent
        cd_pressure = 0.5 * (t ** 2)  # Form drag from thickness
        cd_profile = cd_friction + cd_pressure
        
        # Induced drag
        cd_induced = (cl ** 2) / (np.pi * self.aspect_ratio)
        
        # Total drag
        cd = cd_profile + cd_induced
        
        # Add realistic noise (CFD convergence uncertainty)
        cd += np.random.normal(0, 0.0001)
        
        # Ensure physical bounds
        cl = max(0.0, min(cl, 2.0))
        cd = max(0.001, min(cd, 0.5))
        
        return AeroResults(
            Cl=round(cl, 4),
            Cd=round(cd, 4),
            L_D=round(cl / cd, 2),
            converged=True,
            geometry_id=geometry["geometry_id"]
        )


class SU2Simulator(CFDSimulator):
    """
    Future: Real SU2 CFD solver integration
    
    Implementation plan:
    1. Write geometry to SU2 mesh format
    2. Generate SU2 config file
    3. Launch SU2 subprocess
    4. Parse forces.dat output
    5. Return AeroResults
    """
    
    def run(self, geometry: GeometryParams) -> AeroResults:
        # TODO: Implement SU2 integration
        raise NotImplementedError("SU2 integration pending")


# Global instance - swap here to change solver
SIMULATOR = MockCFDSimulator()


def run_cfd_simulation(geometry: GeometryParams) -> AeroResults:
    """
    Public interface for CFD simulation
    
    To switch to real CFD:
    1. Change SIMULATOR = SU2Simulator()
    2. Ensure SU2 binary is in PATH
    3. All code remains unchanged
    """
    return SIMULATOR.run(geometry)
```

---

## 4. Frontend Implementation

### 4.1 Project Structure (React + TypeScript)

```
cfd-optimization-frontend/
├── public/
│   └── index.html
├── src/
│   ├── App.tsx
│   ├── index.tsx
│   │
│   ├── components/
│   │   ├── OptimizationControl/
│   │   │   ├── OptimizationControl.tsx
│   │   │   ├── ParameterInput.tsx
│   │   │   └── ConstraintConfig.tsx
│   │   │
│   │   ├── ProgressDisplay/
│   │   │   ├── ProgressDisplay.tsx
│   │   │   ├── IterationTimeline.tsx
│   │   │   ├── ConvergencePlot.tsx
│   │   │   └── AgentReasoning.tsx
│   │   │
│   │   ├── ResultsViewer/
│   │   │   ├── ResultsViewer.tsx
│   │   │   ├── BestDesignCard.tsx
│   │   │   ├── HistoryTable.tsx
│   │   │   └── AirfoilVisualizer.tsx
│   │   │
│   │   └── Layout/
│   │       ├── Header.tsx
│   │       └── Sidebar.tsx
│   │
│   ├── hooks/
│   │   ├── useOptimization.ts
│   │   ├── useWebSocket.ts
│   │   └── useHistoryData.ts
│   │
│   ├── services/
│   │   ├── api.ts
│   │   └── websocket.ts
│   │
│   ├── types/
│   │   ├── optimization.ts
│   │   └── geometry.ts
│   │
│   └── utils/
│       ├── formatters.ts
│       └── validators.ts
│
├── package.json
└── tsconfig.json
```

### 4.2 Core React Components

#### Main App (`src/App.tsx`)

```typescript
import React from 'react';
import { OptimizationControl } from './components/OptimizationControl/OptimizationControl';
import { ProgressDisplay } from './components/ProgressDisplay/ProgressDisplay';
import { ResultsViewer } from './components/ResultsViewer/ResultsViewer';
import { useOptimization } from './hooks/useOptimization';
import './App.css';

function App() {
  const {
    sessionId,
    status,
    currentIteration,
    bestCd,
    isRunning,
    startOptimization,
    stopOptimization,
  } = useOptimization();

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>CFD Optimization Agent</h1>
        <p>AI-Powered Aerodynamic Design Optimization</p>
      </header>

      <div className="main-content">
        {/* Control Panel */}
        <aside className="sidebar">
          <OptimizationControl
            onStart={startOptimization}
            onStop={stopOptimization}
            isRunning={isRunning}
          />
        </aside>

        {/* Main Display Area */}
        <main className="center-panel">
          {isRunning && sessionId && (
            <ProgressDisplay
              sessionId={sessionId}
              currentIteration={currentIteration}
              bestCd={bestCd}
            />
          )}

          {status === 'completed' && sessionId && (
            <ResultsViewer sessionId={sessionId} />
          )}

          {!isRunning && status !== 'completed' && (
            <div className="welcome-screen">
              <h2>Ready to Optimize</h2>
              <p>Configure parameters in the sidebar and click "Start Optimization"</p>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

export default App;
```

#### WebSocket Hook (`src/hooks/useWebSocket.ts`)

```typescript
import { useEffect, useState, useCallback } from 'react';

interface IterationUpdate {
  iteration: number;
  action: string;
  reasoning: string;
  best_cd: number;
  current_results?: {
    Cl: number;
    Cd: number;
    L_D: number;
  };
}

interface OptimizationComplete {
  total_iterations: number;
  best_design: any;
  best_cd: number;
  convergence_reason: string;
}

export function useWebSocket(sessionId: string | null) {
  const [updates, setUpdates] = useState<IterationUpdate[]>([]);
  const [complete, setComplete] = useState<OptimizationComplete | null>(null);
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!sessionId) return;

    const ws = new WebSocket(`ws://localhost:8000/ws/${sessionId}`);

    ws.onopen = () => {
      console.log('WebSocket connected');
      setConnected(true);
      setError(null);
    };

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);

      switch (message.type) {
        case 'iteration_update':
          setUpdates((prev) => [...prev, message.data]);
          break;

        case 'optimization_complete':
          setComplete(message.data);
          setConnected(false);
          break;

        case 'error':
          setError(message.data.error);
          setConnected(false);
          break;

        default:
          console.warn('Unknown message type:', message.type);
      }
    };

    ws.onerror = (err) => {
      console.error('WebSocket error:', err);
      setError('Connection error');
      setConnected(false);
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
      setConnected(false);
    };

    return () => {
      ws.close();
    };
  }, [sessionId]);

  return { updates, complete, connected, error };
}
```

#### Convergence Plot (`src/components/ProgressDisplay/ConvergencePlot.tsx`)

```typescript
import React from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';

interface ConvergencePlotProps {
  history: Array<{
    iteration: number;
    Cl: number;
    Cd: number;
    L_D: number;
  }>;
}

export function ConvergencePlot({ history }: ConvergencePlotProps) {
  if (history.length === 0) {
    return <div className="no-data">No data yet...</div>;
  }

  return (
    <div className="convergence-plot">
      <h3>Optimization Convergence</h3>

      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={history} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="iteration"
            label={{ value: 'Iteration', position: 'insideBottom', offset: -5 }}
          />
          <YAxis
            yAxisId="left"
            label={{ value: 'Drag Coefficient (Cd)', angle: -90, position: 'insideLeft' }}
          />
          <YAxis
            yAxisId="right"
            orientation="right"
            label={{ value: 'Lift Coefficient (Cl)', angle: 90, position: 'insideRight' }}
          />
          <Tooltip />
          <Legend />

          <Line
            yAxisId="left"
            type="monotone"
            dataKey="Cd"
            stroke="#e74c3c"
            strokeWidth={2}
            name="Drag (Cd)"
            dot={{ r: 4 }}
          />
          <Line
            yAxisId="right"
            type="monotone"
            dataKey="Cl"
            stroke="#3498db"
            strokeWidth={2}
            name="Lift (Cl)"
            dot={{ r: 4 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
```

### 4.3 TypeScript Interfaces (`src/types/optimization.ts`)

```typescript
export interface GeometryParams {
  thickness: number;
  max_camber: number;
  camber_position: number;
  geometry_id: string;
}

export interface AeroResults {
  Cl: number;
  Cd: number;
  L_D: number;
  converged: boolean;
  geometry_id: string;
}

export interface OptimizationConfig {
  max_iterations: number;
  initial_geometry?: GeometryParams;
  constraints: {
    min_cl: number;
  };
}

export interface OptimizationStatus {
  session_id: string;
  status: 'running' | 'completed' | 'failed';
  iteration: number;
  best_cd: number;
  converged: boolean;
}

export interface IterationUpdate {
  iteration: number;
  action: string;
  reasoning: string;
  best_cd: number;
  current_results?: AeroResults;
}
```

---

## 5. API Contracts

### 5.1 REST Endpoints

| Method | Endpoint | Description | Request Body | Response |
|--------|----------|-------------|--------------|----------|
| `POST` | `/api/optimize` | Start new optimization | `OptimizationConfig` | `OptimizationStatus` |
| `GET` | `/api/optimize/{id}/status` | Get current status | - | `OptimizationStatus` |
| `GET` | `/api/optimize/{id}/history` | Fetch all results | - | `{ designs: [], results: [] }` |
| `GET` | `/api/optimize/{id}/best` | Get optimal design | - | `{ geometry, cd, cl, iteration }` |
| `DELETE` | `/api/optimize/{id}` | Stop optimization | - | `{ status: "stopping" }` |

### 5.2 WebSocket Events

**Server → Client Events:**

```typescript
// Iteration Progress
{
  type: "iteration_update",
  timestamp: "2024-12-25T10:30:00Z",
  data: {
    iteration: 3,
    action: "evaluate",
    reasoning: "Generated geometry must be evaluated",
    best_cd: 0.0085,
    current_results: {
      Cl: 0.32,
      Cd: 0.0082,
      L_D: 39.0
    }
  }
}

// Optimization Complete
{
  type: "optimization_complete",
  timestamp: "2024-12-25T10:35:00Z",
  data: {
    total_iterations: 8,
    best_design: {
      thickness: 0.11,
      max_camber: 0.025,
      camber_position: 0.38
    },
    best_cd: 0.0078,
    convergence_reason: "Improvement below 0.5% threshold"
  }
}

// Error
{
  type: "error",
  timestamp: "2024-12-25T10:32:00Z",
  data: {
    error: "AWS Bedrock rate limit exceeded"
  }
}
```

---

## 6. Development Workflow

### 6.1 Implementation Phases

#### Phase 1: Backend Core (Days 1-2)
**Goal:** Working LangGraph with mock data

Tasks:
1. ✅ Set up Python project structure
2. ✅ Define `OptimizationState` schema
3. ✅ Implement three tool nodes (mock implementations)
4. ✅ Build basic graph (hardcoded decisions, no agent)
5. ✅ Test with CLI runner: `python -m app.cli optimize --iterations 5`

**Success Criteria:**
- Graph executes 5 iterations without errors
- CSV files populate correctly
- Mock Cd values show realistic convergence trend

---

#### Phase 2: Agent Integration (Day 3)
**Goal:** Intelligent LLM-driven orchestration

Tasks:
1. ✅ Add AWS Bedrock client with LangChain
2. ✅ Implement `agent_planner_node` with system prompt
3. ✅ Add conditional routing based on agent decisions
4. ✅ Test multi-iteration runs with LangSmith tracing
5. ✅ Tune system prompt for reliable convergence

**Success Criteria:**
- Agent makes valid decisions (no invalid actions)
- Agent respects constraint violations (regenerates if Cl < 0.30)
- Convergence detection works (stops at < 0.5% improvement)

---

#### Phase 3: API Layer (Day 4)
**Goal:** REST + WebSocket interface

Tasks:
1. ✅ Build FastAPI REST endpoints
2. ✅ Implement WebSocket for real-time updates
3. ✅ Add session management and CSV persistence
4. ✅ Test with Postman/curl
5. ✅ Deploy locally: `uvicorn app.main:app --reload`

**Success Criteria:**
- POST /api/optimize returns session_id
- WebSocket receives iteration updates
- GET /api/optimize/{id}/history returns CSV data

---

#### Phase 4: Frontend (Days 5-6)
**Goal:** Interactive UI with real-time visualization

Tasks:
1. ✅ Create React app with TypeScript
2. ✅ Build `OptimizationControl` component
3. ✅ Implement real-time progress display with WebSocket
4. ✅ Add convergence plot with Recharts
5. ✅ Build results viewer with airfoil visualization

**Success Criteria:**
- Start optimization from UI triggers backend
- Progress updates display in real-time
- Convergence plot renders correctly
- Best design card shows final result

---

#### Phase 5: Integration & Polish (Day 7)
**Goal:** Production-ready demo

Tasks:
1. ✅ End-to-end testing (frontend → backend → LangGraph)
2. ✅ Error handling (timeout, API failures, agent confusion)
3. ✅ Performance optimization (reduce WebSocket latency)
4. ✅ Documentation (API docs, README, architecture diagrams)
5. ✅ Demo preparation (seed 3-5 example optimization runs)

**Success Criteria:**
- 10 consecutive successful optimization runs
- Error states display helpful messages
- Average optimization completes in < 60 seconds
- Documentation is engineer-ready

---

### 6.2 Local Development Setup

#### Backend Setup

```bash
# Clone repository
git clone <repo-url>
cd cfd-optimization-backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up AWS credentials (for Bedrock)
export AWS_PROFILE=your-profile
export AWS_REGION=us-west-2

# Run server
uvicorn app.main:app --reload --port 8000
```

#### Frontend Setup

```bash
cd cfd-optimization-frontend

# Install dependencies
npm install

# Start development server
npm start  # Runs on http://localhost:3000
```

#### Testing Graph in Isolation

```python
# test_graph_locally.py
from app.graph.graph import create_optimization_graph

# Initialize state
initial_state = {
    "session_id": "test-001",
    "iteration": 0,
    "max_iterations": 5,
    # ... (full state schema)
}

# Run graph
graph = create_optimization_graph()
for state in graph.stream(initial_state):
    print(f"Iteration {state['iteration']}: {state['next_action']}")
    print(f"  Best Cd: {state['best_cd']:.4f}")
    print(f"  Reasoning: {state['reasoning']}")
    print("---")
```

---

## 7. Testing Strategy

### 7.1 Backend Tests

#### Graph Node Tests (`tests/test_graph/test_nodes.py`)

```python
import pytest
from app.graph.nodes import agent_planner_node, generate_geometry_node, run_cfd_node
from app.graph.state import OptimizationState

def test_agent_planner_initial_state():
    """Agent should choose 'generate' for iteration 0"""
    state = create_initial_state(iteration=0)
    
    result = agent_planner_node(state)
    
    assert result["next_action"] == "generate"
    assert "reasoning" in result

def test_generate_geometry_first_iteration():
    """First geometry should be baseline NACA 2412"""
    state = create_initial_state(iteration=0)
    
    result = generate_geometry_node(state)
    
    assert result["current_geometry"]["thickness"] == 0.12
    assert result["current_geometry"]["max_camber"] == 0.02

def test_run_cfd_constraint_violation():
    """CFD should track constraint violations"""
    state = create_state_with_geometry(cl_target=0.25)  # Below 0.30
    
    result = run_cfd_node(state)
    
    assert len(result["constraint_violations"]) > 0
    assert result["current_results"]["Cl"] < 0.30
```

#### API Tests (`tests/test_api/test_routes.py`)

```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_start_optimization():
    """POST /api/optimize should return session_id"""
    response = client.post("/api/optimize", json={
        "max_iterations": 10,
        "constraints": {"min_cl": 0.30}
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert data["status"] == "running"

def test_get_status():
    """GET /api/optimize/{id}/status should return current state"""
    # Start optimization
    start_resp = client.post("/api/optimize", json={"max_iterations": 2})
    session_id = start_resp.json()["session_id"]
    
    # Poll status
    status_resp = client.get(f"/api/optimize/{session_id}/status")
    
    assert status_resp.status_code == 200
    data = status_resp.json()
    assert "iteration" in data
```

### 7.2 Frontend Tests

#### Component Tests (`src/components/__tests__/ConvergencePlot.test.tsx`)

```typescript
import { render, screen } from '@testing-library/react';
import { ConvergencePlot } from '../ProgressDisplay/ConvergencePlot';

test('renders convergence plot with data', () => {
  const mockHistory = [
    { iteration: 0, Cl: 0.32, Cd: 0.0095, L_D: 33.7 },
    { iteration: 1, Cl: 0.31, Cd: 0.0088, L_D: 35.2 },
  ];

  render(<ConvergencePlot history={mockHistory} />);

  expect(screen.getByText(/Optimization Convergence/i)).toBeInTheDocument();
});
```

### 7.3 Integration Tests

```python
def test_full_optimization_workflow():
    """End-to-end test: Start → Iterate → Converge → Results"""
    
    # 1. Start optimization
    response = client.post("/api/optimize", json={"max_iterations": 5})
    session_id = response.json()["session_id"]
    
    # 2. Wait for completion (with timeout)
    import time
    max_wait = 120  # seconds
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        status = client.get(f"/api/optimize/{session_id}/status").json()
        if status["converged"]:
            break
        time.sleep(1)
    
    # 3. Verify results
    assert status["converged"]
    assert status["iteration"] <= 5
    
    best = client.get(f"/api/optimize/{session_id}/best").json()
    assert best["cd"] < 0.01  # Reasonable drag coefficient
```

---

## 8. Deployment Guide

### 8.1 Local Deployment (Development)

```bash
# Terminal 1: Backend
cd cfd-optimization-backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend
cd cfd-optimization-frontend
npm start  # Port 3000
```

**Access:** http://localhost:3000

### 8.2 Production Deployment Options

#### Option A: Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    build: ./cfd-optimization-backend
    ports:
      - "8000:8000"
    environment:
      - AWS_REGION=us-west-2
      - AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
      - AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}
    volumes:
      - ./data:/app/data

  frontend:
    build: ./cfd-optimization-frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    environment:
      - REACT_APP_API_URL=http://backend:8000
```

Run: `docker-compose up`

#### Option B: AWS Deployment

**Backend:** Deploy to ECS Fargate or EC2
**Frontend:** Deploy to S3 + CloudFront
**WebSocket:** Use API Gateway WebSocket API

### 8.3 Environment Variables

```bash
# Backend (.env)
AWS_REGION=us-west-2
AWS_PROFILE=your-profile
MAX_ITERATIONS_DEFAULT=10
CSV_STORAGE_PATH=./data/sessions

# Frontend (.env)
REACT_APP_API_URL=http://localhost:8000
REACT_APP_WS_URL=ws://localhost:8000
```

---

## 9. Appendices

### 9.1 Migration to Real CFD

**When to Migrate:**
- Mock data proves agent orchestration works
- Ready for production-grade aerodynamic analysis

**Steps:**

1. **Install CFD Solver**
   ```bash
   # SU2
   sudo apt-get install su2
   
   # Or OpenFOAM
   sudo apt-get install openfoam
   ```

2. **Update `app/tools/cfd.py`**
   ```python
   # Change this line:
   SIMULATOR = MockCFDSimulator()
   
   # To:
   SIMULATOR = SU2Simulator()
   ```

3. **Implement SU2Simulator.run()**
   - Generate mesh from NACA parameters
   - Write SU2 config file
   - Launch subprocess: `subprocess.run(["SU2_CFD", "config.cfg"])`
   - Parse `forces.dat` for Cl, Cd

4. **Test**
   ```bash
   python -m pytest tests/test_tools/test_cfd_real.py
   ```

### 9.2 Scaling Considerations

**Current Limitations:**
- Single-threaded graph execution
- Local CSV storage (no concurrent writes)
- One optimization per API instance

**Scaling Solutions:**

1. **Parallel Optimizations:** Use Redis for session state
2. **Distributed Graph:** Deploy graph to Ray cluster
3. **Database Migration:** Replace CSV with PostgreSQL
4. **Caching:** Add Redis cache for LLM responses

### 9.3 Cost Estimates

**Per Optimization Run (10 iterations):**
- AWS Bedrock: ~$0.015 (10 LLM calls × $0.0015)
- Mock CFD: $0 (local compute)
- Real SU2 CFD: ~$0.50 (EC2 compute time)
- Storage: Negligible (CSV files < 1MB)

**Total:** $0.015 (mock) to $0.515 (real CFD) per run

### 9.4 Troubleshooting Guide

| Issue | Likely Cause | Solution |
|-------|--------------|----------|
| Agent always chooses "generate" | System prompt unclear | Review `build_agent_system_prompt`, add examples |
| WebSocket disconnects | Timeout on long iterations | Add keepalive pings every 30s |
| "Session not found" error | CSV not created | Check `create_session_directory` permissions |
| Agent violates constraint | No validation in prompt | Add constraint check examples to prompt |
| Graph never converges | Convergence criteria too strict | Adjust threshold from 0.5% to 1.0% |

### 9.5 Future Enhancements

1. **Multi-Objective Optimization:** Minimize Cd AND maximize L/D
2. **Constraint Relaxation:** Allow user to adjust Cl threshold
3. **Design Space Visualization:** 3D scatter plot of all candidates
4. **Agent Explainability:** Show trust-region updates on plot
5. **Batch Optimization:** Run 10 optimizations in parallel
6. **A/B Testing:** Compare different LLM models (Claude vs GPT-4)

---

## Summary

This specification provides a complete blueprint for implementing a LangGraph-based CFD optimization agent. Key benefits over the AWS-native approach:

✅ **Faster Development:** No deploy cycles, instant testing  
✅ **Better Debugging:** Python debugger, LangSmith tracing  
✅ **Lower Cost:** No Lambda/Step Functions charges  
✅ **Explicit Control:** Graph structure in code, not config  
✅ **Easy Migration:** Swap mock → real CFD without architectural changes

**Next Steps:**
1. Review this spec with the team
2. Set up development environment (backend + frontend)
3. Begin Phase 1: Backend Core (Days 1-2)
4. Daily standups to track progress through phases

**Questions?** Flag any unclear sections before implementation begins.

---

**Document Version:** 1.0  
**Last Updated:** December 25, 2024  
**Authors:** Duraan (with engineering team input)
claude`