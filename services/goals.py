import pandas as pd
from datetime import time
from typing import Dict

def parse_time(value):
    if isinstance(value, time):
        return value
    return pd.to_datetime(value).time()


def evaluate_condition(value, operator, target):
    """
    Avalia dinamicamente a condição da meta
    """ 
    if operator == ">=":
        return value >= target
    elif operator == "<=":
        return value <= target
    elif operator == "==":
        return value == target
    else:
        raise ValueError(f"Operador inválido: {operator}")
    

def evaluate_goals(df: pd.DataFrame, goals_df: pd.DataFrame) -> pd.DataFrame:
    """
    Retorna um DataFrame com:
    - colunas de sucesso por meta
    - score diário dinâmico
    """

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])

    # Garantir tipos
    df["wake_up_time"] = df["wake_up_time"].apply(parse_time)

    score_columns = []

    for _, goal in goals_df.iterrows():
        metric = goal["metric"]
        operator = goal["operator"]
        target_raw = goal["target_value"]
        weight = goal["weight"]

        # Converter target
        if metric == "wake_up":
            target = parse_time(target_raw)
            values = df["wake_up_time"]
        elif metric == "reading":
            target = int(target_raw)
            values = df["reading_minutes"]
        elif metric == "gym":
            target = int(target_raw)
            values = df["gym"]
        else:
            continue

        col_name = f"{metric}_ok"

        df[col_name] = values.apply(
            lambda x: evaluate_condition(x, operator, target)
        )

        #PESO
        df[col_name] = df[col_name].astype(int) * weight
        score_columns.append(col_name)
    
    # Score diário (soma das metas)
    df["score"] = df[score_columns].sum(axis=1)

    return df