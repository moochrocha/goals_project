import calplot
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
import plotly.graph_objects as go
import streamlit as st
from datetime import date
from services.metrics import calculate_metrics
from services.calendar_plots import prepare_calendar_series
from services.storage import (
    init_database, 
    get_all_goals,
    save_daily_goal,
    reset_database,
    get_all_goals_config,
    save_goal,
    update_goal,
    delete_goal
)
from services.plotly_calendar import (
    prepare_score_calendar_df,
    plot_score_calendar
)

init_database()

st.title("🎯 Metas 2026")

# FORMULÁRIO DIÁRIO
with st.form("daily_form"):
    selected_date = st.date_input("🗓️ Data", value=date.today())
    wake_up_time = st.time_input("⏱️ Que horas levantou ?")
    gym = st.checkbox("🏋️‍♂️ Fui à academia")
    reading_minutes = st.number_input(
        "📖 Tempo de leitura",
        min_value=0,
        max_value=180,
        step=5
    )

    daily_submitted = st.form_submit_button("Salvar registro")
    
    

# CRIAR META
st.subheader("🎯 Configuração de metas")

# FORMULÁRIO DE CRIAÇÃO
with st.expander("⚙️ Gerenciar metas e registros", expanded=False):
    
    # ==================
    # ➕ CRIAR META
    # ==================

    with st.expander("➕ Criar nova meta", expanded=False):
        with st.form("create_goal_form"):
            metric = st.selectbox(
                "Métrica",
                ["gym", "reading", "wake_up"]
            )

            operator = st.selectbox(
                "Operator",
                ["<=", ">=", "=="]
            )

            if metric == "wake_up":
                target_value = st.time_input("Valor alvo")
            else:
                target_value = st.number_input("Valor_alvo", min_value=0)

            weight = st.number_input(
                "Peso",
                min_value=1,
                max_value=5,
                value=1
            )

            active = st.checkbox("Meta ativa", value=True)

            goal_submitted = st.form_submit_button("Salvar meta")

        if goal_submitted:
            save_goal(
                metric=metric,
                operator=operator,
                target_value=str(target_value),
                weight=weight,
                activate=active
            )
            st.success("Meta criada com sucesso! ✅")
            st.rerun()

    if daily_submitted:
        save_daily_goal(
            date=str(selected_date),
            wake_up_time=str(wake_up_time),
            gym=int(gym),
            reading_minutes=reading_minutes
        )
        st.success("Registro salvo com sucesso! ✅")
        
    # ===========================
    # 📝 LISTAR E EDITAR METAS
    # ===========================
    with st.expander("📝 Ver / Editar metas", expanded=False):
        goals_df = get_all_goals_config()
        max_score = goals_df[goals_df["activate"] == 1]["weight"].sum()

        if goals_df.empty:
            st.info("Nenhuma meta cadastrada ainda.")
        else:
            for _, goal in goals_df.iterrows():
                with st.expander(f"🎯 {goal['metric']} ({goal['operator']}) ({goal['target_value']})"):
                    new_target = (
                        st.time_input(
                            "Novo valor",
                            value=pd.to_datetime(goal["target_value"]).time(),
                            key=f"time_{goal['id']}"
                        )
                        if goal["metric"] == "wake_up"
                        else st.number_input(
                            "Novo valor",
                            value= int(goal["target_value"]),
                            key=f"num_{goal['id']}"
                        )
                    )

                    new_weight = st.number_input(
                        "Peso",
                        min_value=1,
                        max_value=5,
                        value= goal["weight"],
                        key=f"weight_{goal['id']}"
                    )

                    active = st.checkbox(
                        "Ativa",
                        value=bool(goal["activate"]),
                        key=f"activate_{goal['id']}"
                    )

                    if st.button("🔄️ Atualizar meta", key=f"btn_{goal['id']}"):
                        update_goal(
                            goal_id=goal["id"],
                            target_value=str(new_target),
                            weight=new_weight,
                            activate=active
                        )
                        st.success("Meta atualizada!")
                        st.rerun()

                    if st.button("❌ Excluir meta", key=f"delete_{goal['id']}"):
                        delete_goal(goal["id"])
                        st.warning("Meta excluída!")
                        st.rerun()
    # ====================
    # 📝 REGISTROS SALVOS
    # ====================
    with st.expander("📊 Registros Salvos", expanded=False):

        df = get_all_goals()

        if df.empty:
            st.info("Nenhum registro ainda!")
        else:
            st.dataframe(df, use_container_width=True)

        # RESETAR TABELA
        if st.button("🧹 Limpar todos os registros"):
            reset_database()
            st.success("Tabela restaurada com sucesso!")

