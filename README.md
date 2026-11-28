# IT Helpdesk AI Assistant

An AI-powered IT helpdesk assistant built for the Zycus AI Engineering assessment.

## Features
- Employee identity from a mock employee directory.
- IT request classification and priority assignment.
- Knowledge-base retrieval with article references.
- GPT-OSS 120B integration through Groq, with GPT-OSS 20B fallback.
- Deterministic knowledge-base fallback when the LLM is unavailable.
- Secret masking and prompt-injection detection.
- Ticket creation with idempotency protection.
- Analytics dashboard and human review/audit trail.

## Architecture

Streamlit UI
    |
    v
Security checks and input sanitisation
    |
    v
Rule-based classification and priority
    |
    v
Knowledge-base retrieval
    |
    +----> GPT-OSS through Groq (optional generation)
    |
    +----> Approved KB fallback
    |
    v
Ticket service and SQLite persistence
    |
    v
Analytics and reviewer audit

## Technology Stack
- Python
- Streamlit
- Groq Python SDK
- GPT-OSS 120B / GPT-OSS 20B
- SQLite
- python-dotenv

## Run Locally

1. Create a virtual environment:
   python -m venv .venv

2. Install dependencies:
   pip install -r requirements.txt

3. Create a local `.env` file using `.env.example`.

4. Add your Groq API key to `.env`.

5. Start the application:
   streamlit run app.py

## Configuration

GROQ_API_KEY=your_key
GROQ_MODEL=openai/gpt-oss-120b
GROQ_FALLBACK_MODEL=openai/gpt-oss-20b

Never commit `.env` or API credentials.

## Evaluation

The local evaluation suite reported:
- 11/11 scenarios passed
- Secret masking passed
- Prompt injection detection passed
- Ticket idempotency passed
- Overall checks: 14/14

See `output/evaluation_results.txt`.

## Security and Design Decisions
- Classification and policy decisions are handled in Python.
- The LLM is used for grounded response generation, not authorization.
- The approved knowledge base is treated as untrusted reference content.
- Unsafe content in the Teams article is excluded by the retrieval safety logic.
- Secrets are masked before model processing.
- Unknown employee identities are escalated.
- Ticket creation uses an idempotency key to prevent duplicates after timeouts.
- Human reviewers can override outcomes with a recorded reason.

## Limitations
- Employee directory and knowledge base are mock assessment data.
- Ticketing is simulated using SQLite, not a production ITSM platform.
- The evaluation suite is a local assessment test suite, not independent production validation.
- LLM availability depends on Groq credentials, model access and network connectivity.
- The application is a prototype and requires security, access-control and operational review before production use.

## Project Structure

- `app.py` - Streamlit application
- `config/` - Employee directory, categories and knowledge base
- `src/` - Security, classification, retrieval, LLM, database and ticket services
- `tests/` - Evaluation suite
- `output/` - Evaluation evidence
- `screenshots/` - Application screenshots
- `AI_LOG.md` - AI development notes and failure analysis
