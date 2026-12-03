import streamlit as st

st.set_page_config(page_title="MidiaCluster Showcase", page_icon=":bar_chart:", layout="wide")
st.title("MidiaCluster Showcase")
st.markdown("Esta página é uma demonstração de como os dados do Mídia Cluster podem ser visualizados e explorados. Ela não está relacionada diretamente à plataforma MidiaCluster.")

dados = st.Page("MostraDeDados/mostra.py")
quiz = st.Page("Quiz/quiz.py")

st.markdown("## Visualização de Dados")
st.page_link(dados, label="Clique aqui para visualizar os dados do Mídia Cluster.")

st.markdown("## Quiz Interativo")
st.page_link(quiz, label="Clique aqui para participar do quiz baseado nos dados do Mídia Cluster.")
