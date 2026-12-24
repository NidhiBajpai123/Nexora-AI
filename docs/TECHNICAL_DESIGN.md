# NEXORA AI â€” Technical Design Document

**Project:** NEXORA AI
**Tagline:** Intelligence Beyond Data.
**Version:** 0.1
**Status:** Active Development
**Primary Branch:** `data`

---

## 1. Project Overview

NEXORA AI is an organisation-independent analytics and AI-powered decision-support platform.

The platform enables organisations to upload structured datasets, assess data quality, discover patterns, analyse business performance, generate recommendations, and perform predictive analysis where the available data supports it.

The system is designed to support multiple industries rather than relying on a single business domain.

### Core capabilities

1. Data ingestion and validation.
2. Data profiling and quality assessment.
3. Intelligent data recommendations.
4. Exploratory data analysis (EDA).
5. Business and diagnostic analytics.
6. Machine learning and predictive modelling.
7. Explainable AI and model lifecycle management.
8. Goal-driven decision intelligence.
9. Natural-language AI assistant.
10. Organisational knowledge retrieval (RAG).
11. Reporting and continuous monitoring.

## 2. Architectural Principles

- **Domain independence:** Core analytical functionality must not depend on retail-specific assumptions.
- **Modularity:** Each engine has a defined responsibility and interface.
- **Evidence-based results:** Numerical findings must originate from actual computations.
- **No fabricated predictions:** Predictive results require suitable data, a defined task and appropriate evaluation.
- **Data privacy:** Organisations must not access one another's datasets, results or model artefacts.
- **Separation of concerns:** Data processing, analytics, ML, AI and decision logic remain separate.
- **Testability:** Each module must have unit tests and integration tests.
- **Incremental development:** New capabilities must not destabilise existing functionality.

## 3. Target System Architecture

### Frontend
- React
- TypeScript
- Vite

Responsibilities:
- Authentication and user interface.
- Dataset upload and analysis configuration.
- Goal selection and user interaction.
- Dashboards and visualisations.
- Prediction and recommendation presentation.
- AI assistant interface.
- Report access and export.

### Backend
- FastAPI
- Python
- Pydantic
- SQLAlchemy

Responsibilities:
- API endpoints.
- Authentication and authorisation.
- Organisation and project management.
- Dataset management.
- Analytics and ML orchestration.
- AI provider integration.
- Result management.

### Database and Storage
- PostgreSQL for structured application metadata.
- Private file storage for uploaded datasets.
- Controlled storage for trained model artefacts.
- Environment variables for secrets and configuration.

## 4. Backend Module Architecture

### 4.1 Core Application

Location: `backend/app/core/`

Responsibilities:
- Application configuration.
- Authentication and token handling.
- Password hashing.
- Permission management.
- Shared security utilities.

### 4.2 Database and Models

Locations:
- `backend/app/db/`
- `backend/app/models/`
- `database/migrations/`

Responsibilities:
- Database connections and sessions.
- SQLAlchemy models.
- Database migrations.
- Organisation and user relationships.
- Project and dataset metadata.

### 4.3 Data Processing Engine

Location: `backend/app/services/data_processing/`

| Module | Responsibility |
|---|---|
| `loader.py` | Load CSV, XLSX and XLS files |
| `profiler.py` | Structural and statistical profiling |
| `quality.py` | Data quality assessment |
| `processing_service.py` | Coordinate profiling and quality assessment |
| `cleaner.py` | Missing values, duplicates, text and outlier handling |
| `transformer.py` | Encoding, scaling and date transformations |
| `type_converter.py` | Data type conversion |
| `validator.py` | Configurable data validation |

### 4.4 Recommendation Engine

Location: `backend/app/services/recommendations/`

| Module | Responsibility |
|---|---|
| `schemas.py` | Recommendation data contract |
| `rules.py` | Individual recommendation rules |
| `recommendation_engine.py` | Recommendation orchestration and prioritisation |

