import pandas as pd
from datetime import time
import plotly.graph_objects as go

def prepare_score_calendar_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["date"] = pd.to_datetime(df["date"])

    # Converter wake_up_time
    def to_time(value):
        if isinstance(value, time):
            return value
        return pd.to_datetime(value).time()
    
    df["wake_up_time"] = df["wake_up_time"].apply(to_time)


    wake_up_goal = time(5, 0)

    df["gym_ok"] = df["gym"] == 1
    df["reading_ok"] = df["reading_minutes"] >= 30
    df["wake_up_ok"] = df["wake_up_time"] <= wake_up_goal

    df["score"] = (
        df["gym_ok"].astype(int)
        + df["reading_ok"].astype(int)
        + df["wake_up_ok"].astype(int)
    )

    df["week"] = df["date"].dt.isocalendar().week.astype(int)
    df["weekday"] = df["date"].dt.weekday

    return df

def build_calendar_matrix(df: pd.DataFrame):
    weeks = sorted(df["week"].unique())
    days = list(range(7))

    week_index = {week: i for i, week in enumerate(weeks)}

    z = [[0 for _ in weeks] for _ in days]
    hover = [[None for _ in weeks] for _ in days]

    for _, row in df.iterrows():
        col = week_index[row["week"]]
        day = row["weekday"]

        z[day][col] = row["score"]
        hover[day][col] = row

    return weeks, days, z, hover


def plot_score_calendar(df: pd.DataFrame):
    weeks, days, z, hover = build_calendar_matrix(df)

    hover_text = []
    for day_row in hover:
        row = []
        for cell in day_row:
            if cell is None:
                row.append("Sem registro")
            else:
                row.append(
                    "<b>{customdata[0]}</b><br>"
                    "🏋️‍♂️ Academia: %{customdata[1]}<br>"
                    "📖 Leitura: %{customdata[2]}<br>"
                    "⏱️ Acordou cedo: %{customdata[3]}<br>"
                    "<b>⭐ Score: %{z}/3</b><br>"
                    "<extra></extra>"
                )
        hover_text.append(row)

    fig = go.Figure(go.Heatmap(
        x=list(range(len(weeks))),
        y=days,
        z=z,
        text=hover_text,
        hoverinfo="text",
        colorscale="YlGn",
        zmin=0,
        zmax=3,
        colorbar=dict(
            tickmode="array",
            tickvals=[0,1,2,3],
            title="Score"
        )
    ))

    fig.update_layout(
        height=260,
        margin=dict(l=10, r=10, t=30, b=10),
        plot_bgcolor="#0d1117",
        paper_bgcolor="#0d1117",
        font=dict(color="#c9d1d9"),
        yaxis=dict(
            tickmode="array",
            tickvals=list(range(7)),
            ticktext=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            autorange="reversed"
        ),
        xaxis=dict(showgrid=False),
    )
    
    fig.update_xaxes(
            tickmode="array",
            tickvals=list(range(len(weeks))),
            ticktext=[str(w) for w in weeks],
            showgrid=False
        )

    return fig


import plotly.graph_objects as go

def plot_score_calendar_test(df, max_score):
    fig = go.Figure(
        go.Heatmap(
            x=df["date"],
            y=[1] * len(df),
            z=df["score"],
            text=df["details"],
            hovertemplate=
                "<b>%{x}</b><br><br>" +
                "%{text}<br><br>" +
                "<b>Score:</b> %{z} / " + str(max_score) +
                "<extra></extra>",
            colorscale="RdYlGn",
            zmin=0,
            zmax=max_score
        )
    )

    fig.update_layout(
        height=180,
        yaxis_visible=False,
        xaxis_title="",
        margin=dict(l=20, r=20, t=30, b=20),
    )

    return fig
