import streamlit as st

# A configuração da página fica APENAS aqui no app.py
st.set_page_config(
    page_title="Mídia Cluster Showcase — São Borja",
    page_icon="📊",
    layout="wide",
)

def pagina_inicial():
    st.title("📊 Mídia Cluster — Showcase de Consumo de Mídia")
    st.markdown(
        "Bem-vindo ao painel interativo baseado nos microdados da pesquisa **Consumo de Mídia 2026** "
        "em **São Borja (RS)**. Esse site não tem relação direta com MidiaCluster, mas é um projeto demonstrativo que utiliza os dados da pesquisa para criar experiências interativas de visualização e análise."
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🎯 Quiz: Qual é o seu perfil?")
        st.write(
            "Responda a 8 perguntas rápidas sobre seus hábitos de mídia, compare seu perfil com "
            "a população de São Borja e gere um **card pronto para postar nos Stories**."
        )
        if st.button("Ir para o Quiz", type="primary", use_container_width=True):
            st.switch_page(pg_quiz)

    with col2:
        st.subheader("🗺️ Mostra de Dados e Mapa")
        st.write(
            "Explore gráficos interativos de colunas e pizza, filtre por faixa etária e navegue "
            "pelo **mapa adaptativo dos bairros de São Borja**."
        )
        if st.button("Explorar Dados", use_container_width=True):
            st.switch_page(pg_mostra)

    st.divider()
    st.caption(
        "Projeto demonstrativo desenvolvido com Streamlit, Pandas e Plotly a partir dos microdados "
        "do levantamento Mídia Cluster (Unipampa São Borja)."
    )

# Registro das páginas
pg_home = st.Page(pagina_inicial, title="Início", icon="🏠", default=True)
pg_quiz = st.Page("Quiz/quiz.py", title="MidiaCluster Quiz", icon="🎯")
pg_mostra = st.Page("MostraDeDados/mostra.py", title="Mostra de Dados", icon="📊")

# Menu de navegação
navegacao = st.navigation({
    "Menu Principal": [pg_home],
    "Experiências": [pg_quiz, pg_mostra],
})
st.sidebar.link_button(
    "🌐 Acessar Mídia Cluster",
    "https://midiacluster.com.br",
    use_container_width=True,
)
navegacao.run()