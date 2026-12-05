from app.algorithms.forecast_errors import (
    calculate_forecast_errors
)


def evaluate_model_performance(
    backtest_result: dict
) -> dict:

    comparisons = backtest_result["comparisons"]

    if not comparisons:

        raise ValueError(
            "Backtest comparisons cannot be empty"
        )

    initial_debt = backtest_result[
        "initial_debt_to_gdp"
    ]

    actual = [
        record["actual"]
        for record in comparisons
    ]

    predicted = [
        record["predicted"]
        for record in comparisons
    ]

    benchmark = [
        initial_debt
        for _ in comparisons
    ]

    model_metrics = calculate_forecast_errors(
        actual,
        predicted
    )

    benchmark_metrics = calculate_forecast_errors(
        actual,
        benchmark
    )

    model_rmse = model_metrics["rmse"]

    benchmark_rmse = benchmark_metrics["rmse"]

    skill_score = None

    if benchmark_rmse > 0:

        skill_score = (
            1 - model_rmse / benchmark_rmse
        )

    rmse_improvement = (
        benchmark_rmse - model_rmse
    )

    return {
        "model_metrics": model_metrics,
        "benchmark_metrics": benchmark_metrics,
        "skill_score": skill_score,
        "rmse_improvement": rmse_improvement,
        "outperforms_benchmark": (
            model_rmse < benchmark_rmse
        ),
        "benchmark_type": "persistence"
    }