from pipeline.graph import run_langgraph_pipeline


def run_daily_job():
    """Run the LangGraph pipeline once for scheduled execution."""
    result = run_langgraph_pipeline()
    print("Scheduled job completed.")
    print(result)


if __name__ == "__main__":
    run_daily_job()
