# Decision Process Model

The following is a BPMN-inspired analytical operating flow. It shows business responsibilities and gateways in a GitHub-readable format; it is not a BPMN XML interchange file.

```mermaid
flowchart TD
    A((Monthly review starts)) --> B[Data owner publishes transaction extract]
    B --> C[Pipeline validates schema and quality]
    C --> D{Quality gate passed?}
    D -- No --> E[Data owner investigates critical exception]
    E --> B
    D -- Yes --> F[Business Analyst refreshes KPI and breakdowns]
    F --> G[Commercial and operations leads review exceptions]
    G --> H{Evidence sufficient for action?}
    H -- No --> I[Request source sample or additional reason data]
    I --> G
    H -- Yes --> J[Define action, owner, guardrail and success KPI]
    J --> K{Customer-facing action?}
    K -- Yes --> L[Check consent, fairness and control-group design]
    K -- No --> M[Run operational pilot]
    L --> M
    M --> N[Measure outcome against baseline]
    N --> O{Target met without guardrail breach?}
    O -- No --> P[Stop, revise or gather more evidence]
    O -- Yes --> Q[Approve controlled scale-up]
    P --> G
    Q --> R((Decision recorded and monitored))
```

## Proposed decision record

Each management action should record: decision date, selected segment, evidence, owner, due date, expected directional effect, measurement KPI, guardrail, outcome and next review date.
