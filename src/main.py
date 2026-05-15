from crew import StockAnalysisCrew
from datetime import datetime
from zoneinfo import ZoneInfo

def run():
    inputs = {
        'company_stock': 'ACN',
        'today': datetime.now(ZoneInfo("Europe/Madrid")).isoformat(timespec='seconds')

    }
    return StockAnalysisCrew().crew().kickoff(inputs=inputs)


if __name__ == "__main__":
    print("## Welcome to Stock Analysis Crew")
    print('-------------------------------')
    result = run()
    print("\n\n########################")
    print("## Here is the Report")
    print("########################\n")
    print(result)