Current recommendation categories include missing values, duplicates, constant columns, non-finite values, high cardinality and outliers.

### 4.5 Analytics Engine â€” Planned

Location: `backend/app/services/analytics/`

| Module | Responsibility |
|---|---|
| `schemas.py` | Analytics response contracts |
| `descriptive.py` | Extended descriptive statistics |
| `distributions.py` | Numeric and categorical distributions |
| `correlations.py` | Statistical relationships |
| `trends.py` | Time-based analysis |
| `insight_engine.py` | Evidence-backed analytical findings |
| `analytics_service.py` | EDA orchestration |

### 4.6 Business Intelligence Engine â€” Planned

Location: `backend/app/services/business_intelligence/`

Responsibilities:
- KPI calculation.
- Period comparisons.
- Contribution analysis.
- Goal evaluation.
- Business performance analysis.

### 4.7 Machine Learning Engine â€” Planned

Location: `backend/app/services/ml/`

Responsibilities:
- ML task detection.
- Feature engineering.
- Pipeline construction.
- Model selection.
- Training and validation.
- Model evaluation.
- Prediction.
- Model registry and versioning.

The platform will use established ML algorithms and suitable pre-trained predictive models where appropriate. Task-specific model training will be performed only when required by the problem and supported by the data.

### 4.8 Decision Intelligence â€” Planned

Location: `backend/app/services/decision_intelligence/`

Responsibilities:
- Goal-driven recommendations.
- What-if scenario simulation.
- Impact analysis.
- Decision support.

Simulated outcomes must be distinguished from statistically validated forecasts.

### 4.9 AI Layer â€” Planned

Location: `backend/app/services/ai/`

Responsibilities:
- Pre-trained LLM provider integration.
- Natural-language assistant.
- Controlled tool orchestration.
- Evidence-grounded explanations.
- Retrieval-augmented generation (RAG).

LLMs must not independently invent or calculate numerical results. Analytical tools provide verified results for the AI layer to interpret.

## 5. Technology Dependencies

| Dependency | Purpose | Status |
|---|---|---|
| FastAPI | Backend API | Implemented |
| Uvicorn | ASGI server | Implemented |
| Pydantic | Data validation and schemas | Implemented |
| SQLAlchemy | ORM and database operations | Implemented |
| Alembic | Database migrations | Implemented |
| PostgreSQL | Relational database | Implemented |
| Pandas | Tabular data processing | Implemented |
| NumPy | Numerical operations | Implemented |
| Scikit-learn | Data transformations and ML foundations | Installed |
| OpenPyXL | XLSX file support | Implemented |
| xlrd | XLS file support | Implemented |
| pytest | Automated testing | Implemented |
| React | Frontend | Implemented |
| TypeScript | Frontend typing | Implemented |

Additional libraries for statistical analysis, explainability, forecasting, AI providers and RAG will be evaluated when their corresponding phases begin.

Dependencies must be added only when an implemented feature requires them.

## 6. Data Contracts

### 6.1 Dataset Profile

Producer: `profile_dataset(dataframe)`

Output:
- `total_rows`
- `total_columns`
- `duplicate_rows`
- `memory_usage_bytes`
- `columns`

Each column contains:
- `column_name`
- `data_type`
- `missing_values`
- `missing_percentage`
- `unique_values`
- `statistics` where applicable

### 6.2 Data Quality

Producer: `assess_data_quality(dataframe)`

Output:
- Dataset dimensions and cell counts.
- Missing and duplicate counts and percentages.
- Constant columns.
- High-missing-value columns.
- Quality dimension scores.
- Overall measurable quality score.

Validity, consistency and accuracy are not assigned fabricated scores when the necessary rules or reference data are unavailable.

### 6.3 Recommendations

Producer: `generate_recommendations(dataframe)`

Output:
- `dataset_summary`
- `summary`
- `recommendations`

Each recommendation includes:
- `recommendation_id`
- `category`
- `priority`
- `severity`
- `title`
- `description`
- `reason`
- `suggested_action`
- `expected_benefit`
- `potential_risk`
- `affected_columns`
- `evidence`