# VISUALIZAR METRICAS
st.subheader("📈 Métricas de desempenho")

metrics = calculate_metrics(df)

col1, col2, col3, col4 = st.columns(4)

col1.metric("🏋️‍♂️ Academia (%)", f"{metrics['gym_success']}%")
col2.metric("📖 Tempo de leitura > 30m (%)", f"{metrics['reading_success']}%")
col3.metric("⏱️ Levantar até 5h (%)", f"{metrics['wake_up_success']}%")
col4.metric("📖 Média de leitura (min)", metrics['reading_avg'])

# GRÁFICO HEATMAP (ESTILO GITHUB)
with st.expander("📊 Atividade diárias", expanded=True):

    if not df.empty:
        plt.style.use("dark_background")

        tab_gym, tab_reading, tab_wakeup = st.tabs(
            ["🏋️‍♂️ Academia", "📖 Tempo de leitura ≥ 30 minutos", "⏱️ Acordar até 5h"]
        )

        # ACADEMIA
        with tab_gym:
            st.markdown("### 🏋️‍♂️ Academia")
            series_gym = prepare_calendar_series(df, "gym")

            fig, ax = calplot.calplot(
                series_gym,
                cmap="RdYlGn",
                fillcolor="#161b22",
                linewidth=0.1,
                linecolor="#0D1117",
                figsize=(14, 3),
                colorbar=False,
                vmin=0,
                vmax=1
            )
            for axis in ax:
                axis.set_ylabel("")
                axis.set_facecolor("#0d1117")

            fig.patch.set_facecolor("#0d1117")
            
            for axis in ax:
                axis.tick_params(colors="#8b949e", labelsize=8)

            st.pyplot(fig)

        # LEITURA
        with tab_reading:
            st.markdown("### 📖 Tempo de leitura ≥ 30 minutos")
            series_reading = prepare_calendar_series(df, "reading")
            
            fig, ax = calplot.calplot(
                series_reading,
                cmap="RdYlGn",
                fillcolor="#161b22",
                linewidth=0.1,
                linecolor="#0D1117",
                figsize=(14, 3),
                colorbar=False,
                vmin=0,
                vmax=1
            )
            for axis in ax:
                axis.set_ylabel("")
                axis.set_facecolor("#0d1117")

            fig.patch.set_facecolor("#0d1117")

            for axis in ax:
                axis.tick_params(colors="#8b949e", labelsize=8)
            st.pyplot(fig)

        with tab_wakeup:
            st.markdown("### ⏱️ Acordar até 5h")

            series_wakeup = prepare_calendar_series(df, "wake_up")

            fig, ax = calplot.calplot(
                series_wakeup,
                cmap="RdYlGn",
                fillcolor="#161b22",
                linewidth=0.1,
                linecolor="#0D1117",
                figsize=(14,3),
                colorbar=False,
                vmin=0,
                vmax=1
            )

            for axis in ax:
                axis.set_ylabel("")
                axis.set_facecolor("#0d1117")
                axis.tick_params(colors="#8b949e", labelsize=8)
            
            fig.patch.set_facecolor("#0d1117")

            st.pyplot(fig)
    else:
        st.info("Ainda não há dados suficientes para gerar os gráficos")

# SCORE GLOBAL
st.subheader("⭐ Score diário")

if not df.empty:
    series_score = prepare_calendar_series(df, "score")

    series_score = series_score.dropna()

    plt.style.use("dark_background")

    fig, ax = calplot.calplot(
        series_score,
        cmap="RdYlGn",
        fillcolor="#161b22",
        linewidth=0.1,
        linecolor="#0d1117",
        figsize=(14,3),
        colorbar=True,
        vmin=0,
        vmax=max_score
    )
    for axis in ax:
        axis.set_ylabel("")
        axis.set_facecolor("#0d1117")
        axis.tick_params(colors="#8b949e", labelsize=8)

    fig.patch.set_facecolor("#0d1117")

    # AJUSTANDO VALORES COLOBAR
    cbar = fig.axes[-1]

    ticks = list(range(0, max_score + 1))
    cbar.set_yticks(ticks)
    cbar.set_yticklabels([str(t) for t in ticks])

    st.pyplot(fig)

else:
    st.info("Adicione registros para visualizar o score")


#TESTE
from services.goals_engine import calculate_daily_score_with_details
from services.plotly_calendar import plot_score_calendar_test

if not df.empty:
    goals_df = get_all_goals_config()
    score_df = calculate_daily_score_with_details(df, goals_df)

    fig = plot_score_calendar_test(score_df, max_score)
    st.plotly_chart(fig, use_container_width=True)
