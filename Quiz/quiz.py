import streamlit as st
import pandas as pd

st.set_page_config(page_title="MidiaCluster Quiz", page_icon=":bar_chart:", layout="wide")
st.title("MidiaCluster Quiz")
st.markdown(
    ":small[Este quiz é baseado em dados do Mídia Cluster, uma pesquisa de consumo de mídia "
    "realizada em São Borja. Ele não está relacionado diretamente à plataforma MidiaCluster]"
)

# Mapas de colunas binárias dos microdados (usados na análise estatística)
MAPA_REDE_SOCIAL = {
    "Facebook": ["digital_308"],
    "Instagram": ["digital_309"],
    "TikTok": ["digital_315"],
    "X/Twitter": ["digital_316"],
    "YouTube": ["digital_317"],
    "Outros": ["digital_310", "digital_311", "digital_312", "digital_313", "digital_314"],
}

MAPA_PARTE_DIA = {
    "Manhã": ["digital_321", "digital_322"],      # 6h às 8h e 8h às 12h
    "Tarde": ["digital_323", "digital_324"],      # 12h às 14h e 14h às 18h
    "Noite": ["digital_325", "digital_326"],      # 18h às 20h e 20h às 23h
    "Madrugada": ["digital_327"],                 # Depois das 23h
}

# 1. Carregamento e cache dos microdados (evita reler o CSV a cada clique)
@st.cache_data
def carregar_dados():
    df = pd.read_csv("Microdados_Consumo_de_Midia_2026 - Microdados.csv")

    # Normaliza a faixa etária do CSV (5 em 5 anos) para bater com as opções do Quiz
    mapa_idade = {
        "Entre 15 e 19 anos": "Menos de 18 anos",
        "Entre 20 e 24 anos": "18 a 24 anos",
        "Entre 25 e 29 anos": "25 a 34 anos",
        "Entre 30 e 34 anos": "25 a 34 anos",
        "Entre 35 e 39 anos": "35 a 44 anos",
        "Entre 40 e 44 anos": "35 a 44 anos",
        "Entre 45 e 49 anos": "45 a 54 anos",
        "Entre 50 e 54 anos": "45 a 54 anos",
        "Entre 55 e 59 anos": "55 a 64 anos",
        "Entre 60 e 64 anos": "55 a 64 anos",
        "Entre 65 e 69 anos": "65 anos ou mais",
        "Com 70 anos ou mais": "65 anos ou mais",
    }
    df["faixa_etaria_quiz"] = df["faixa_etaria"].map(mapa_idade)

    # Normaliza a frequência de rádio (coluna radio_051)
    mapa_radio = {
        "7 dias por semana/todos os dias": "Todos os dias",
        "6 dias por semana": "Alguns dias da semana",
        "5 dias por semana": "Alguns dias da semana",
        "4 dias por semana": "Alguns dias da semana",
        "3 dias por semana": "Alguns dias da semana",
        "2 dias por semana": "Alguns dias da semana",
        "1 dia por semana ou menos": "Raramente",
        "Nunca/não ouve rádio": "Nunca",
    }
    df["radio_quiz"] = df["radio_051"].map(mapa_radio)

    # Normaliza a frequência de jornal (coluna jornal_076)
    mapa_jornal = {
        "7 dias por semana/todos os dias": "Todos os dias",
        "6 dias por semana": "Alguns dias da semana",
        "5 dias por semana": "Alguns dias da semana",
        "4 dias por semana": "Alguns dias da semana",
        "3 dias por semana": "Alguns dias da semana",
        "2 dias por semana": "Alguns dias da semana",
        "1 dia por semana ou menos": "Raramente",
        "Nunca/não lê jornal": "Nunca",
    }
    df["jornal_quiz"] = df["jornal_076"].map(mapa_jornal)

    # Normaliza o nome do bairro (extrai o nome principal antes dos parênteses)
    def limpar_bairro(texto):
        if pd.isna(texto):
            return ""
        base = texto.split("(")[0].strip()
        base = base.replace("Bairro ", "").replace("Florencio", "Florêncio")
        return base

    df["bairro_quiz"] = df["bairro_residencia"].apply(limpar_bairro)
    return df

df = carregar_dados()

