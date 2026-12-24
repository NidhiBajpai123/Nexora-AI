
import pandas as pd

import pandas as pd

from backend.app.services.data_processing.profiler import profile_dataset
from backend.app.services.data_processing.quality import assess_data_quality

from backend.app.services.recommendations.rules import (
    generate_missing_value_recommendations,
    generate_duplicate_recommendations,
    generate_constant_column_recommendations,
    generate_non_finite_recommendations,
    generate_high_cardinality_recommendations,
    generate_outlier_recommendations,
)

PRIORITY_ORDER = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
}


def generate_recommendations(dataframe: pd.DataFrame) -> dict:
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if dataframe.empty and len(dataframe.columns) == 0:
        raise ValueError("Cannot generate recommendations for an empty dataset.")

    profile = profile_dataset(dataframe)
    quality = assess_data_quality(dataframe)

    recommendations = []

    recommendations.extend(
        generate_missing_value_recommendations(quality, profile)
    )

    recommendations.extend(
        generate_duplicate_recommendations(quality)
    )

    recommendations.extend(
        generate_constant_column_recommendations(quality)
    )

    recommendations.extend(
        generate_non_finite_recommendations(profile)
    )

    recommendations.extend(
        generate_high_cardinality_recommendations(dataframe, profile)
    )

    recommendations.extend(
        generate_outlier_recommendations(dataframe)
    )

    recommendations.sort(
        key=lambda item: (
            PRIORITY_ORDER.get(item["priority"], 99),
            item["recommendation_id"],
        )
    )

    priority_counts = {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0,
    }

    for recommendation in recommendations:
        priority = recommendation["priority"]

        if priority in priority_counts:
            priority_counts[priority] += 1

    return {
        "dataset_summary": {
            "total_rows": profile["total_rows"],
            "total_columns": profile["total_columns"],
            "quality_score": quality["quality_score"],
        },
        "summary": {
            "total_recommendations": len(recommendations),
            "priority_counts": priority_counts,
        },
        "recommendations": recommendations,
    }