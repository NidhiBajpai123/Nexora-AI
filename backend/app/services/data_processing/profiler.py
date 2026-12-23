
import pandas as pd


def profile_dataset(dataframe: pd.DataFrame) -> dict:
    """Generate a structural and statistical profile of a dataset."""

    if dataframe.empty and len(dataframe.columns) == 0:
        raise ValueError("Cannot profile an empty dataset.")

    column_profiles = []

    for position, column in enumerate(dataframe.columns):
        column_data = dataframe.iloc[:, position]

        missing_values = int(column_data.isna().sum())

        missing_percentage = (
            float(column_data.isna().mean() * 100)
            if len(dataframe) > 0
            else 0.0
        )

        column_profile = {
            "column_name": str(column),
            "data_type": str(column_data.dtype),
            "missing_values": missing_values,
            "missing_percentage": round(missing_percentage, 2),
            "unique_values": int(column_data.nunique()),
        }

        is_boolean = pd.api.types.is_bool_dtype(column_data)
        is_numeric = (
            pd.api.types.is_numeric_dtype(column_data)
            and not is_boolean
        )

        if is_numeric:
            infinite_mask = column_data.isin(
                [float("inf"), float("-inf")]
            )

            finite_data = (
                column_data
                .replace([float("inf"), float("-inf")], float("nan"))
                .dropna()
            )

            column_profile["statistics"] = {
                "non_finite_values": int(infinite_mask.sum()),
                "mean": (
                    None if finite_data.empty
                    else float(finite_data.mean())
                ),
                "median": (
                    None if finite_data.empty
                    else float(finite_data.median())
                ),
                "minimum": (
                    None if finite_data.empty
                    else float(finite_data.min())
                ),
                "maximum": (
                    None if finite_data.empty
                    else float(finite_data.max())
                ),
                "standard_deviation": (
                    None if finite_data.empty
                    else float(finite_data.std())
                ),
                "25th_percentile": (
                    None if finite_data.empty
                    else float(finite_data.quantile(0.25))
                ),
                "50th_percentile": (
                    None if finite_data.empty
                    else float(finite_data.quantile(0.50))
                ),
                "75th_percentile": (
                    None if finite_data.empty
                    else float(finite_data.quantile(0.75))
                ),
            }

        elif (
            pd.api.types.is_object_dtype(column_data)
            or isinstance(column_data.dtype, pd.CategoricalDtype)
            or pd.api.types.is_string_dtype(column_data)
            or is_boolean
        ):
            frequencies = column_data.value_counts(dropna=True)
            modes = column_data.mode(dropna=True)

            column_profile["statistics"] = {
                "mode": (
                    str(modes.iloc[0])
                    if not modes.empty
                    else None
                ),
                "category_frequencies": {
                    str(category): int(count)
                    for category, count in frequencies.items()
                },
                "distinct_categories": int(column_data.nunique()),
            }

        column_profiles.append(column_profile)

    return {
        "total_rows": int(len(dataframe)),
        "total_columns": int(len(dataframe.columns)),
        "duplicate_rows": int(dataframe.duplicated().sum()),
        "memory_usage_bytes": int(
            dataframe.memory_usage(deep=True).sum()
        ),
        "columns": column_profiles,
    }