# Perguntas do quiz
perguntas = [
    {
        "id": "faixa_etaria",
        "pergunta": "Qual é a sua faixa etária?",
        "opcoes": [
            "Menos de 18 anos", "18 a 24 anos", "25 a 34 anos",
            "35 a 44 anos", "45 a 54 anos", "55 a 64 anos", "65 anos ou mais"
        ],
    },
    {
        "id": "bairro",
        "pergunta": "Em qual bairro você mora?",
        "opcoes": [
            "Passo", "Centro", "Tiro", "Várzea", "Itacherê", "Bettin",
            "Paraboi", "Pirahy", "Maria do Carmo", "Dr. Florêncio Aquino Guimarães"
        ],
    },
    {
        "id": "noticia_local",
        "pergunta": "Por onde você fica sabendo das notícias de São Borja hoje em dia?",
        "opcoes": ["Jornal (Físico)", "TV", "Rádio", "Internet (Navegador)", "Redes sociais", "Outros"],
    },
    {
        "id": "frequencia_radio",
        "pergunta": "Com que frequência você ouve rádio (AM/FM ou online)?",
        "opcoes": ["Todos os dias", "Alguns dias da semana", "Raramente", "Nunca"],
    },
    {
        "id": "frequencia_jornal",
        "pergunta": "Com que frequência você lê jornal?",
        "opcoes": ["Todos os dias", "Alguns dias da semana", "Raramente", "Nunca"],
    },
    {
        "id": "rede_social",
        "pergunta": "Qual rede social você mais utiliza para se informar sobre São Borja?",
        "opcoes": ["Facebook", "Instagram", "X/Twitter", "TikTok", "YouTube", "Outros"],
    },
    {
        "id": "parte_dia",
        "pergunta": "Em qual parte do dia passa mais tempo conectado?",
        "opcoes": ["Manhã", "Tarde", "Noite", "Madrugada"],
    },
    {
        "id": "compra_decisao",
        "pergunta": "Quando decide comprar algo em São Borja, o que mais influencia sua decisão?",
        "opcoes": [
            "Promoções/Preço visto nas redes sociais",
            "Recomendações de amigos/familiares",
            "Propaganda Rádio/TV",
            "Passar na frente da loja",
            "Outros",
        ],
    },
]

# 2. Função de Análise Estatística com Pandas
def calcular_estatisticas(df, respostas):
    total_geral = len(df)
    resultados = {}

    # A) Percentual da Faixa Etária na amostra de São Borja
    qtd_idade = (df["faixa_etaria_quiz"] == respostas["faixa_etaria"]).sum()
    resultados["pct_idade"] = round((qtd_idade / total_geral) * 100, 1)

    # B) Percentual do Bairro na amostra
    qtd_bairro = (df["bairro_quiz"] == respostas["bairro"]).sum()
    resultados["pct_bairro"] = round((qtd_bairro / total_geral) * 100, 1)

    # C) Percentual geral do hábito de Rádio
    qtd_radio = (df["radio_quiz"] == respostas["frequencia_radio"]).sum()
    resultados["pct_radio_geral"] = round((qtd_radio / total_geral) * 100, 1)

    # D) Cruzamento: Hábito de Rádio DENTRO da mesma faixa etária do usuário
    df_mesma_idade = df[df["faixa_etaria_quiz"] == respostas["faixa_etaria"]]
    if len(df_mesma_idade) > 0:
        qtd_radio_idade = (df_mesma_idade["radio_quiz"] == respostas["frequencia_radio"]).sum()
        resultados["pct_radio_idade"] = round((qtd_radio_idade / len(df_mesma_idade)) * 100, 1)
    else:
        resultados["pct_radio_idade"] = 0.0

    # E) Percentual geral do hábito de Jornal
    qtd_jornal = (df["jornal_quiz"] == respostas["frequencia_jornal"]).sum()
    resultados["pct_jornal_geral"] = round((qtd_jornal / total_geral) * 100, 1)

    # F) Cruzamento: Hábito de Jornal DENTRO do bairro do usuário
    df_bairro = df[df["bairro_quiz"] == respostas["bairro"]]
    if len(df_bairro) > 0:
        qtd_jornal_bairro = (df_bairro["jornal_quiz"] == respostas["frequencia_jornal"]).sum()
        resultados["pct_jornal_bairro"] = round((qtd_jornal_bairro / len(df_bairro)) * 100, 1)
    else:
        resultados["pct_jornal_bairro"] = 0.0

    # G) Percentual que usa a mesma rede social que o usuário (CORRIGIDO)
    colunas_rede = MAPA_REDE_SOCIAL.get(respostas["rede_social"], [])
    if colunas_rede:
        qtd_rede = df[colunas_rede].eq(1).any(axis=1).sum()
        resultados["pct_rede_social"] = round((qtd_rede / total_geral) * 100, 1)
    else:
        resultados["pct_rede_social"] = 0.0

    # H) Percentual que acessa redes sociais no mesmo turno escolhido pelo usuário
    colunas_turno = MAPA_PARTE_DIA.get(respostas["parte_dia"], [])
    if colunas_turno:
        qtd_turno = df[colunas_turno].eq(1).any(axis=1).sum()
        resultados["pct_parte_dia"] = round((qtd_turno / total_geral) * 100, 1)
    else:
        resultados["pct_parte_dia"] = 0.0

    # I) Acesso diário à internet (digital_265)
    qtd_internet_diaria = (df["digital_265"] == "Diariamente").sum()
    resultados["pct_internet_diaria"] = round((qtd_internet_diaria / total_geral) * 100, 1)

    return resultados

# 3. Controle de Estado do Quiz
if "step" not in st.session_state:
    st.session_state.step = 0
if "opcoes" not in st.session_state:
    st.session_state.opcoes = {}

