# Stock Analysis Project Architecture

```mermaid
graph TD
    %% Styles
    classDef agent fill:#e1f5fe,stroke:#01579b,stroke-width:2px;
    classDef tool fill:#fff3e0,stroke:#e65100,stroke-width:1px,stroke-dasharray: 5 5;
    classDef input fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef output fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px;

    subgraph Inputs
        Start(["User Input: Stock Symbol & Date"])
    end
    class Start input

    subgraph "Stock Analysis Crew (Sequential Process)"
        direction TB
        
        %% Agent 1: Financial Analyst
        subgraph "Financial Analyst Agent"
            FA["Financial Analyst"]
            T1("Task: Financial Analysis")
            T3("Task: Filings Analysis")
            
            %% Tools
            FA_Tools["Tools: ScrapeWebsite, WebsiteSearch, SEC10K, Calculator"]
            
            FA --- FA_Tools
            FA --> T1
            FA --> T3
        end
        class FA agent
        class FA_Tools tool

        %% Agent 2: Research Analyst
        subgraph "Research Analyst Agent"
            RA["Research Analyst"]
            T2("Task: Research")
            
            %% Tools
            RA_Tools["Tools: ScrapeWebsite, SEC10Q, SEC10K"]
            
            RA --- RA_Tools
            RA --> T2
        end
        class RA agent
        class RA_Tools tool

        %% Agent 3: Quote Agent
        subgraph "Quote Agent"
            QA["Quote Agent"]
            T4("Task: Realtime Quote")
            
            %% Tools
            QA_Tools["Tools: RealTimeStockLib, Calculator"]
            
            QA --- QA_Tools
            QA --> T4
        end
        class QA agent
        class QA_Tools tool

        %% Agent 4: Investment Advisor
        subgraph "Investment Advisor Agent"
            IA["Investment Advisor"]
            T5("Task: Recommend")
            
            %% Tools
            IA_Tools["Tools: ScrapeWebsite, WebsiteSearch"]
            
            IA --- IA_Tools
            IA --> T5
        end
        class IA agent
        class IA_Tools tool
    end

    subgraph Outputs
        FinalReport(["Final Investment Report .md"])
    end
    class FinalReport output

    %% Flow
    Start --> FA
    T1 & T3 & T2 & T4 --> IA
    IA --> FinalReport

    %% Context Dependencies
    T1 -.-> T5
    T2 -.-> T5
    T3 -.-> T5
    T4 -.-> T5
```
