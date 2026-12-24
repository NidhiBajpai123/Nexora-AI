# NEXORA AI â€” Implementation Roadmap

**Version:** 0.1
**Status:** Active Development
**Primary Branch:** `data`

## Project Development Rules

Every phase follows this workflow:

1. Inspect existing implementation.
2. Finalise architecture and module responsibilities.
3. Define input/output data contracts.
4. Implement one module at a time.
5. Write unit tests and edge-case tests.
6. Integrate modules.
7. Run integration tests.
8. Run the complete backend regression suite.
9. Review code quality, performance and security.
10. Update documentation and commit/push after verification.

A feature is completed only when its implementation and tests are verified.

---

## Phase 1â€“5: Backend and Data Intelligence Foundation

**Status: Completed**

| Phase | Scope | Status |
|---|---|---|
| 1 | Backend foundation, configuration and database | Completed |
| 2 | Authentication and organisation management | Completed |
| 3 | Dataset management and data processing | Completed |
| 4 | Configurable data validation engine | Completed |
| 5 | Intelligent data recommendation engine | Completed |

### Verified checkpoint

- Latest milestone: Intelligent Data Recommendations.
- Commit: `2b58212`
- Full backend tests: 341 passed.
- Branch: `data`.

## Phase 6: Exploratory Data Analysis and Intelligent Insights

**Status: Next**

Objective: Build a domain-independent EDA engine that discovers statistical patterns, distributions, relationships and trends.

Planned modules:

| Module | Responsibility |
|---|---|
| `schemas.py` | Standard analytics data contracts |
| `descriptive.py` | Extended descriptive statistics |
| `distributions.py` | Numerical and categorical distributions |
| `correlations.py` | Statistical relationships |
| `trends.py` | Temporal patterns |
| `insight_engine.py` | Evidence-backed analytical findings |
| `analytics_service.py` | EDA orchestration |

Implementation sequence:

1. Define EDA schemas.
2. Implement descriptive analytics.
3. Implement numerical distributions.
4. Implement categorical distributions.
5. Implement correlation analysis.
6. Implement temporal analysis.
7. Implement automated insight generation.
8. Integrate the EDA service.
9. Test edge cases and run the full regression suite.

Completion criteria:
- All outputs are structured and JSON serializable.
- Insufficient or invalid data is handled safely.
- Insights contain supporting evidence.
- Existing data-processing functionality remains unchanged.

## Phase 7: Business and Diagnostic Analytics

**Status: Planned**

Objective: Understand organisational performance and investigate why metrics change.

Planned capabilities:
- Configurable KPI engine.
- Period-over-period comparisons.
- Contribution and variance analysis.
- Goal-based performance assessment.
- Segmentation and cohort analysis.
- Root-cause investigation where supported by evidence.

Potential modules:
- `kpi_engine.py`
- `comparisons.py`
- `contribution.py`
- `goal_analyzer.py`

Completion criteria:
- KPI definitions are configurable.
- Calculations are reproducible.
- Comparisons use appropriate periods and denominators.
- Diagnostic conclusions distinguish evidence from hypotheses.

## Phase 8: Machine Learning Foundation

**Status: Planned**

Objective: Establish reusable and reliable ML infrastructure.

Planned capabilities:
- ML task detection.
- Target and feature suitability checks.
- Feature engineering.
- Preprocessing pipelines.
- Baseline model creation.
- Model selection and comparison.
- Training and validation.
- Evaluation metrics.
- Data leakage prevention.

Potential modules:
- `task_detector.py`
- `feature_engineering.py`
- `pipelines.py`
- `model_selection.py`
- `training.py`
- `evaluation.py`

Completion criteria:
- Training is performed only for suitable tasks.
- Validation strategies match the task.
- Baselines are available for comparison.
- Model results include limitations and evaluation details.

## Phase 9: Predictive Intelligence

**Status: Planned**

