# GamePulse

## Overview

GamePulse is a player feedback intelligence and predictive analytics platform designed to help video game developers understand player satisfaction, identify emerging issues, and make data-driven development decisions using Steam review data.

## Project Objectives

- Identify common player complaints and praised gameplay features.
- Generate evidence-backed AI recommendations.
- Analyze the impact of game updates on player satisfaction.
- Detect emerging player concerns.
- Predict future player satisfaction.
- Generate automated developer reports.

## Current Features

### Data Extraction
- Steam review API integration with reusable, parameterized extraction functions and multi-game support.
- Automated cursor-based pagination, dynamic batch sizing, and configurable rate limiting.
- HTTP request validation, exception handling, and selective retries with exponential backoff.
- Hash-based review deduplication.
- Real-time collection progress, throughput, and estimated completion times.
- Versioned raw JSON storage with dataset metadata and collection statistics.

### Data Transformation
- Nested JSON flattening, schema standardization, and nullable data types.
- Data quality validation, reporting, and UTC timestamp conversion.
- Review text cleaning while preserving original content.
- Removal of Steam user identifiers and preservation of optional hardware information.
- Feature engineering for player behavior and review analytics.
- Versioned Parquet storage with Zstandard compression and round-trip data integrity verification.

### Database Integration
- Persistent DuckDB analytical database.
- Relational database schema with primary and foreign key constraints.
- Parameterized SQL queries and direct Parquet ingestion.
- Idempotent database initialization, schema migrations, and historical timestamp backfilling.
- Incremental ingestion with timestamp-aware upserts and outdated record rejection.
- Automated reporting of inserted, updated, and skipped records.

### Data Analytics
- Reusable, parameterized SQL analytical queries.
- Game-level review metrics and recommendation percentages.
- Player experience segmentation and playtime analysis.
- Date-filtered review trends and seven-day rolling statistics.
- Hardware-based review analysis with minimum sample thresholds.
- Ranked review retrieval with recommendation filtering.
- Reusable SQL views that reflect underlying data changes.

### Software Reliability
- 88 passing automated unit and integration tests using pytest, mocking, and fixtures.
- Data validation, file-writing exception handling, and database constraint enforcement.
- Database persistence and ingestion idempotency testing.

## Technologies

- Python
- Requests
- JSON
- Git and GitHub
- Pytest
- unittest.mock
- Pathlib
- Pandas
- Apache Parquet
- PyArrow
- Zstandard
- DuckDB
- SQL

## Installation

Create and activate a Python virtual environment, then install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Run the Steam review extraction script from the project root:

```bash
python src/extraction/steam_api.py
```

Extracted reviews are stored in the `data/raw/` directory.

### Automated Data Collection

Run the automated review collection pipeline from the project root:

```bash
python -m src.extraction.collector
```

Collection targets, batch sizes, and request delays are configurable.

Datasets are organized by Steam App ID and saved using timestamped filenames to preserve historical collections.

### Data Transformation

Run the data transformation pipeline from the project root:

```bash
python -m src.transformation.transformer
```

The transformation pipeline standardizes review data, validates data quality, cleans review text, and generates additional analytical features.

Configure the input dataset path before running the script.

Processed datasets are stored as compressed, timestamped Parquet files in the `data/processed/` directory.

### Testing

Run the automated test suite:

    python -m pytest -v

The automated test suite contains 88 passing tests covering
data extraction, transformation, database integration,
and analytical queries.

| Module | Passing Tests |
|---|---:|
| Extraction | 12 |
| Loader | 6 |
| Transformer | 9 |
| Validator | 9 |
| Feature engineering | 10 |
| Processed storage | 7 |
| Database connection | 2 |
| Database schema | 6 |
| Database ingestion | 11 |
| Data analytics | 16 |
| **Total** | **88** |

### Database Integration

Initialize the persistent DuckDB database:

```bash
python -m src.database.schema
```

Ingest processed Parquet review datasets:

```bash
python -m src.database.ingestion
```

The database is stored in `data/database/gamepulse.duckdb`.

Review ingestion supports duplicate prevention, timestamp-aware
updates, outdated record rejection, and ingestion reporting.

### Data Analytics

Run the analytical query module:

    python -m src.analytics.queries

The analytics layer supports game-level statistics,
player experience segmentation, daily and rolling review trends,
hardware breakdowns, and ranked player feedback.

Analytical queries return Pandas DataFrames for downstream
visualization, reporting, and statistical analysis.

## Performance Benchmark

Initial large-scale data collection benchmark using Helldivers 2:

| Metric | Result |
|---|---:|
| Reviews collected | 10,000 |
| Pages retrieved | 101 |
| Duplicates detected | 0 |
| Execution time | 189.97 seconds |
| Collection throughput | 52.64 reviews/sec |
| Collection completion | 100% |
| Passing unit tests | 12 |

Results represent a single live API collection benchmark.
Performance may vary depending on network conditions and API availability.

### Database Integration Benchmark
Following database integration, collection timestamp tracking was
introduced, expanding the standardized schema to 30 columns and
the final analytical schema to 40 columns.

| Metric | Result |
|---|---:|
| Reviews ingested | 10,000 |
| Unique review IDs | 10,000 |
| Database columns | 40 |
| Populated collection timestamps | 10,000 |
| Collection timestamp completeness | 100% |
| Duplicate records after repeated ingestion | 0 |
| Database tests | 19 |
| Total passing automated tests | 72 |
| Full test suite execution time | 8.37 seconds |

## Development Progress

### Data Engineering
- [x] Project planning and architecture
- [x] Development environment setup
- [x] Steam API integration
- [x] Automated pagination, rate limiting, and retry logic
- [x] Review deduplication and performance monitoring
- [x] Versioned raw dataset storage and metadata
- [x] Large-scale collection of 10,000 reviews
- [x] Data transformation and cleaning
- [x] Schema standardization and data quality validation
- [x] Feature engineering
- [x] Compressed Parquet storage and data integrity verification
- [x] SQL database integration
- [x] Relational database schema design
- [x] Schema migration and timestamp backfilling
- [x] Incremental ingestion and timestamp-aware upserts
- [x] Database ingestion reporting
- [x] Automated unit and integration testing (88 passing tests)

### Data Analytics
- [x] Advanced SQL analytics
- [ ] Exploratory data analysis
- [x] Player satisfaction trends and segmentation
- [x] Hardware-based player satisfaction analysis
- [ ] Game update impact analysis
- [ ] Interactive dashboard

### Artificial Intelligence and Machine Learning
- [ ] Natural language processing
- [ ] Topic extraction and classification
- [ ] Emerging player concern detection
- [ ] AI-powered recommendations
- [ ] Predictive modeling
- [ ] Automated developer reports

### Deployment
- [ ] Application deployment
- [ ] Performance optimization
- [ ] Final documentation
## Project Status

Currently in active development.