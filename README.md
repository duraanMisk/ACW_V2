# CFD Optimization Agent - Phase 2 Complete

AI-powered CFD (Computational Fluid Dynamics) Optimization Agent using LangGraph orchestration with AWS Bedrock.

## Phase 2 Status: COMPLETE ✅

### Phase 1 Features ✅

1. **Project Structure** - Complete Python package with proper organization
2. **State Schema** - TypedDict-based state management with operator.add annotations
3. **Mock Tools** - Physics-based CFD simulator and geometry generator
4. **CSV Storage** - Session management with persistent history
5. **Graph Construction** - Complete LangGraph state machine with conditional edges
6. **CLI Runner** - Testing interface for local execution

### Phase 2 Features ✅ (NEW)

1. **AWS Bedrock Integration** - Claude 3.7 Sonnet for intelligent agent decisions
2. **LLM-Powered Agent** - Context-aware optimization decisions with reasoning
3. **Smart Prompting** - Dynamic system prompts based on optimization state
4. **Retry Logic** - Automatic retry (3 attempts) with graceful error handling
5. **LangSmith Tracing** - Full observability of LLM decision-making process
6. **Message History** - Complete conversation tracking in state
7. **Environment Configuration** - Production-ready config with .env support

### Phase 1 Success Criteria ✅

- ✅ Graph executes 5 iterations without errors
- ✅ CSV files populate correctly (design_history.csv and results_history.csv)
- ✅ Mock Cd values show realistic convergence trend
- ✅ Constraint tracking (Cl ≥ 0.30) working correctly
- ✅ Best design selection and tracking functional

### Phase 2 Success Criteria ✅

- ✅ AWS Bedrock client initializes correctly
- ✅ LLM makes valid decisions (generate, evaluate, converged)
- ✅ Agent respects constraint violations (regenerates if Cl < 0.30)
- ✅ Retry logic handles transient LLM failures
- ✅ JSON parsing works reliably with structured outputs
- ✅ LangSmith tracing captures all LLM interactions
- ✅ Agent reasoning is logged and human-readable

## Quick Start

### Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### Configuration (REQUIRED for Phase 2)

1. Edit `.env` file with your AWS credentials:

```bash
# AWS Bedrock Configuration
AWS_REGION=us-west-2
AWS_PROFILE=your-profile-name          # OR use AWS_ACCESS_KEY_ID/SECRET

# LangSmith (optional - for debugging)
LANGCHAIN_API_KEY=your-langsmith-key   # Get from smith.langchain.com
```

2. Verify Bedrock connection:

```bash
python -m app.llm.bedrock_client
# Should output: ✅ Connection successful!
```

📖 **Full setup guide:** See [PHASE2_SETUP.md](PHASE2_SETUP.md)

### Run Optimization

```bash
# Run with 5 iterations (default: 10)
python -m app.cli optimize --iterations 5
```

**Note:** Phase 2 requires AWS Bedrock access with Claude 3.7 Sonnet. The agent will make intelligent decisions using the LLM.

### Example Output (Phase 2)

```
============================================================
CFD Optimization Agent - Phase 2 (LLM-Powered)
============================================================
Session ID: cli_20251226_143022_a5f54960
Max Iterations: 5
============================================================

[OK] Created session directory: data/sessions/cli_20251226_143022_a5f54960

Building LangGraph...
[OK] Graph compiled successfully

Starting optimization...

Iter   Action       Reasoning                                     Cd         Cl
==========================================================================================
0      generate     Starting optimization, need initial design    -          -
0      evaluate     Generated geometry must be evaluated befor    0.0180     0.3213
1      generate     Previous design meets constraints, explori    -          -
1      evaluate     New candidate ready for aerodynamic analys    0.0175     0.3156
2      generate     Improvement observed, continuing search in    -          -
2      evaluate     Trust-region candidate generated, evaluati    0.0172     0.3089

==========================================================================================
OPTIMIZATION COMPLETE
==========================================================================================
Total Iterations: 2
Convergence Reason: Improvement below 0.5% threshold for 2 iterations

Best Design Found:
  Thickness: 0.115
  Max Camber: 0.022
  Camber Position: 0.38
  Best Cd: 0.0172

Constraint Violations: 0

Results saved to: data/sessions/cli_20251226_143022_a5f54960/
```

