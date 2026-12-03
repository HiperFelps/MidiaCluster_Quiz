from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.title("📊 Mostra de Dados — Consumo de Mídia em São Borja")
st.markdown(
    "Explore os hábitos de mídia da população são-borjense. Use os filtros na barra lateral "
    "para segmentar os gráficos ou selecione um indicador para atualizar o **mapa adaptativo**."
)

# Caminho seguro para o CSV na pasta raiz do projeto
RAIZ = Path(__file__).resolve().parent.parent
CAMINHO_CSV = RAIZ / "Microdados_Consumo_de_Midia_2026 - Microdados.csv"

# Coordenadas aproximadas dos bairros de São Borja (RS) para o mapa adaptativo
COORDENADAS_BAIRROS = {
    "Centro": (-28.657078, -56.004185),
    "Passo": (-28.627827, -56.027931),
    "Tiro": (-28.650595, -55.995105),
    "Várzea": (-28.640926, -56.018160),
    "Itacherê": (-28.638233, -56.010044),
    "Bettin": (-28.667513, -55.996209),
    "Paraboi": (-28.671109, -56.005139),
    "Pirahy": (-28.661281, -55.993794),
    "Maria do Carmo": (-28.659027, -56.014507),
    "Dr. Florêncio Aquino Guimarães": (-28.667469, -56.012165),
}

MAPA_REDES = {
    "Facebook": "digital_308",
    "Instagram": "digital_309",
    "TikTok": "digital_315",
    "X/Twitter": "digital_316",
    "YouTube": "digital_317",
}

MAPA_TURNOS = {
    "Manhã": ["digital_321", "digital_322"],
    "Tarde": ["digital_323", "digital_324"],
    "Noite": ["digital_325", "digital_326"],
    "Madrugada": ["digital_327"],
}

@st.cache_data
def carregar_dados_mostra():
    df = pd.read_csv(CAMINHO_CSV)

    def limpar_bairro(texto):
        if pd.isna(texto):
            return "Não informado"
        base = str(texto).split("(")[0].strip()
        return base.replace("Bairro ", "").replace("Florencio", "Florêncio")

    df["bairro_limpo"] = df["bairro_residencia"].apply(limpar_bairro)

    mapa_radio = {
        "7 dias por semana/todos os dias": "Todos os dias",
        "6 dias por semana": "Alguns dias",
        "5 dias por semana": "Alguns dias",
        "4 dias por semana": "Alguns dias",
        "3 dias por semana": "Alguns dias",
        "2 dias por semana": "Alguns dias",
        "1 dia por semana ou menos": "Raramente",
        "Nunca/não ouve rádio": "Nunca",
    }
    df["radio_cat"] = df["radio_051"].map(mapa_radio).fillna("Não informado")

    mapa_jornal = {
        "7 dias por semana/todos os dias": "Todos os dias",
        "6 dias por semana": "Alguns dias",
        "5 dias por semana": "Alguns dias",
        "4 dias por semana": "Alguns dias",
        "3 dias por semana": "Alguns dias",
        "2 dias por semana": "Alguns dias",
        "1 dia por semana ou menos": "Raramente",
        "Nunca/não lê jornal": "Nunca",
    }
    df["jornal_cat"] = df["jornal_076"].map(mapa_jornal).fillna("Não informado")

    return df

df = carregar_dados_mostra()

# ==========================================
# FILTROS NA BARRA LATERAL
# ==========================================
st.sidebar.header("Filtros da Mostra")
faixas_disponiveis = sorted(df["faixa_etaria"].dropna().unique())
faixas_sel = st.sidebar.multiselect(
    "Faixa etária",
    options=faixas_disponiveis,
    default=faixas_disponiveis,
)

bairros_disponiveis = sorted(df["bairro_limpo"].dropna().unique())
bairros_sel = st.sidebar.multiselect(
    "Bairros",
    options=bairros_disponiveis,
    default=bairros_disponiveis,
)

