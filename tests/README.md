# Phase 2 Completion Tests

Comprehensive test suite for validating Phase 2 (LLM-Powered Agent Integration) completion.

## Test Structure

```
tests/
├── conftest.py                          # Shared pytest fixtures
├── test_llm/
│   ├── __init__.py
│   └── test_bedrock_client.py          # AWS Bedrock connectivity tests (4 tests)
├── test_graph/
│   ├── test_prompts.py                 # Prompt engineering tests (11 tests)
│   ├── test_agent_planner_node.py      # Agent decision tests (6 tests)
│   ├── test_convergence_node.py        # Convergence detection tests (8 tests)
│   └── test_phase2_integration.py      # Main integration test (1 test)
└── test_tools/
    └── test_cfd_mock.py                # Mock CFD simulator tests (7 tests)
```

**Total: 37 tests** (31 unit tests + 9 integration tests)

## What Gets Tested

### Phase 2 Success Criteria

1. **Valid Agent Decisions** - Only "generate" or "evaluate" actions, no invalid JSON
2. **Constraint Violation Handling** - Respects Cl >= 0.30 constraint
3. **Convergence Detection** - Stops when improvement < 0.5% for 2 consecutive iterations
4. **LLM Response Parsing** - 100% JSON parsing success rate
5. **Retry Logic** - Retries up to 3 times with graceful fallback
6. **State Persistence** - Full state saved to CSV files and state.json

### Known Issues Verification

1. **Mock CFD Simulator Bias** - Checks if Cl values are consistently below 0.30
2. **Performance Degradation** - Measures iteration time (should be < 25s per iteration)
3. **Constraint Violation Count Bug** - Verifies reported count matches actual violations
4. **LangSmith Tracing** - Confirms LangSmith environment variables are set correctly

## Running Tests

### Prerequisites

**Required:**
- Python 3.12+ with virtual environment activated
- pytest and dependencies installed: `pip install -r requirements.txt`

**For Integration Tests (marked with `@pytest.mark.integration`):**
- AWS credentials configured in `.env` file or AWS profile
- Access to AWS Bedrock Claude 3.7 Sonnet model
- (Optional) LangSmith API key for tracing validation

### Test Commands

#### Run All Unit Tests (No AWS Required)
Fast tests that don't require AWS Bedrock API:
```bash
pytest tests/ -v -m "not integration"
```

**Expected output:**
```
31 passed, 9 deselected in ~2s
```

#### Run All Integration Tests (Requires AWS)
Tests that use real AWS Bedrock API:
```bash
pytest tests/ -v -m integration
```

**Expected output:**
```
9 passed in ~5-10 minutes
```

**Note:** Integration tests will be skipped automatically if AWS credentials are not configured.

#### Run Complete Test Suite
All tests including integration tests:
```bash
pytest tests/ -v
```

**Expected output:**
```
40 passed in ~5-10 minutes
```

#### Run Specific Test Files

**Prompt engineering tests:**
```bash
pytest tests/test_graph/test_prompts.py -v
```

**Convergence detection tests:**
```bash
pytest tests/test_graph/test_convergence_node.py -v
```

**Mock CFD simulator tests:**
```bash
pytest tests/test_tools/test_cfd_mock.py -v
```

**Main Phase 2 integration test:**
```bash
pytest tests/test_graph/test_phase2_integration.py::TestPhase2Integration::test_phase2_complete_optimization_run -v -s
```

#### Run with Coverage Report
```bash
pytest tests/ --cov=app --cov-report=html
```

Then open `htmlcov/index.html` to view the coverage report.

## AWS Configuration

### Option 1: Using .env File (Recommended)

Create or update `.env` in project root:

```env
# AWS Bedrock Configuration
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_REGION=us-west-2
BEDROCK_MODEL_ID=us.anthropic.claude-3-7-sonnet-20250219-v1:0

# LangSmith Configuration (Optional - for Issue 4 verification)
LANGCHAIN_API_KEY=your_langsmith_api_key_here
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=cfd-optimization-agent
```

### Option 2: Using AWS Profile

Set up AWS profile in `~/.aws/credentials` and specify in `.env`:

```env
AWS_PROFILE=your_profile_name
AWS_REGION=us-west-2
BEDROCK_MODEL_ID=us.anthropic.claude-3-7-sonnet-20250219-v1:0
```

### Verify AWS Configuration

Test Bedrock connection:
```bash
python -m app.llm.bedrock_client
```

Expected output:
```
Testing AWS Bedrock connection...
[OK] Connection successful!
```

## Test Output Examples

### Successful Unit Tests
```
tests/test_graph/test_prompts.py::TestPromptConstruction::test_build_agent_system_prompt PASSED
tests/test_graph/test_convergence_node.py::TestConvergenceNode::test_convergence_max_iterations PASSED
tests/test_tools/test_cfd_mock.py::TestMockCFDSimulator::test_mock_cfd_cl_distribution PASSED
```

