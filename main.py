import streamlit as st

st.set_page_config(page_title="MidiaCluster Quiz", page_icon=":bar_chart:", layout="wide")
st.title("MidiaCluster Quiz")


# Perguntas do quiz
perguntas = [{"id": "faixa_etaria",
              "pergunta": "Qual é a sua faixa etária?",
                  "opcoes": ["Menos de 18 anos", "18 a 24 anos", "25 a 34 anos", "35 a 44 anos", "45 a 54 anos", "55 a 64 anos", "65 anos ou mais"]},
             {"id": "bairro",
              "pergunta": "Em qual bairro você mora?",
                  "opcoes": ["Passo", "Centro", "Tiro", "Várzea", "Itacherê", "Bettin", "Paraboi", "Pirahy", "Maria do Carmo", "Dr. Florêncio Aquino Guimarães"]},
             {"id": "noticia_local",
              "pergunta": "Por onde você fica sabendo das notícias de São Borja hoje em dia?", 
                  "opcoes": ["Jornal (Físico)", "TV", "Rádio", "Internet (Navegador)", "Redes sociais", "Outros"]},
             {"id": "frequencia_radio",
              "pergunta": "Com que frequência você ouve rádio (AM/FM ou online)?",
                  "opcoes": ["Todos os dias", "Alguns dias da semana", "Raramente", "Nunca"]},
             {"id": "rede_social",
              "pergunta": "Qual rede social você mais utiliza para se informar sobre São Borja?",
                  "opcoes": ["Facebook", "Instagram", "Twitter", "TikTok", "Youtube", "Outros"]},
             {"id": "parte_dia",
              "pergunta": "Em qual parte do dia passa mais tempo conectado?",
                  "opcoes": ["Manhã", "Tarde", "Noite", "Madrugada"]},
            {"id": "compra_decisao",
              "pergunta": "Quando decide comprar algo em São Borja, o que mais influencia sua decisão?",
                  "opcoes": ["Promoções/Preço visto nas redes sociais", "Recomendações de amigos/familiares", "Propaganda Rádio/TV", "Passar na frente da loja", "Outros"]},
            {"id": "compras",
              "pergunta": "Onde você faz maior parte das suas compras em São Borja? (Exceto mercados e farmácias)",
              "opcoes": ["Lojas físicas", "Lojas online", "Redes sociais", "Outros"]}]
        
# 2. Initialize Session State
if "step" not in st.session_state:
    st.session_state.step = 0
if "opcoes" not in st.session_state:
    st.session_state.opcoes = {}

# 3. Callback function when an option is clicked
def select_answer(question_id, chosen_option):
    st.session_state.opcoes[question_id] = chosen_option
    st.session_state.step += 1

def restart_quiz():
    st.session_state.step = 0
    st.session_state.opcoes = {}

# 4. Display current question or final results
total_q = len(perguntas)
current_step = st.session_state.step

if current_step < total_q:
    # Progress bar
    st.progress(current_step / total_q, text=f"Pergunta {current_step + 1} de {total_q}")
    
    q_data = perguntas[current_step]
    st.subheader(q_data["pergunta"])
    
    # Render each choice as a full-width button
    for option in q_data["opcoes"]:
        st.button(
            option,
            key=f"{q_data['id']}_{option}",
            use_container_width=True,
            on_click=select_answer,
            args=(q_data["id"], option)
        )
else:
    st.balloons()
    st.title("Seu Perfil em São Borja!")
    st.write("Aqui estão suas respostas (prontas para cruzar com os dados do Mídia Cluster):")
    st.json(st.session_state.answers)
    
    st.button("Refazer Quiz", on_click=restart_quiz)