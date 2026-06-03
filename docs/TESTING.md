# Testing Strategy

## Backend

- Unit tests for prompt assembly, security detection, and evaluation parsing.
- Integration tests for API routes with a test database.
- Mock Ollama responses to keep tests deterministic.

## Frontend

- Component tests for admin editors and chat UI.
- E2E tests for chat, prompt updates, and security tests.

## Prompt Evaluation

- Snapshot tests for prompt assembly.
- Adversarial prompt suites for injection resistance.

## Suggested Commands

- `pytest`
- `npm run lint`