Objective: Provide predictions when the dataset and organisational objective support them.

Capabilities:
- Classification.
- Regression.
- Clustering.
- Anomaly detection.
- Time-series forecasting.
- Prediction confidence and limitations.
- Selective use of suitable pre-trained predictive models.

Candidate algorithms include Logistic Regression, Random Forest, Gradient Boosting, K-Means and Isolation Forest.

Pre-trained tabular and time-series models may be evaluated separately. They must not be assumed suitable for every organisation.

Completion criteria:
- Prediction task is correctly identified.
- Model suitability is assessed.
- Results are evaluated against appropriate baselines.
- Unsupported predictions are refused with an explanation.

## Phase 10: Explainability and Model Lifecycle

**Status: Planned**

Objective: Make predictive results understandable, reproducible and manageable.

Capabilities:
- Feature importance.
- Model explainability, including SHAP where appropriate.
- Model artefact storage.
- Model versioning.
- Training metadata.
- Prediction history.
- Model performance monitoring.
- Retraining recommendations.

Completion criteria:
- Model versions are traceable.
- Artefacts are organisation-scoped.
- Evaluation results are retained.
- Model limitations are visible.

## Phase 11: Decision Intelligence

**Status: Planned**

Objective: Convert verified analytics into actionable organisational decisions.

Capabilities:
- Goal-driven recommendations.
- Impact analysis.
- What-if scenario simulation.
- Alternative comparisons.
- Expected benefits and risks.
- Decision prioritisation.

Completion criteria:
- Recommendations are linked to evidence.
- Scenario simulations are labelled as simulations.
- Forecasts and hypothetical outcomes are clearly distinguished.

## Phase 12: AI Assistant and Orchestration

**Status: Planned**

Objective: Allow users to interact with NEXORA using natural language.

Capabilities:
- Pre-trained LLM integration.
- Natural-language dataset questions.
- Controlled analytical tool calling.
- Analysis orchestration.
- Context-aware responses.
- Evidence-grounded explanations.
- Report generation assistance.

Completion criteria:
- LLMs cannot execute arbitrary backend code.
- Numerical answers come from analytical tools.
- External AI data sharing is controlled and disclosed.
- Organisation permissions apply to every tool call.

## Phase 13: RAG and Organisational Knowledge

**Status: Planned**

Objective: Allow NEXORA to use organisation-specific documents and knowledge.

Capabilities:
- Document ingestion.
- Text extraction and chunking.
- Embedding generation.
- Vector retrieval.
- Permission-aware knowledge search.
- Source-grounded answers.

RAG will be introduced when document-based organisational knowledge is supported, not simply to create a chatbot.

## Phase 14: Reporting and Frontend Integration

**Status: Planned**

Objective: Present analytical and predictive capabilities through a complete user experience.

Capabilities:
- Interactive dashboards.
- EDA visualisations.
- KPI and goal dashboards.
- Prediction interfaces.
- Recommendation views.
- AI assistant interface.
- PDF and Excel reports.
- Analysis history.

Completion criteria:
- Frontend values originate from backend results.
- Loading, empty, error and unavailable states are handled.
- Users can access only authorised results.

## Phase 15: Production Readiness

**Status: Planned**

Objective: Prepare the platform for reliable multi-organisation usage.

Capabilities:
- Background processing.
- Job tracking and retry handling.
- Model and dataset isolation.
- Audit logging.
- Security hardening.
- Performance optimisation.
- Observability and monitoring.
- Deployment and operational documentation.

Completion criteria:
- Long-running work does not block API requests.
- Organisation isolation is tested.
- Sensitive data is protected.
- Failures are observable and recoverable.

---

## Progress Tracking Rules

For every phase, record:
- Implemented modules.
- Test files and test results.
- Dependencies introduced.
- Integration status.
- Security considerations.
- Git commit hash.
- Outstanding limitations.

Do not mark planned functionality as completed. Update this document at every verified milestone.