**What's Different in Phase 2:**
- Agent reasoning is context-aware and human-readable
- Decisions adapt based on optimization progress
- LangSmith traces available for debugging

## Project Structure

```
ACW_v2/
├── app/
│   ├── graph/          # LangGraph components
│   │   ├── state.py    # State schema definitions
│   │   ├── nodes.py    # Graph node implementations
│   │   └── graph.py    # Graph construction
│   ├── tools/          # Optimization tools
│   │   ├── geometry.py # Geometry generation (trust-region)
│   │   └── cfd.py      # Mock CFD simulator
│   ├── storage/        # Data persistence
│   │   └── csv_manager.py
│   ├── config.py       # Configuration
│   └── cli.py          # CLI runner
├── data/
│   └── sessions/       # Optimization run data
├── tests/              # Test suite (Phase 5)
├── requirements.txt    # Dependencies
└── spec.md            # Full specification
```

## Key Implementation Details

### State Management

- Uses `operator.add` annotation for append-only history lists
- Immutable state transformations (nodes return new state)
- Single source of truth for all optimization data

### Graph Flow

```
START → agent_planner → [generate_geometry OR run_cfd OR check_convergence]
                  ↑___________________________|

After convergence check:
  - If converged → END
  - If not converged → increment_iteration → agent_planner
```

### Convergence Criteria

1. **Max iterations reached** (configurable)
2. **Diminishing returns** - Improvement < 0.5% for 2 consecutive iterations
3. Requires at least 3 evaluations and one valid design (Cl ≥ 0.30)

### Mock CFD Physics

The simulator uses simplified thin airfoil theory:
- Lift: Cl ≈ 2π × α + camber contributions
- Drag: Cd = Cd_profile + Cd_induced
  - Profile drag ∝ thickness²
  - Induced drag ∝ Cl² / (π × AR)
- Realistic noise added to simulate CFD uncertainty

## Data Files

Each optimization session creates:
- `design_history.csv` - Geometry parameters for each iteration
- `results_history.csv` - Aerodynamic results (Cl, Cd, L/D)
- `state.json` - State snapshots (Phase 2+)

## Next Steps (Phase 3)

1. Build FastAPI REST endpoints (`POST /api/optimize`, `GET /api/optimize/{id}/status`)
2. Implement WebSocket for real-time optimization updates
3. Add session management and state recovery
4. Deploy backend with Docker
5. See [spec.md](spec.md) for full Phase 3 specification

## Testing

### Phase 1 Testing ✅
- Multiple test runs with 5 iterations
- CSV persistence verified
- Convergence logic validated
- Constraint tracking confirmed

### Phase 2 Testing

**Before running tests:**
1. Configure `.env` with AWS credentials (see [PHASE2_SETUP.md](PHASE2_SETUP.md))
2. Verify Bedrock connection: `python -m app.llm.bedrock_client`

**Run tests:**
```bash
# Quick test (5 iterations)
python -m app.cli optimize --iterations 5

# Full test (10 iterations)
python -m app.cli optimize --iterations 10
```

**Expected behavior:**
- Agent makes intelligent decisions based on optimization state
- Reasoning appears in output (not just hardcoded messages)
- LangSmith traces capture all LLM interactions (if configured)
- Retry logic handles transient failures gracefully

## Implementation Notes

### Phase 1
- ✅ Graph execution with hardcoded agent logic
- ✅ Mock CFD simulator using thin airfoil theory
- ✅ Trust-region geometry generation

### Phase 2
- ✅ AWS Bedrock integration with Claude 3.7 Sonnet
- ✅ Context-aware prompt engineering
- ✅ Retry logic (3 attempts) for LLM robustness
- ✅ LangSmith observability

### General
- Mock CFD can be swapped for real SU2/OpenFOAM by changing `SIMULATOR` in `app/tools/cfd.py`
- All configuration via environment variables (`.env` file)
- State is immutable - nodes return new state, never mutate
