# NEXORA AI â€” Architecture Decision Records

**Version:** 0.1
**Status:** Active
**Purpose:** Record important architectural decisions and the reasoning behind them.

Architecture decisions may be revised when new technical requirements or evidence justify a change. Previous decisions should remain documented.

---

## ADR-001: Domain-Independent Platform

**Status:** Accepted

**Decision:** NEXORA AI will support multiple organisational domains instead of being designed exclusively for retail or e-commerce.

**Reason:**
- The core platform should be reusable across industries.
- Analytical capabilities should operate on structured datasets regardless of business domain.
- Industry-specific logic should be configurable or implemented as separate extensions.

**Consequences:**
- Avoid hardcoded industry assumptions in shared analytical modules.
- KPI definitions and business goals must be configurable.

## ADR-002: Modular Backend Architecture

**Status:** Accepted

**Decision:** Separate data processing, recommendations, analytics, business intelligence, ML, decision intelligence and AI into distinct modules.

**Reason:**
- Easier testing and maintenance.
- Clear module responsibilities.
- Reduced coupling.
- Independent future expansion.

**Consequences:**
- Modules communicate through documented interfaces and data contracts.
- Avoid circular imports.
- Shared utilities must have clearly defined ownership.

## ADR-003: Python-Based Analytical Computation

**Status:** Accepted

**Decision:** Use deterministic Python libraries for statistical calculations and analytical operations.

**Reason:**
- Numerical calculations must be reproducible.
- LLM-generated numbers cannot be treated as verified analytical results.
- Python libraries provide established statistical and ML implementations.

**Consequences:**
- Pandas and NumPy handle tabular and numerical operations.
- Scikit-learn supports preprocessing and ML algorithms.
- AI models interpret computed results rather than inventing them.

## ADR-004: Pre-trained LLMs Instead of Foundation Model Training

**Status:** Accepted

**Decision:** Initially integrate suitable pre-trained LLMs rather than training a foundation model from scratch.

**Reason:**
- Foundation model training requires substantial data, compute and operational resources.
- General language capabilities are already available in established models.
- NEXORA's core value lies in secure organisational analytics and decision support.

**Consequences:**
- Use provider abstraction.
- Evaluate privacy, cost, latency and output quality.
- Use controlled tool calling and structured outputs.
- Consider fine-tuning only if a demonstrated requirement justifies it.

## ADR-005: Task-Specific Predictive Modelling

**Status:** Accepted

**Decision:** Use established ML algorithms and suitable pre-trained predictive models depending on the analytical task and available data.

**Reason:**
- Not every dataset requires predictive modelling.
- Different problems require different algorithms and validation approaches.
- Pre-trained predictive models may not generalise across organisational datasets.

**Consequences:**
- Assess target suitability and data sufficiency first.
- Establish baselines.
- Evaluate models before exposing predictions.
- Support classification, regression, clustering, anomaly detection and forecasting where appropriate.

## ADR-006: Strict Organisation Isolation

**Status:** Accepted

**Decision:** All organisation-owned data, results and model artefacts must be accessed through server-side organisation and permission checks.

**Reason:**
- NEXORA is designed for multiple organisations.
- User authentication alone does not guarantee resource-level access control.
- Data leakage between organisations is unacceptable.

**Consequences:**
- Scope database queries to the authorised organisation.
- Verify ownership and membership for every relevant operation.
- Apply the same restrictions to background jobs, reports and AI tools.
- Test cross-organisation access denial.

## ADR-007: Evidence-Grounded Recommendations

**Status:** Accepted

**Decision:** Every automated analytical insight and recommendation must be traceable to computed evidence.

**Reason:**
- Recommendations should be explainable.
- Users need to understand why an issue was detected.
- Unsupported conclusions undermine trust.

**Consequences:**
- Store relevant metrics, affected columns and supporting observations.
- Distinguish statistical evidence from heuristic rules.
- Avoid presenting correlation as causation.

## ADR-008: Separate Analytics and Data Modification

**Status:** Accepted

**Decision:** Exploratory analysis must not modify the original dataset.

**Reason:**
- Users should be able to inspect their original data.
- Analysis and cleaning are different operations.
- Reproducibility is important.

**Consequences:**
- Cleaning and transformations remain explicit processing operations.
- Analytics functions should operate on data without mutating it.
- Tests should verify input immutability where applicable.

## ADR-009: RAG Introduced When Knowledge Retrieval Is Required

**Status:** Accepted

**Decision:** Introduce retrieval-augmented generation when NEXORA supports organisational document and knowledge retrieval.

**Reason:**
- RAG is useful for policies, definitions, reports and organisational documents.
- It is not a substitute for numerical analytics.
- Adding it prematurely increases architectural complexity.

**Consequences:**
- Plan permission-aware document ingestion and retrieval.
- Keep document knowledge separate from structured-data analytics.
- Cite retrieved organisational sources in relevant responses.

## ADR-010: Incremental Implementation and Regression Testing

**Status:** Accepted

**Decision:** Implement features in small, tested milestones and preserve the working main branch.

**Reason:**
- Reduces regressions.
- Makes debugging easier.
- Keeps project progress traceable.

**Consequences:**
- Develop on the `data` branch.
- Maintain the separate Working and commit repositories.
- Run the complete backend test suite before checkpoints.
- Document verified commit hashes and test counts.

---

## Decision Update Procedure

When a new architectural decision is made:

1. Assign the next ADR number.
2. Describe the problem.
3. Record the decision and alternatives considered.
4. Explain the technical reasoning.
5. Document consequences and trade-offs.
6. Update the Technical Design Document if architecture or interfaces change.

Do not silently overwrite historical decisions. Record superseding decisions with references to the original ADR.
