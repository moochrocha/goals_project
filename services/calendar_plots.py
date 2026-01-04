import calplot
from datetime import time
import matplotlib.pyplot as plt
import pandas as pd
from services.goals_engine import calculate_daily_score
from services.storage import get_all_goals_config


def prepare_calendar_series(df: pd.DataFrame, metric:str) -> pd.Series:
    """
    metric:
    - 'gym'
    - 'reading'
    - 'wake_up'
    - 'score'
    """

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df.set_index("date", inplace=True)

    # Converter wake_up_time
    def to_time(value):
        if isinstance(value, time):
            return value
        return pd.to_datetime(value).time()
    
    df["wake_up_time"] = df["wake_up_time"].apply(to_time)

    # METAS
    wake_up_goal = time(5, 0)

    if metric == "gym":
        values = df["gym"]

    elif metric == "reading":
        values = (df["reading_minutes"] >= 30).astype(int)

    elif metric == "wake_up":
        values = (df["wake_up_time"] <= wake_up_goal).astype(int)

    elif metric == "score":
        goals_df = get_all_goals_config()

        if goals_df.empty:
            values = pd.Series(0, index=df.index)
        else:
            score_series = calculate_daily_score(df.reset_index(), goals_df)
            values = pd.Series(score_series.values, index=df.index)
    
    return values