### Successful Phase 2 Integration Test
```
================================================================================
PHASE 2 COMPLETION TEST - COMPREHENSIVE VALIDATION
================================================================================

[Criterion 1] Validating Agent Decisions...
  ✓ All 10 actions valid: {'generate', 'evaluate'}
  ✓ Action sequence: ['generate', 'evaluate', 'generate', 'evaluate', ...]

[Criterion 2] Validating Constraint Handling...
  ✓ ISSUE 3 FIXED: Constraint violation count matches (2)
  ✓ Best design respects Cl >= 0.30 constraint (Cl=0.3524)
  ✓ Constraint violations tracked: 2 total

[Criterion 3] Validating Convergence Detection...
  ✓ Converged: Maximum iterations reached
  ✓ Final iteration: 5/5

[Criterion 4] Validating LLM Response Parsing...
  ✓ 100% JSON parsing success rate (10 successful parses)
  ✓ No parse errors in final state

[Criterion 5] Validating Retry Logic...
  ✓ Retry logic configured: 3 attempts
  ✓ Retry count tracked in state

[Criterion 6] Validating State Persistence...
  ✓ design_history.csv: 5 entries
  ✓ results_history.csv: 5 entries
  ✓ state.json: valid and loadable

[Issue 1] Checking Mock CFD Simulator Bias...
  ✓ ISSUE 1 FIXED: Mean Cl=0.341 >= 0.30
  ✓ 80.0% of designs satisfy constraint

[Issue 2] Checking Performance...
  ✓ ISSUE 2 FIXED: Average iteration time: 18.32s (< 25s)
  ✓ Total optimization time: 92.15s

[Issue 4] Checking LangSmith Tracing...
  ✓ ISSUE 4 FIXED: LangSmith tracing enabled
  ✓ Project: cfd-optimization-agent

================================================================================
PHASE 2 TEST RESULTS - ALL CRITERIA VALIDATED
================================================================================
Session: test_20260102_123045_a1b2c3d4
Total iterations: 5
Designs evaluated: 5
Best Cd achieved: 0.0234
Constraint violations: 2
Total time: 92.15s
================================================================================

PASSED
```

## Troubleshooting

### Tests Skipped: "AWS credentials not configured"

**Cause:** Integration tests are being skipped because AWS credentials are not found.

**Solution:**
1. Check that `.env` file exists in project root
2. Verify `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` are set
3. Or set `AWS_PROFILE` if using AWS profiles

### RuntimeError: "Failed to initialize AWS Bedrock client"

**Cause:** AWS credentials are invalid or Bedrock is not accessible.

**Solution:**
1. Verify credentials are correct: `aws sts get-caller-identity`
2. Check Bedrock model availability in your region
3. Ensure model ID is correct for your region

### Test Failures: "CRITERION X FAILED"

**Cause:** Phase 2 requirement not met.

**Solution:**
1. Read the detailed error message - it will tell you which criterion failed and why
2. Check the file paths mentioned in the error message
3. Review the implementation in `app/graph/nodes.py`, `app/graph/prompts.py`, etc.
4. Run the specific test in verbose mode for more details

### Test Warnings: "Unknown pytest.mark.timeout"

**Cause:** `pytest-timeout` plugin not installed (optional).

**Solution:**
- This is a harmless warning - tests will still run
- To remove warning: `pip install pytest-timeout`

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Phase 2 Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.12'

      - name: Install dependencies
        run: |
          pip install -r requirements.txt

      - name: Run unit tests
        run: |
          pytest tests/ -v -m "not integration"

      - name: Run integration tests
        if: ${{ secrets.AWS_ACCESS_KEY_ID != '' }}
        env:
          AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
          AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          AWS_REGION: us-west-2
        run: |
          pytest tests/ -v -m integration
```

## Cost Considerations

**Integration tests use real AWS Bedrock API** and will incur small charges:
- Each integration test run: ~10-20 LLM calls
- Approximate cost: $0.10-0.30 per full test run
- Main Phase 2 integration test: 5 iterations = ~10 LLM calls

To minimize costs during development:
- Run unit tests frequently (free, no AWS calls)
- Run integration tests only before commits/PRs
- Use smaller `max_iterations` for faster integration testing

## Next Steps

After all tests pass:
1. Review test output to confirm all 6 criteria are met
2. Check that all 4 known issues are resolved
3. Commit the test suite to version control
4. Set up CI/CD to run tests automatically
5. Proceed to Phase 3 implementation

## Support

If tests fail or you encounter issues:
1. Check the detailed error messages in test output
2. Review the implementation files mentioned in error messages
3. Consult `PHASE2_TESTING.md` for known issues and solutions
4. Check AWS Bedrock service status if integration tests fail