df_filtrado = df[
    (df["faixa_etaria"].isin(faixas_sel)) &
    (df["bairro_limpo"].isin(bairros_sel))
]

if df_filtrado.empty:
    st.warning("Nenhum dado encontrado para os filtros selecionados. Ajuste as opções na barra lateral.")
    st.stop()

# ==========================================
# KPIs RESUMO
# ==========================================
k1, k2, k3, k4 = st.columns(4)
total_n = len(df_filtrado)
pct_net = round((df_filtrado["digital_265"] == "Diariamente").mean() * 100, 1)
pct_radio_dia = round((df_filtrado["radio_cat"] == "Todos os dias").mean() * 100, 1)
pct_insta = round((df_filtrado["digital_309"] == 1).mean() * 100, 1)

k1.metric("Entrevistados no recorte", f"{total_n}")
k2.metric("Internet todos os dias", f"{pct_net}%")
k3.metric("Ouvem rádio todo dia", f"{pct_radio_dia}%")
k4.metric("Usam Instagram", f"{pct_insta}%")

st.divider()

# ==========================================
# LINHA 1: GRÁFICOS DE COLUNAS
# ==========================================
col_esq, col_dir = st.columns(2)

with col_esq:
    st.subheader("📱 Redes Sociais mais utilizadas")
    dados_redes = []
    for nome_rede, coluna in MAPA_REDES.items():
        if coluna in df_filtrado.columns:
            pct = round((df_filtrado[coluna] == 1).mean() * 100, 1)
            dados_redes.append({"Rede Social": nome_rede, "Percentual (%)": pct})

    df_redes = pd.DataFrame(dados_redes).sort_values("Percentual (%)", ascending=False)
    fig_redes = px.bar(
        df_redes,
        x="Rede Social",
        y="Percentual (%)",
        text="Percentual (%)",
        color="Percentual (%)",
        color_continuous_scale="Tealgrn",
    )
    fig_redes.update_traces(texttemplate="%{text}%", textposition="outside")
    fig_redes.update_layout(yaxis_range=[0, 105], coloraxis_showscale=False, margin=dict(t=20))
    st.plotly_chart(fig_redes, use_container_width=True)

with col_dir:
    st.subheader("📻 Hábito de Rádio vs. Jornal")
    ordem_freq = ["Todos os dias", "Alguns dias", "Raramente", "Nunca"]
    radio_pct = df_filtrado["radio_cat"].value_counts(normalize=True).mul(100).round(1)
    jornal_pct = df_filtrado["jornal_cat"].value_counts(normalize=True).mul(100).round(1)

    df_meios = pd.DataFrame({
        "Frequência": ordem_freq * 2,
        "Percentual (%)": [radio_pct.get(f, 0) for f in ordem_freq] + [jornal_pct.get(f, 0) for f in ordem_freq],
        "Meio": ["Rádio"] * 4 + ["Jornal"] * 4,
    })

    fig_meios = px.bar(
        df_meios,
        x="Frequência",
        y="Percentual (%)",
        color="Meio",
        barmode="group",
        text="Percentual (%)",
        color_discrete_map={"Rádio": "#10B981", "Jornal": "#3B82F6"},
    )
    fig_meios.update_traces(texttemplate="%{text}%", textposition="outside")
    fig_meios.update_layout(yaxis_range=[0, 105], margin=dict(t=20))
    st.plotly_chart(fig_meios, use_container_width=True)

# ==========================================
# LINHA 2: GRÁFICOS DE PIZZA (ROSCA)
# ==========================================
st.divider()
p1, p2 = st.columns(2)

with p1:
    st.subheader("🌐 Frequência de acesso à Internet")
    df_net = df_filtrado["digital_265"].fillna("Não informado").value_counts().reset_index()
    df_net.columns = ["Frequência", "Quantidade"]
    fig_pizza_net = px.pie(
        df_net,
        names="Frequência",
        values="Quantidade",
        hole=0.45,
        color_discrete_sequence=px.colors.sequential.Tealgrn_r,
    )
    fig_pizza_net.update_traces(textposition="inside", textinfo="percent+label")
    fig_pizza_net.update_layout(showlegend=False, margin=dict(t=20))
    st.plotly_chart(fig_pizza_net, use_container_width=True)

