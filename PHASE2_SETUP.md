# Phase 2 Setup Guide: LLM-Powered Agent Integration

## Overview

Phase 2 adds intelligent LLM-driven orchestration using AWS Bedrock (Claude 3.7 Sonnet). The agent now makes optimization decisions using AI instead of hardcoded logic.

## Prerequisites

1. **AWS Bedrock Access**
   - AWS account with Bedrock enabled
   - Claude 3.7 Sonnet model access in your region
   - AWS credentials configured

2. **LangSmith Account** (Optional - for debugging)
   - Sign up at https://smith.langchain.com/
   - Create an API key

## Installation Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Edit the `.env` file in the project root:

```bash
# AWS Bedrock Configuration
AWS_REGION=us-west-2                    # Your AWS region
AWS_PROFILE=your-profile-name           # OR use explicit credentials below
AWS_ACCESS_KEY_ID=                      # If not using profile
AWS_SECRET_ACCESS_KEY=                  # If not using profile

# LangSmith Configuration (optional - for debugging)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your-langsmith-key    # Get from smith.langchain.com
LANGCHAIN_PROJECT=cfd-optimization-agent

# Application Configuration
MAX_ITERATIONS_DEFAULT=10
CSV_STORAGE_PATH=./data/sessions
```

**Important Notes:**
- If using AWS profile, leave `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` blank
- If using explicit credentials, you can leave `AWS_PROFILE` blank
- LangSmith is optional but highly recommended for debugging LLM decisions

### 3. Verify Model ID

The default model ID is set in `app/config.py`:

```python
bedrock_model_id: str = "us.anthropic.claude-3-7-sonnet-20250219-v1:0"
```

**Verify this model ID matches your Bedrock region:**
- Log into AWS Console → Bedrock → Model access
- Check the exact model ID for Claude 3.7 Sonnet
- Update `app/config.py` if different

### 4. Test Bedrock Connection

```bash
python -m app.llm.bedrock_client
```

Expected output:
```
Testing AWS Bedrock connection...
✅ Connection successful!
```

If you see an error:
- Check AWS credentials in `.env`
- Verify Bedrock model access in AWS Console
- Ensure correct region is set

## Running Phase 2

### Basic Test (5 iterations)

```bash
python -m app.cli optimize --iterations 5
```

### Full Optimization (10 iterations)

```bash
python -m app.cli optimize --iterations 10
```

### Expected Output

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
1      generate     Previous design evaluated, generating new     -          -
1      evaluate     Generated geometry ready for CFD analysis     0.0175     0.3156
...
```

## Phase 2 Features

### 1. Intelligent Decision Making
- LLM analyzes optimization state
- Makes context-aware decisions (generate, evaluate, converged)
- Provides human-readable reasoning

### 2. Retry Logic
- Automatically retries LLM calls up to 3 times
- Handles transient failures gracefully
- Raises clear error after all retries fail

### 3. LangSmith Tracing
- View LLM decision traces at https://smith.langchain.com/
- Debug agent reasoning and prompt effectiveness
- Monitor token usage and latency

### 4. Message History
- Full conversation history stored in state
- Track agent's decision-making process
- Useful for post-optimization analysis

## Troubleshooting

### Error: "Failed to initialize AWS Bedrock client"

**Cause:** AWS credentials not configured correctly

**Solution:**
1. Check `.env` file has correct credentials
2. If using AWS profile, verify: `aws bedrock list-foundation-models --region us-west-2`
3. Ensure IAM user/role has `bedrock:InvokeModel` permission

### Error: "Agent planner failed after 3 attempts"

**Cause:** LLM not returning valid JSON or service unavailable

**Solutions:**
1. Check LangSmith traces to see actual LLM responses
2. Verify model ID is correct for your region
3. Check AWS Bedrock service status
4. Ensure prompt is not hitting token limits

### Error: "ValidationError" when loading settings

**Cause:** Missing required environment variables

**Solution:**
1. Check `.env` file exists in project root
2. Verify all required fields are set
3. Restart terminal to reload environment

### LLM Makes Invalid Decisions

**Symptoms:** Agent keeps choosing same action, violates constraints

**Solutions:**
1. Check LangSmith traces for actual reasoning
2. System prompt may need tuning (edit `app/graph/prompts.py`)
3. Increase temperature slightly if decisions too rigid (edit `app/config.py`)

## Verification Checklist

Before running Phase 2, verify:

- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file configured with AWS credentials
- [ ] Bedrock connection test passes
- [ ] Model ID verified in AWS Console
- [ ] LangSmith configured (optional but recommended)
- [ ] `data/sessions/` directory exists

## What Changed from Phase 1

| Component | Phase 1 | Phase 2 |
|-----------|---------|---------|
| **Agent Logic** | Hardcoded if/else | AWS Bedrock Claude 3.7 |
| **Decision Making** | Simple rules | Context-aware AI reasoning |
| **Error Handling** | Basic | Retry logic (3 attempts) |
| **Debugging** | Print statements | LangSmith tracing |
| **Message History** | None | Full conversation stored |
| **Configuration** | Hardcoded | Environment variables |

## Next Steps (Phase 3)

After Phase 2 is working:
1. Add FastAPI REST endpoints
2. Implement WebSocket for real-time updates
3. Build React frontend
4. Deploy to production

## Support

If you encounter issues:
1. Check LangSmith traces for LLM behavior
2. Review `data/sessions/{session_id}/state.json` for state
3. Enable verbose logging in `app/config.py`
4. Verify AWS Bedrock quotas not exceeded
