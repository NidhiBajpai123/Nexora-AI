
import pandas as pd

from backend.app.services.data_processing.cleaner import (
    OutlierDetectionMethod,
    detect_outliers,
)
from backend.app.services.recommendations.schemas import (
    Recommendation,
    create_recommendation,
)


def generate_missing_value_recommendations(
    quality: dict,
    profile: dict,
) -> list[Recommendation]:
    recommendations = []

    missing_cells = quality.get("missing_cells", 0)
    missing_percentage = quality.get("missing_percentage", 0)

    if missing_cells > 0:
        priority = "high" if missing_percentage >= 20 else "medium"

        recommendations.append(
            create_recommendation(
                recommendation_id="REC-MISSING-VALUES",
                category="missing_values",
                priority=priority,
                severity=priority,
                title="Missing values detected",
                description=(
                    f"The dataset contains {missing_cells} missing cells "
                    f"({missing_percentage:.2f}% of all cells)."
                ),
                reason=(
                    "Missing values can reduce analytical reliability "
                    "and affect downstream processing."
                ),
                suggested_action=(
                    "Review missing values and choose an appropriate "
                    "handling strategy for each affected column."
                ),
                expected_benefit=(
                    "Improves dataset completeness and analytical reliability."
                ),
                potential_risk=(
                    "Removing or replacing missing values without considering "
                    "their meaning may introduce bias."
                ),
                evidence={
                    "missing_cells": missing_cells,
                    "missing_percentage": missing_percentage,
                },
            )
        )

    high_missing_columns = quality.get("high_missing_columns", [])

    for column_name in high_missing_columns:
        column_profile = next(
            (
                item
                for item in profile.get("columns", [])
                if item["column_name"] == column_name
            ),
            {},
        )

        missing_values = column_profile.get("missing_values", 0)
        column_missing_percentage = column_profile.get(
            "missing_percentage", 0
        )

        recommendations.append(
            create_recommendation(
                recommendation_id=f"REC-HIGH-MISSING-{column_name}",
                category="missing_values",
                priority="high",
                severity="high",
                title=f"High missing values in '{column_name}'",
                description=(
                    f"Column '{column_name}' contains "
                    f"{column_missing_percentage:.2f}% missing values."
                ),
                reason=(
                    "A high proportion of missing values can affect "
                    "statistical analysis and model performance."
                ),
                suggested_action=(
                    "Investigate the cause of missing values and consider "
                    "an appropriate imputation or removal strategy."
                ),
                expected_benefit=(
                    "Improves the usability of the affected column."
                ),
                potential_risk=(
                    "Removing the column or imputing values without "
                    "domain knowledge may result in information loss."
                ),
                affected_columns=[column_name],
                evidence={
                    "missing_values": missing_values,
                    "missing_percentage": column_missing_percentage,
                },
            )
        )

    return recommendations


def generate_duplicate_recommendations(
    quality: dict,
) -> list[Recommendation]:
    recommendations = []

    duplicate_rows = quality.get("duplicate_rows", 0)
    duplicate_percentage = quality.get("duplicate_percentage", 0)

    if duplicate_rows <= 0:
        return recommendations

    priority = "high" if duplicate_percentage >= 10 else "medium"

    recommendations.append(
        create_recommendation(
            recommendation_id="REC-DUPLICATE-ROWS",
            category="duplicates",
            priority=priority,
            severity=priority,
            title="Duplicate rows detected",
            description=(
                f"The dataset contains {duplicate_rows} duplicate rows."
            ),
            reason=(
                "Duplicate records can distort counts, aggregations, "
                "and statistical analysis."
            ),
            suggested_action=(
                "Review duplicate records and determine whether "
                "they represent redundant entries."
            ),
            expected_benefit=(
                "Improves dataset consistency and reduces redundant records."
            ),
            potential_risk=(
                "Some repeated records may represent legitimate transactions "
                "or events and should not be removed automatically."
            ),
            evidence={
                "duplicate_rows": duplicate_rows,
                "duplicate_percentage": duplicate_percentage,
            },
        )
    )

    return recommendations


def generate_constant_column_recommendations(
    quality: dict,
) -> list[Recommendation]:
    recommendations = []

    constant_columns = quality.get("constant_columns", [])

    for column_name in constant_columns:
        recommendations.append(
            create_recommendation(
                recommendation_id=f"REC-CONSTANT-{column_name}",
                category="constant_columns",
                priority="low",
                severity="low",
                title=f"Constant column detected: '{column_name}'",
                description=(
                    f"Column '{column_name}' contains only one distinct value."
                ),
                reason=(
                    "A constant column generally provides little "
                    "variation for statistical analysis or machine learning."
                ),
                suggested_action=(
                    "Review whether this column is necessary for "
                    "the intended analysis."
                ),
                expected_benefit=(
                    "May reduce unnecessary features and simplify analysis."
                ),
                potential_risk=(
                    "The column may still contain important business "
                    "or operational information."
                ),
                affected_columns=[column_name],
                evidence={
                    "column_name": column_name,
                },
            )
        )

    return recommendations


