# Stock Analysis Multi-Agent System

This repository contains a multi-agent system built with [CrewAI](https://github.com/joaomdmoura/crewAI) designed to autonomously perform deep financial and market analysis of publicly traded companies.

## Architecture

The system orchestrates a sequential process involving four specialized AI agents to generate a comprehensive investment report.

1. **Financial Analyst Agent**: Analyzes the financial health and foundational metrics using SEC 10-K filings.
2. **Research Analyst Agent**: Focuses on recent performance and quarter-over-quarter metrics using SEC 10-Q filings.
3. **Quote Agent**: Fetches near real-time pricing data and trading metrics.
4. **Investment Advisor Agent**: Synthesizes the data from the previous agents to formulate a final recommendation and report.

The main entry point is `src/main.py`, which triggers the execution.

## External Tools & Integrations

The agents utilize several external tools to gather context:
- **SEC API** (`sec_api`): Extracts data from SEC 10-K and 10-Q forms.
- **YFinance** (`yfinance`): Retrieves real-time and historical stock quotes.
- **Serper** (`crewai_tools.WebsiteSearchTool`): Executes web searches.
- **Browserless** (`crewai_tools.ScrapeWebsiteTool`): Scrapes web content for analysis.

## Environment Variables

To run the application, the following environment variables must be defined in a `.env` file at the root of the project:
- `OPENAI_API_KEY`: Primary LLM Key (used by default).
- `GEMINI_API_KEY`: Optional LLM Key for Google Gemini (useful for A/B testing).
- `SERPER_API_KEY`: Key for Google Search results.
- `BROWSERLESS_API_KEY`: Key for web scraping.
- `SEC_API_API_KEY`: Key to fetch SEC filings from sec-api.io.

## Setup Instructions

1. Install dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements
```

2. Copy `.env.example` to `.env` and fill in your API keys.

3. Run the analysis:
```bash
PYTHONPATH=src python src/main.py
```

## LLM Configuration (A/B Testing: OpenAI vs Gemini)

The codebase is currently configured to use OpenAI (`gpt-4o-mini`) as the primary LLM provider. However, the architecture is designed to easily swap to Google Gemini (`gemini-2.5-flash`) for performance comparison.

To switch to Gemini:
1. Ensure your `GEMINI_API_KEY` is set in the `.env` file.
2. Open `src/crew.py`.
3. Locate the `ws_config` dictionary.
4. Comment out the OpenAI provider configuration and uncomment the Google configuration block provided in the source code.

## Potential Future Improvements

- **Dynamic Inputs**: Refactor `src/main.py` to prompt the user for the stock symbol (e.g., using `input()`) rather than hardcoding `'ACN'`, making the tool more versatile for end-users.
- **API Endpoints**: Wrap the execution in a FastAPI layer for cloud invocation.
