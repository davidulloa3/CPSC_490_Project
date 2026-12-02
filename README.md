# Stock Signal Generator for Intraday and Short-term Trading

CPSC 490: Undergraduate Seminar in Computer Science, California State University, Fullerton

A rule-based tool that scans historical and live market data and generates trade signals using Smart Money Concepts (SMC). Signals are served through a backend API and displayed on a web dashboard.

> **Status:** In development (Fall 2026). Design and specification phase is wrapping up; implementation and testing are next.

## Team

| Name | Focus |
| --- | --- |
| John Benson | Risk analysis, AI in trading research, testing strategy |
| Brandon Schaefer | Website UI design, database design, data import |
| David Ulloa | Backend API design, data validation and preprocessing, repository |
| Kevin Qi | Data source selection, system architecture, database design |
| Avinash Patel | SMC detection specification, testing strategy |

## Problem

Traders cannot watch charts all day, and spotting SMC patterns by eye is slow and subjective. Definitions of SMC concepts also vary between sources. This project turns those concepts into written, testable rules so signals can be generated automatically and verified against historical data.

## Features

- Detection of SMC patterns: **BOS** (break of structure), **CHOCH** (change of character), **FVG** (fair value gap), and **POI** (point of interest)
- Ingestion of historical and live market data from a selected provider
- Data validation and preprocessing (missing values, duplicates, inconsistent timestamps, invalid prices, API failures)
- Backend API that serves signals to the dashboard
- Web dashboard for stock data and signal visualization
- Backtesting framework with documented evaluation metrics (signal precision, false positive rate, backtest performance) and safeguards against data leakage

## Architecture

```
Market Data API --> Validation & Preprocessing --> SMC Signal Engine --> Database --> Backend API --> Web Dashboard
```

| Component | Responsibility |
| --- | --- |
| Data intake | Pulls historical and live prices from the chosen API |
| Preprocessing | Cleans, validates, and standardizes incoming data |
| Signal engine | Applies the written SMC detection rules |
| Database | Stores market data and generated signals |
| Backend API | Exposes endpoints (methods, parameters, responses, error handling) for the dashboard |
| Web dashboard | Displays navigation, stock data, and signals |

## Repository Structure

> Adjust this section to match the actual layout of the repo.

```
.
|-- docs/            # Specs, diagrams, and written deliverables
|   |-- api-spec/
|   |-- smc-rules/
|   |-- database/
|   |-- preprocessing-plan/
|   |-- testing-plan/
|   `-- ethics/
|-- backend/         # API and data pipeline
|-- signal-engine/   # SMC detection logic
|-- frontend/        # Web dashboard
|-- tests/           # Unit tests and backtesting
`-- README.md
```

## Tech Stack

> Fill in once the stack is finalized.

| Layer | Technology |
| --- | --- |
| Frontend | [TBD] |
| Backend | [TBD] |
| Database | [TBD] |
| Market data provider | [TBD] |
| Testing | [TBD] |

## Getting Started

> Placeholder instructions. Update with real commands once the code is in place.

### Prerequisites

- [Language runtime and version]
- [Database]
- API key for the selected market data provider

### Installation

```bash
git clone git@github.com:davidulloa3/CPSC_490_Project.git
cd CPSC_490_Project
# install dependencies
[install command]
```

### Configuration

Create a `.env` file in the project root. Never commit it.

```
MARKET_DATA_API_KEY=your_key_here
DATABASE_URL=your_database_url
```

### Run

```bash
[start command]
```

## Testing

The testing plan covers at least 8 documented cases across BOS, CHOCH, FVG, and POI detection, including valid and invalid pattern scenarios, plus backtesting on historical data.

```bash
[test command]
```

## Documentation

- Project statement and proposed solution
- Ethical considerations document (AI-assisted stock trading)
- RACII chart and project schedule
- SMC algorithm specification
- API specification
- Data validation and preprocessing plan
- Testing strategy

## Roadmap

- [x] Project proposal and statement of need
- [x] Ethical considerations document
- [x] RACII chart and GitHub repository
- [ ] Finalize data source
- [ ] System architecture and data-flow diagram
- [ ] Database design and schema
- [ ] SMC detection specification
- [ ] API specification
- [ ] Preprocessing plan
- [ ] Build, testing, and backtesting
- [ ] Poster presentation and project demonstration

## Contributing

1. Create a feature branch from `main`: `git checkout -b feature/short-description`
2. Commit with clear messages
3. Open a pull request and request a review from at least one teammate
4. Merge after approval

## Disclaimer

This is an academic project. Nothing here is financial advice, and signals are not a recommendation to buy or sell any security. Trading involves risk of loss.

## License

[Choose a license, e.g. MIT, or state "For academic use only."]