### 6.4 Planned EDA Contract

Producer: `run_eda(dataframe)` â€” proposed interface.

Top-level response:
- `dataset_summary`
- `descriptive_statistics`
- `distributions`
- `correlations`
- `trends`
- `insights`
- `metadata`

Exact nested schemas will be finalised before implementation and maintained in `analytics/schemas.py`.

All API-facing outputs must be JSON serializable. Missing or statistically unavailable results must be represented explicitly rather than fabricated.

## 7. Security and Multi-Tenancy

The application is designed for multiple organisations.

Security requirements:
- Secure password hashing.
- JWT-based authentication.
- Role-based authorisation.
- Server-side organisation isolation.
- Project and dataset access checks.
- Private dataset storage.
- Secrets excluded from source control.
- Controlled access to model artefacts and analytical results.
- Restricted AI tool execution.
- Audit logging as a production-readiness requirement.

Roles:
- Owner
- Admin
- Analyst
- Viewer

Every data-access operation must enforce the relevant organisation and permission scope on the backend.

## 8. Analytics and ML Execution Principles

### Analytics
- Calculate statistics using deterministic analytical code.
- Validate inputs before computation.
- Preserve source datasets during analysis.
- Attach supporting evidence to generated insights.

### Machine Learning
- Identify the task before selecting a model.
- Check target suitability and data sufficiency.
- Establish baseline models.
- Prevent data leakage.
- Select validation strategies appropriate to the task.
- Evaluate model performance using suitable metrics.
- Explain limitations and uncertainty.
- Store model artefacts with organisation and version information.

### AI
- Use pre-trained LLMs initially.
- Avoid training a foundation model from scratch.
- Use controlled backend tools for data analysis.
- Ground generated explanations in verified analytical results.
- Introduce RAG when organisational documents and knowledge sources are available.

## 9. Testing Strategy

Each new module must include:
1. Unit tests for normal inputs.
2. Edge-case tests.
3. Invalid-input tests.
4. Missing-value and non-finite-value tests where applicable.
5. Integration tests.
6. Full backend regression tests.

Existing functionality must remain operational after new modules are integrated.

## 10. Completed Milestones

| Milestone | Implementation | Status |
|---|---|---|
| Backend foundation | FastAPI, configuration and database foundation | Completed |
| Authentication | Registration, authentication and access control | Completed |
| Organisation management | Organisation membership and roles | Completed |
| Project management | Organisation-scoped project APIs | Completed |
| Dataset management | Upload, validation and metadata management | Completed |
| Data profiling | Structural and statistical profiling | Completed |
| Data quality | Completeness and uniqueness assessment | Completed |
| Data cleaning | Missing values, duplicates, text and outliers | Completed |
| Data transformation | Encoding, scaling and date features | Completed |
| Data type conversion | Type conversion utilities | Completed |
| Data validation | Configurable validation engine | Completed |
| Recommendations | Intelligent data recommendation engine | Completed |

**Latest recorded full backend test result:** 341 passed.

**Latest recorded milestone commit:** `2b58212` â€” Add intelligent data recommendation engine.

## 11. Implementation Roadmap

| Phase | Scope | Status |
|---|---|---|
| 1â€“5 | Backend, data processing, validation and recommendations | Completed |
| 6 | EDA and intelligent insights | Next |
| 7 | Business and diagnostic analytics | Planned |
| 8 | ML foundation | Planned |
| 9 | Predictive intelligence | Planned |
| 10 | Explainability and model lifecycle | Planned |
| 11 | Decision intelligence | Planned |
| 12 | AI assistant and orchestration | Planned |
| 13 | RAG and organisational knowledge | Planned |
| 14 | Reporting and frontend integration | Planned |
| 15 | Production readiness | Planned |

---

**Document maintenance rule:** Update this document whenever a module, dependency, interface, architectural decision or milestone changes. Only verified implementations and test results may be marked completed.
