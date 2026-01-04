import pandas as pd
from datetime import time

def evaluate_goal(row, goal):
    metric = goal["metric"]
    operator = goal["operator"]
    target = goal["target_value"]
    weight = goal["weight"]

    # CAPTURANDO VALOR DO DIA
    if metric == "gym":
        value = row["gym"]
        target = int(target)

    elif metric == "reading":
        value = row["reading_minutes"]
        target = int(target)

    elif metric == "wake_up":
        value = row["wake_up_time"]
        target = pd.to_datetime(target).time()

    else:
        return 0
    
    # AVALIAR CONDIÇÃO
    if operator == ">=":
        success = value >= target
    elif operator == "<=":
        success = value <= target
    elif operator == "==":
        success = value == target
    else:
        success = False
    
    return weight if success else 0

def calculate_daily_score(df: pd.DataFrame, goals_df: pd.DataFrame) -> pd.Series:
    scores = []

    for _, row in df.iterrows():
        day_score = 0

        for _, goal in goals_df.iterrows():
            if not goal["activate"]:
                continue

            day_score += evaluate_goal(row, goal)
            
        scores.append(day_score)

    return pd.Series(scores, index=df["date"])

# TESTE

def calculate_daily_score_with_details(df: pd.DataFrame, goals_df: pd.DataFrame):
    rows = []

    for _, row in df.iterrows():
        day_score = 0
        details = []

        for _, goal in goals_df.iterrows():
            if not goal["activate"]:
                continue

            metric = goal["metric"]
            weight = goal["weight"]

            earned = evaluate_goal(row, goal)

            status = "✅" if earned > 0 else "❌"
            details.append(f"{metric}: {status} ({earned}/{weight})")

            day_score += earned

        rows.append({
            "date": row["date"],
            "score": day_score,
            "details": "<br>".join(details)
        })

    return pd.DataFrame(rows)
