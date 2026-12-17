# Global Debt Sustainability & Forecasting Platform (GDS&FP)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![AWS](https://img.shields.io/badge/AWS-EC2-FF9900)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![CI](https://github.com/veronica-foltz/gdsfp/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/License-MIT-green)

A full-stack financial intelligence platform for sovereign debt forecasting, fiscal sustainability assessment, quantitative risk modeling, and economic policy simulation.

GDS&FP integrates international economic data with mathematical forecasting models and statistical simulations to evaluate long-term government debt trajectories under changing macroeconomic conditions.

## Live Application

- [Live Dashboard](https://18.191.177.137/?v=2)
- [Source Code](https://github.com/veronica-foltz/gdsfp)

## Key Features

### Sovereign Debt Forecasting

- Multi-year debt-to-GDP projections
- Interest rate and economic growth modeling
- Primary fiscal balance analysis
- Debt sustainability threshold detection
- Debt stabilization calculations

### International Economic Intelligence

- World Bank economic data integration
- IMF debt data integration
- Federal Reserve Economic Data (FRED) integration
- Historical macroeconomic indicators
- Country-level economic profiles
- Cross-country debt trajectory comparisons
- Reporting-year alignment across economic datasets

### Economic Policy Simulation

- Baseline and alternative scenario modeling
- Fiscal consolidation analysis
- Interest rate shock simulations
- Economic growth shock simulations
- Comparative policy outcome analysis

### Quantitative Risk Analysis

- Monte Carlo simulations
- Correlated macroeconomic risk factors
- Probability distributions and percentile analysis
- Debt threshold breach probabilities
- Sensitivity analysis
- Historical model calibration
- Forecast backtesting and error evaluation

### Interactive Analytics Dashboard

- Economic indicator visualization
- Interactive debt forecasting charts
- Country comparison workspace
- Scenario analysis interface
- Monte Carlo risk visualization
- Sensitivity analysis tools
- Historical backtesting interface

## Mathematical Framework

The platform implements a sovereign debt dynamics model:

$$
d_{t+1} = \frac{1+i_t}{1+g_t}d_t-pb_t
$$

Where:

- $d_t$ = Current debt-to-GDP ratio
- $i_t$ = Nominal interest rate
- $g_t$ = Nominal GDP growth rate
- $pb_t$ = Primary fiscal balance as a share of GDP

A positive primary balance represents a fiscal surplus, while a negative primary balance represents a deficit.

Monte Carlo simulations extend the deterministic model by introducing stochastic variation in macroeconomic assumptions to estimate potential debt outcomes and associated financial risks.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI, Pydantic |
| Frontend | React, JavaScript, Vite |
| Quantitative Computing | NumPy, Statistical Modeling |
| Data Visualization | Recharts |
| API Integration | HTTPX, REST APIs |
| Economic Data | World Bank, IMF, FRED |
| Infrastructure | AWS EC2, Docker, Nginx |
| Security | HTTPS, TLS, Let's Encrypt |
| Testing | Pytest |
| Continuous Integration | GitHub Actions |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[React Analytics Dashboard] --> B[Nginx HTTPS Reverse Proxy]
    B --> C[FastAPI Backend - Docker]
    C --> D[Debt Forecasting Engine]
    C --> E[Quantitative Risk Engine]
    C --> F[Economic Data Services]
    C --> G[Historical Backtesting Engine]
    F --> H[TTL Cache]
    H --> I[World Bank API]
    H --> J[IMF Data]
    H --> K[FRED Data]
```

The production application is hosted on AWS EC2, with Nginx serving the React frontend and routing API requests to a containerized FastAPI backend.

## Engineering Highlights

- Modular backend architecture separating API routes, business logic, mathematical algorithms, and external data services.
- Concurrent economic data retrieval using thread pools.
- Time-to-live caching to reduce redundant external API requests.
- Exponential backoff and jitter for transient network failures.
- Fallback request handling for external API errors.
- Input validation and centralized application configuration.
- Production API rate limiting and connection limits.
- Docker resource constraints for efficient cloud hosting.
- Automated TLS certificate renewal.
- Health monitoring and system diagnostics.
- Automated backend testing and frontend build validation through GitHub Actions.

## API Capabilities

| Method | Endpoint | Description |
|---|---|---|
| POST | `/forecast/` | Generate debt forecasts |
| POST | `/fiscal/analyze` | Evaluate fiscal sustainability |
| GET | `/economic/{country_code}/{indicator}` | Retrieve economic indicators |
| GET | `/countries/{country_code}/profile` | Generate country profiles |
| POST | `/countries/{country_code}/forecast` | Generate country forecasts |
| POST | `/scenarios/compare` | Compare economic scenarios |
| POST | `/scenarios/policy` | Evaluate policy alternatives |
| POST | `/quantitative/monte-carlo` | Simulate financial risk |
| POST | `/quantitative/sensitivity` | Evaluate parameter sensitivity |
| POST | `/comparison/countries` | Compare sovereign debt trajectories |
| GET | `/system/live` | Check application health |
| GET | `/system/cache` | Inspect cache performance |

Production API requests are routed through the `/api` prefix.

## Project Structure

```text
gdsfp/
├── .github/
│   └── workflows/
├── backend/
│   ├── app/
│   │   ├── algorithms/
│   │   ├── core/
│   │   ├── services/
│   │   ├── utils/
│   │   └── main.py
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── services/
│   └── package.json
├── LICENSE
└── README.md
```

GitHub Actions automatically performs:

- Backend dependency installation
- Automated Python testing
- Docker image build validation
- Frontend dependency installation
- React production builds

## Production Deployment

The application is deployed using:

- AWS EC2 cloud infrastructure
- Dockerized FastAPI backend
- Nginx reverse proxy
- Static React production assets
- Let's Encrypt HTTPS certificates
- Automated certificate renewal
- API request and connection rate limiting
- GitHub Actions continuous integration

Production releases are currently deployed manually.

## Current Limitations

- Economic data availability varies by country and reporting year.
- External data providers may experience temporary outages or response delays.
- Country comparisons require compatible historical economic observations.
- IMF and World Bank debt indicators may use different government debt definitions.
- Forecast accuracy depends on the quality of underlying data and model assumptions.
- The production environment currently uses an EC2 public IP address rather than a custom domain.

## Future Development

- Improved handling of incomplete economic datasets
- Persistent economic data caching
- Expanded international data coverage
- Enhanced IMF and FRED dashboard visualization
- Additional quantitative forecasting models
- Automated production deployment with AWS Systems Manager
- Frontend performance optimization

## Disclaimer

GDS&FP is an independent software engineering and quantitative research project intended for educational and analytical purposes.

Forecasts and simulations represent hypothetical economic outcomes based on model assumptions. They are not official government projections, guarantees of future outcomes, or financial advice.

## License

This project is licensed under the MIT License.

## Author

Veronica Foltz

Computer Science Graduate | Software Engineering | Quantitative Financial Technology

- [GitHub](https://github.com/veronica-foltz)
- [Portfolio](https://veronica-foltz.github.io/portfolio/)
