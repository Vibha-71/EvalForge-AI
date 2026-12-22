# Explain EvalForge in an interview

## Elevator pitch

EvalForge is a local-first agent evaluation studio. It runs a tool-enabled agent against independent test scenarios, validates expected behavior, traces each tool invocation and persists measurable results. It supports a deterministic offline comparison and an optional external LLM tool-calling provider.

## Why create it?

A chatbot response can look convincing even if the agent used the wrong tool, returned an invented listing or forgot the user's preferred work mode. We need tests that check behavior rather than appearance.

## What is tool calling?

A tool is a registered backend function with a name and typed argument schema. The agent selects the function, the server validates arguments, executes it and returns structured data. The LLM does not run arbitrary code.

Example: `search_jobs({"skills":["python"],"mode":"remote","level":"fresher"})`.

## How does memory work?

The guarded agent records extracted search constraints and the last selected job. A follow-up such as "Now show only remote roles" can retain earlier skills and level. The conversation is persisted in SQLite. Switching agent modes resets active memory.

## How does grounding work?

The evaluator collects IDs from successful tool results and verifies every returned ID is both a real fixture record and supported by those tool results. This validates references but does not guarantee every prose claim is true.

## How are benchmarks designed?

Each test has independently authored expected results: expected tool, required job IDs, forbidden IDs, mode, experience level and expected missing skills. The evaluator runs the agent and scores six checks per case. A test passes only if every check passes.

Pass rate = passed cases / total cases × 100.

Metric check rate = cases passing a specific check / total cases × 100.

Latency is measured using a monotonic high-resolution timer. P95 is calculated via nearest rank.

## Why compare two versions?

A controlled baseline makes improvement observable. The keyword baseline ignores some constraints. The guarded version preserves filters and context. These are deliberate implementation differences, not evidence of one general-purpose LLM being better than another. The small hand-authored suite does not establish production accuracy.

## Why SQLite?

SQLite is local, transactional and needs no database server. It is suitable for a single-user portfolio demo. In a hosted team product, use PostgreSQL with tenant isolation and migrations, authorization, scheduled workers and appropriate indexes.

## How does optional LLM mode work?

The provider receives instructions, a user request, bounded previous context and JSON tool definitions. The runtime validates and executes tool calls, returns tool responses, validates the final structured output and limits the number of provider turns. Token counts are obtained from the provider. The runtime never executes arbitrary SQL or shell commands.

## How would you integrate with MatchIQ?

Replace or augment the fictional tool implementation with a narrowly scoped, authenticated MatchIQ search API adapter. Keep the same tool schema and record tool output. Define independent labeled relevance judgments and add semantic retrieval metrics such as precision@K, recall@K and NDCG@K. Test the full real-agent workflow without altering ground truth.

## What would you improve in production?

- Authenticated tenant-scoped API; protect exported traces and credentials.
- Larger, versioned human-labelled datasets and held-out test sets.
- Async job workers, cancellation, timeouts and retries.
- PostgreSQL persistence, model/version tracking and distributed telemetry.
- Real provider integration tests and semantic evaluation of grounded prose.
- Prompt injection defense and tool authorization enforced on every operation.
- CI gating on regression thresholds and cost/latency budgets.

Avoid overstating what this demo implements. Explain the design choices and show the actual test results.
