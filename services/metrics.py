import pandas as pd
from datetime import datetime, time

def calculate_metrics(df: pd.DataFrame) -> dict:
    if df.empty:
        return {
            "total_days":0,
            "gym_success":0,
            "reading_success":0,
            "wake_up_success":0,
            "reading_avg":0
        }
    
    # CONVERTER TIPOS
    df["date"] = pd.to_datetime(df["date"])
    df["wake_up_time"] = pd.to_datetime(df["wake_up_time"]).dt.time

    # REGRAS
    wake_up_goal = time(5, 0)

    df["wake_up_ok"] = df["wake_up_time"] <= wake_up_goal
    df["gym_ok"] = df["gym"] == 1
    df["reading_ok"] = df["reading_minutes"] >= 30

    total_days = len(df)

    return {
        "total_days": total_days,
        "gym_success": round(df["gym_ok"].mean() * 100, 1),
        "reading_success": round(df["reading_ok"].mean() * 100, 1),
        "wake_up_success": round(df["wake_up_ok"].mean() * 100, 1),
        "reading_avg": round(df["reading_minutes"].mean(), 1)
    }