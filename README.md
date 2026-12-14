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

## Technologies

- Python
- Requests
- JSON
- Git and GitHub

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

## Development Progress

- [x] Project planning and architecture
- [x] Development environment setup
- [x] Steam API integration
- [x] Basic data extraction and storage
- [ ] Automated pagination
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