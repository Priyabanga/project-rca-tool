# Production Log RCA Analyzer

An LLM-powered tool that automatically analyzes Java/WebLogic 
application logs to identify root causes, classify severity, 
and suggest fixes.

## What it does
- Analyzes production error logs using Groq (Llama 3.1)
- Classifies severity: CRITICAL / HIGH / MEDIUM / LOW
- Identifies error type, affected component, probable cause
- Suggests concrete fixes — timeout errors get exponential backoff
- Exports full incident report to CSV
- Domain-specific rules for insurance claims processing systems

## Tech stack
- LLM: Groq — Llama 3.1 8B (free tier)
- Framework: LangChain LCEL pipe syntax
- Output: Structured JSON + CSV report

## Key design decisions
- Temperature 0.1 — consistent, deterministic analysis
- Severity rules baked into system prompt — domain knowledge
- Duplicate/validation rejections rated LOW — expected business behavior
- JSON cleaning handles markdown code block wrapping from LLM

## Setup
```bash
git clone https://github.com/yourusername/project-1-rca-tool
cd project-1-rca-tool
pip install -r requirements.txt
```

Add to `.env`:GROQ_API_KEY=your-key-here

Run:
```bash
python log_analyzer.py
```

## Sample output
| Log | Severity | Error Type | Component |
|-----|----------|------------|-----------|
| NullPointer | MEDIUM | NullPointerException | ClaimProcessorService |
| DB Connection | HIGH | SQLException | DataSourceManager |
| Duplicate Claim | LOW | DuplicateClaimException | ClaimIngestionService |
| Timeout | MEDIUM | SocketTimeoutException | ThirdPartyIntegrationService |
| Invalid Data | LOW | InvalidClaimDataException | ClaimValidationService |