def generate_non_finite_recommendations(
    profile: dict,
) -> list[Recommendation]:
    recommendations = []

    for column in profile.get("columns", []):
        statistics = column.get("statistics") or {}
        non_finite_values = statistics.get("non_finite_values", 0)

        if non_finite_values <= 0:
            continue

        column_name = column["column_name"]

        recommendations.append(
            create_recommendation(
                recommendation_id=f"REC-NON-FINITE-{column_name}",
                category="non_finite_values",
                priority="high",
                severity="high",
                title=f"Non-finite values detected in '{column_name}'",
                description=(
                    f"Column '{column_name}' contains "
                    f"{non_finite_values} non-finite values."
                ),
                reason=(
                    "Infinite values can distort statistical calculations "
                    "and affect downstream analysis."
                ),
                suggested_action=(
                    "Review positive and negative infinity values and "
                    "replace or handle them appropriately."
                ),
                expected_benefit=(
                    "Improves numerical reliability and analysis quality."
                ),
                potential_risk=(
                    "Replacing non-finite values without understanding "
                    "their source may affect analytical results."
                ),
                affected_columns=[column_name],
                evidence={
                    "non_finite_values": non_finite_values,
                },
            )
        )

    return recommendations


def generate_high_cardinality_recommendations(
    dataframe: pd.DataFrame,
    profile: dict,
) -> list[Recommendation]:
    recommendations = []

    total_rows = len(dataframe)

    if total_rows < 10:
        return recommendations

    for column in profile.get("columns", []):
        column_name = column["column_name"]

        if column_name not in dataframe.columns:
            continue

        column_data = dataframe[column_name]

        if not (
            pd.api.types.is_object_dtype(column_data)
            or isinstance(column_data.dtype, pd.CategoricalDtype)
            or pd.api.types.is_string_dtype(column_data)
        ):
            continue

        unique_values = column.get("unique_values", 0)
        cardinality_ratio = unique_values / total_rows

        if unique_values < 10 or cardinality_ratio < 0.5:
            continue

        recommendations.append(
            create_recommendation(
                recommendation_id=f"REC-CARDINALITY-{column_name}",
                category="high_cardinality",
                priority="medium",
                severity="medium",
                title=f"High cardinality detected in '{column_name}'",
                description=(
                    f"Column '{column_name}' contains {unique_values} "
                    f"unique values across {total_rows} rows."
                ),
                reason=(
                    "High-cardinality categorical columns can create "
                    "many features during one-hot encoding."
                ),
                suggested_action=(
                    "Review the column's purpose and consider "
                    "appropriate encoding or grouping techniques."
                ),
                expected_benefit=(
                    "May reduce feature dimensionality and "
                    "improve processing efficiency."
                ),
                potential_risk=(
                    "Grouping or transforming categories may remove "
                    "meaningful distinctions."
                ),
                affected_columns=[column_name],
                evidence={
                    "unique_values": unique_values,
                    "total_rows": total_rows,
                    "cardinality_ratio": cardinality_ratio,
                },
            )
        )

    return recommendations


def generate_outlier_recommendations(
    dataframe: pd.DataFrame,
) -> list[Recommendation]:
    recommendations = []

    numeric_columns = [
        column
        for column in dataframe.columns
        if (
            pd.api.types.is_numeric_dtype(dataframe[column])
            and not pd.api.types.is_bool_dtype(dataframe[column])
        )
    ]

    if not numeric_columns:
        return recommendations

    _, outlier_report = detect_outliers(
        dataframe,
        columns=numeric_columns,
        method=OutlierDetectionMethod.IQR,
    )

    for column_name, details in outlier_report["columns"].items():
        outlier_count = details["outlier_count"]

        if outlier_count <= 0:
            continue

        priority = "high" if outlier_count >= 5 else "medium"

        recommendations.append(
            create_recommendation(
                recommendation_id=f"REC-OUTLIERS-{column_name}",
                category="outliers",
                priority=priority,
                severity=priority,
                title=f"Potential outliers detected in '{column_name}'",
                description=(
                    f"Column '{column_name}' contains "
                    f"{outlier_count} potential outlier values."
                ),
                reason=(
                    "Extreme numerical values can influence statistical "
                    "summaries and analytical results."
                ),
                suggested_action=(
                    "Investigate the identified values and determine "
                    "whether they are valid observations or data errors."
                ),
                expected_benefit=(
                    "Improves understanding of unusual numerical values "
                    "and their potential impact on analysis."
                ),
                potential_risk=(
                    "Removing valid extreme observations may discard "
                    "important business information."
                ),
                affected_columns=[column_name],
                evidence={
                    "method": outlier_report["method"],
                    "outlier_count": outlier_count,
                    "lower_bound": details["lower_bound"],
                    "upper_bound": details["upper_bound"],
                },
            )
        )

    return recommendations