def select_answer(question_id, chosen_option):
    st.session_state.opcoes[question_id] = chosen_option
    st.session_state.step += 1

def previous_step():
    if st.session_state.step > 0:
        st.session_state.step -= 1

def restart_quiz():
    st.session_state.step = 0
    st.session_state.opcoes = {}

# 4. Exibição do Quiz ou Tela de Resultados
total_q = len(perguntas)
current_step = st.session_state.step

if current_step < total_q:
    st.progress(current_step / total_q, text=f"Pergunta {current_step + 1} de {total_q}")
    q_data = perguntas[current_step]
    st.subheader(q_data["pergunta"])

    for opcao in q_data["opcoes"]:
        st.button(
            opcao,
            key=f"{q_data['id']}_{opcao}",
            use_container_width=True,
            on_click=select_answer,
            args=(q_data["id"], opcao),
        )

    if current_step > 0:
        st.button("← Voltar para a pergunta anterior", on_click=previous_step)
else:
    st.balloons()
    st.title("Seu Perfil em São Borja!")

    respostas = st.session_state.opcoes
    stats = calcular_estatisticas(df, respostas)

    # Cards com os percentuais calculados
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric(
        label=f"Moradores no bairro {respostas['bairro']}",
        value=f"{stats['pct_bairro']}%",
        help="Proporção de entrevistados deste bairro na amostra do Mídia Cluster.",
    )
    col2.metric(
        label=f"Sua faixa ({respostas['faixa_etaria']})",
        value=f"{stats['pct_idade']}%",
        help="Representatividade da sua faixa etária na pesquisa.",
    )
    col3.metric(
        label=f"Ouvem rádio: '{respostas['frequencia_radio']}'",
        value=f"{stats['pct_radio_geral']}%",
        delta=f"{stats['pct_radio_idade']}% na sua idade",
        help="Comparação entre toda a cidade e apenas pessoas da sua faixa etária.",
    )
    col4.metric(
        label=f"Leem jornal: '{respostas['frequencia_jornal']}'",
        value=f"{stats['pct_jornal_geral']}%",
        delta=f"{stats['pct_jornal_bairro']}% no seu bairro",
        help="Comparação entre toda a cidade e apenas pessoas do seu bairro.",
    )
    col5.metric(
        label=f"Também usam {respostas['rede_social']}",
        value=f"{stats['pct_rede_social']}%",
        help="Percentual de entrevistados que utilizam a mesma rede social que você.",
    )

    st.divider()
    st.subheader("O que os dados do Mídia Cluster dizem sobre você:")
    st.markdown(f"""
    * **No seu bairro ({respostas['bairro']}):** você faz parte dos **{stats['pct_bairro']}%** dos entrevistados são-borjenses que residem nessa região.
    * **Na sua geração ({respostas['faixa_etaria']}):** **{stats['pct_idade']}%** da amostra está na mesma faixa etária que você.
    * **Relação com o Rádio:** na cidade como um todo, **{stats['pct_radio_geral']}%** responderam *"{respostas['frequencia_radio']}"*. Quando olhamos **apenas para a sua faixa etária**, esse número muda para **{stats['pct_radio_idade']}%**!
    * **Relação com o Jornal:** na cidade como um todo, **{stats['pct_jornal_geral']}%** responderam *"{respostas['frequencia_jornal']}"*. Quando olhamos **apenas para o bairro onde reside**, esse número muda para **{stats['pct_jornal_bairro']}%**!
    * **Nas redes sociais:** **{stats['pct_rede_social']}%** dos entrevistados também usam **{respostas['rede_social']}**, e **{stats['pct_parte_dia']}%** costumam acessar mídias sociais no turno da **{respostas['parte_dia'].lower()}**.
    * **Curiosidade digital:** segundo o levantamento, **{stats['pct_internet_diaria']}%** da população acessa a internet todos os dias.
    """)

    with st.expander("Ver resumo das suas respostas"):
        st.json(respostas)

    st.button("Refazer Quiz", on_click=restart_quiz)

    # =======================================
    # Geração do Card para Instagram Stories
    # =======================================
    try:
        from gerar_card import gerar_card_stories

        card_buffer = gerar_card_stories(respostas, stats)

        st.divider()
        st.subheader("Compartilhe nos seus Stories!")

        col_img, col_acao = st.columns([1, 2])

        with col_img:
            st.image(card_buffer, caption="Prévia do seu card (9:16)", width=280)

        with col_acao:
            st.write("Baixe a imagem pronta no formato do Instagram Stories e marque o **@midiacluster**!")
            st.download_button(
                label="Baixar Card para Stories (PNG)",
                data=card_buffer,
                file_name=f"meu_perfil_midiacluster_{respostas['bairro'].lower().replace(' ', '_')}.png",
                mime="image/png",
                type="primary",
                use_container_width=True,
            )
    except ImportError as e:
        st.info(
            "Para ativar a geração do card de Stories, crie o arquivo `gerar_card.py` na mesma pasta "
            f"e instale o Pillow (`pip install pillow`). Detalhe: {e}"
        )