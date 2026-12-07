import pandas as pd
from sklearn.ensemble import RandomForestRegressor

def forecast_monthly(frame: pd.DataFrame, horizon: int = 6) -> pd.DataFrame:
    required = {"month", "spending_amount"}
    if not required.issubset(frame.columns):
        return pd.DataFrame()
    df = frame.copy()
    df["month"] = pd.to_datetime(df["month"], errors="coerce")
    df["spending_amount"] = pd.to_numeric(df["spending_amount"], errors="coerce")
    df = df.dropna(subset=["month", "spending_amount"])
    monthly = df.groupby("month", as_index=False)["spending_amount"].sum().sort_values("month")
    if len(monthly) < 18:
        return pd.DataFrame()
    monthly["t"] = range(len(monthly))
    monthly["month_num"] = monthly["month"].dt.month
    X = monthly[["t", "month_num"]]
    y = monthly["spending_amount"]
    model = RandomForestRegressor(n_estimators=300, random_state=42, min_samples_leaf=2)
    model.fit(X, y)
    future_dates = pd.date_range(monthly["month"].max() + pd.offsets.MonthBegin(1), periods=horizon, freq="MS")
    future = pd.DataFrame({"month": future_dates})
    future["t"] = range(len(monthly), len(monthly) + horizon)
    future["month_num"] = future["month"].dt.month
    pred = model.predict(future[["t", "month_num"]])
    actual = monthly[["month", "spending_amount"]].copy()
    actual["kind"] = "실제"
    forecast = pd.DataFrame({"month": future_dates, "spending_amount": pred, "kind": "예측"})
    return pd.concat([actual, forecast], ignore_index=True)
