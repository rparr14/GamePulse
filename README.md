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

- Steam review API integration.
- Reusable, parameterized data extraction functions.
- HTTP request validation and exception handling.
- Support for multiple Steam games.
- Configurable review batch sizes.
- Raw JSON data storage.
- Automated cursor-based pagination for large-scale review collection.
- Dynamic batch sizing and configurable rate limiting.
- Selective HTTP retries with exponential backoff.
- Hash-based review deduplication.
- Real-time progress tracking, collection rates, and estimated completion times.
- Timestamped dataset storage with metadata and collection statistics.
- Automated unit testing using pytest, mocking, and fixtures.
- File-writing exception handling.

## Technologies

- Python
- Requests
- JSON
- Git and GitHub
- Pytest
- unittest.mock
- Pathlib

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

### Testing

Run the automated test suite:

```bash
python -m pytest -v
```

The current test suite contains 12 passing tests covering API requests,
retry behavior, deduplication, file storage, metadata, and exception handling.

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

## Development Progress

- [x] Project planning and architecture
- [x] Development environment setup
- [x] Steam API integration
- [x] Basic data extraction and storage
- [x] Automated pagination
- [x] Dynamic batch sizing and rate limiting
- [x] Retry logic and exponential backoff
- [x] Review deduplication
- [x] Collection progress and performance monitoring
- [x] Versioned dataset storage and metadata
- [x] Extraction and storage unit testing
- [x] Large-scale collection of 10,000 reviews
- [ ] Data transformation and cleaning
- [ ] SQL database integration
- [ ] Exploratory data analysis
- [ ] Interactive dashboard
- [ ] Natural language processing
- [ ] AI-powered recommendations
- [ ] Predictive modeling
- [ ] Application deployment

## Project Status

Currently in active development.