with p2:
    st.subheader("🕒 Turnos de maior conexão nas redes")
    dados_turnos = []
    for turno, cols in MAPA_TURNOS.items():
        cols_validas = [c for c in cols if c in df_filtrado.columns]
        qtd = df_filtrado[cols_validas].eq(1).any(axis=1).sum()
        dados_turnos.append({"Turno": turno, "Usuários": qtd})

    df_turnos = pd.DataFrame(dados_turnos)
    fig_pizza_turno = px.pie(
        df_turnos,
        names="Turno",
        values="Usuários",
        hole=0.45,
        color_discrete_sequence=["#0EA5E9", "#10B981", "#6366F1", "#1E293B"],
    )
    fig_pizza_turno.update_traces(textposition="inside", textinfo="percent+label")
    fig_pizza_turno.update_layout(showlegend=False, margin=dict(t=20))
    st.plotly_chart(fig_pizza_turno, use_container_width=True)

# ==========================================
# LINHA 3: MAPA ADAPTATIVO DE SÃO BORJA
# ==========================================
st.divider()
st.subheader("🗺️ Mapa Adaptativo de São Borja por Bairro")

indicador_mapa = st.selectbox(
    "Selecione o indicador para colorir o mapa:",
    options=[
        "Acesso diário à internet (%)",
        "Ouvem rádio todos os dias (%)",
        "Usam Instagram (%)",
        "Usam Facebook (%)",
        "Usam TikTok (%)",
        "Leem jornal todos os dias (%)",
    ],
)

linhas_mapa = []
for bairro, (lat, lon) in COORDENADAS_BAIRROS.items():
    sub = df_filtrado[df_filtrado["bairro_limpo"] == bairro]
    if len(sub) == 0:
        continue

    if indicador_mapa == "Acesso diário à internet (%)":
        valor = round((sub["digital_265"] == "Diariamente").mean() * 100, 1)
    elif indicador_mapa == "Ouvem rádio todos os dias (%)":
        valor = round((sub["radio_cat"] == "Todos os dias").mean() * 100, 1)
    elif indicador_mapa == "Usam Instagram (%)":
        valor = round((sub["digital_309"] == 1).mean() * 100, 1)
    elif indicador_mapa == "Usam Facebook (%)":
        valor = round((sub["digital_308"] == 1).mean() * 100, 1)
    elif indicador_mapa == "Usam TikTok (%)":
        valor = round((sub["digital_315"] == 1).mean() * 100, 1)
    else:
        valor = round((sub["jornal_cat"] == "Todos os dias").mean() * 100, 1)

    linhas_mapa.append({
        "Bairro": bairro,
        "lat": lat,
        "lon": lon,
        "Valor (%)": valor,
        "Entrevistados": len(sub),
    })

df_mapa = pd.DataFrame(linhas_mapa)

if not df_mapa.empty:
    fig_mapa = px.scatter_map(
        df_mapa,
        lat="lat",
        lon="lon",
        size="Entrevistados",
        color="Valor (%)",
        hover_name="Bairro",
        hover_data={"lat": False, "lon": False, "Valor (%)": True, "Entrevistados": True},
        color_continuous_scale=["#10B981", "#F59E0B", "#EF4444"],
        range_color=[0, 100],
        size_max=40,
        zoom=12.5,
        center={"lat": -28.648424, "lon": -56.013305},
        map_style="open-street-map",
        height=550,
    )
    fig_mapa.update_layout(margin=dict(r=0, t=10, l=0, b=0))
    st.plotly_chart(fig_mapa, use_container_width=True)
else:
    st.info("Selecione ao menos um dos bairros mapeados para visualizar o mapa.")