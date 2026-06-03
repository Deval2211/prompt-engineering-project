# Architecture

```mermaid
graph LR
  subgraph Frontend
    A[Next.js 15 UI]
    B[Admin Dashboard]
  end

  subgraph Backend
    C[FastAPI API]
    D[Prompt Engine]
    E[Evaluation Service]
    F[Security Service]
  end

  subgraph Data
    G[(SQLite)]
    H[Prompt + Example Datasets]
  end

  subgraph LLM
    I[Ollama]
    J[Gemma]
  end

  A --> C
  B --> C
  C --> D
  C --> E
  C --> F
  D --> I
  I --> J
  C --> G
  D --> H
  E --> G
```
