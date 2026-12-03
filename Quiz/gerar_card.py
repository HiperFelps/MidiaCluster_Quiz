import io
import textwrap
from PIL import Image, ImageDraw, ImageFont

def carregar_fonte(caminho, tamanho):
    """Carrega fonte .ttf local ou usa fallback do sistema para não quebrar o app."""
    try:
        return ImageFont.truetype(caminho, tamanho)
    except IOError:
        return ImageFont.load_default(size=tamanho)

def criar_gradiente(largura, altura, cor_topo, cor_base):
    """Cria um fundo vertical em degradê suave."""
    base = Image.new("RGB", (largura, altura), cor_topo)
    draw = ImageDraw.Draw(base)
    r1, g1, b1 = cor_topo
    r2, g2, b2 = cor_base
    for y in range(altura):
        fator = y / altura
        r = int(r1 + (r2 - r1) * fator)
        g = int(g1 + (g2 - g1) * fator)
        b = int(b1 + (b2 - b1) * fator)
        draw.line([(0, y), (largura, y)], fill=(r, g, b))
    return base

def desenhar_bloco_estatistica(draw, y_topo, titulo, percentual, descricao, fontes):
    """Desenha um card interno arredondado com o percentual em destaque."""
    margem_x = 90
    largura_box = 1080 - (margem_x * 2)
    altura_box = 250

    # Fundo do bloco interno (azul petróleo translúcido simulado)
    draw.rounded_rectangle(
        [(margem_x, y_topo), (margem_x + largura_box, y_topo + altura_box)],
        radius=32,
        fill=(25, 42, 66),
        outline=(56, 189, 148),  # Borda verde destaque
        width=3
    )

    # Título pequeno no topo do bloco
    draw.text((margem_x + 40, y_topo + 30), titulo.upper(), font=fontes["label"], fill=(148, 210, 189))

    # Número percentual grande
    draw.text((margem_x + 40, y_topo + 78), f"{percentual}%", font=fontes["numero"], fill=(255, 255, 255))

    # Texto explicativo ao lado do número (com quebra de linha automática)
    linhas = textwrap.wrap(descricao, width=28)
    y_texto = y_topo + 95
    for linha in linhas:
        draw.text((margem_x + 330, y_texto), linha, font=fontes["corpo"], fill=(226, 232, 240))
        y_texto += 44

def gerar_card_stories(respostas, stats):
    """Gera a imagem 1080x1920 em memória e retorna um objeto BytesIO."""
    LARGURA, ALTURA = 1080, 1920

    # 1. Fundo em degradê (escuro elegante para destacar nos Stories)
    img = criar_gradiente(LARGURA, ALTURA, cor_topo=(11, 24, 43), cor_base=(17, 56, 52))
    draw = ImageDraw.Draw(img)

    # 2. Carregamento das fontes
    fontes = {
        "tag": carregar_fonte("assets/Montserrat-Bold.ttf", 28),
        "titulo": carregar_fonte("assets/Montserrat-Bold.ttf", 64),
        "subtitulo": carregar_fonte("assets/Montserrat-Regular.ttf", 34),
        "label": carregar_fonte("assets/Montserrat-Bold.ttf", 26),
        "numero": carregar_fonte("assets/Montserrat-Bold.ttf", 92),
        "corpo": carregar_fonte("assets/Montserrat-Regular.ttf", 32),
        "rodape": carregar_fonte("assets/Montserrat-Regular.ttf", 26),
    }

    # 3. Cabeçalho (respeitando a safe zone superior de ~230px)
    draw.rounded_rectangle([(310, 230), (770, 290)], radius=30, fill=(16, 185, 129))
    draw.text((540, 260), "MÍDIA CLUSTER • SÃO BORJA", font=fontes["tag"], fill=(11, 24, 43), anchor="mm")

    draw.text((540, 385), "Meu Perfil de Mídia", font=fontes["titulo"], fill=(255, 255, 255), anchor="mm")
    draw.text(
        (540, 455),
        f"Bairro {respostas['bairro']} • {respostas['faixa_etaria']}",
        font=fontes["subtitulo"],
        fill=(180, 205, 220),
        anchor="mm"
    )

    # 4. Blocos com os dados reais do usuário
    desenhar_bloco_estatistica(
        draw, y_topo=540,
        titulo="Na sua geração",
        percentual=stats["pct_idade"],
        descricao=f"da amostra pesquisada está na faixa {respostas['faixa_etaria']}.",
        fontes=fontes
    )

    desenhar_bloco_estatistica(
        draw, y_topo=830,
        titulo="No seu bairro",
        percentual=stats["pct_bairro"],
        descricao=f"dos entrevistados moram no bairro {respostas['bairro']}.",
        fontes=fontes
    )

    desenhar_bloco_estatistica(
        draw, y_topo=1120,
        titulo=f"Rádio: {respostas['frequencia_radio']}",
        percentual=stats["pct_radio_idade"],
        descricao=f"das pessoas da sua idade têm o mesmo hábito (cidade: {stats['pct_radio_geral']}%).",
        fontes=fontes
    )

    # 5. Rodapé com CTA e créditos (acima da safe zone inferior)
    draw.line([(180, 1470), (900, 1470)], fill=(56, 189, 148), width=2)
    draw.text(
        (540, 1530),
        "Descubra o seu perfil em midiacluster.com.br",
        font=fontes["subtitulo"],
        fill=(255, 255, 255),
        anchor="mm"
    )
    draw.text(
        (540, 1595),
        "Fonte: Pesquisa Consumo de Mídia 2026 — Unipampa São Borja",
        font=fontes["rodape"],
        fill=(148, 163, 184),
        anchor="mm"
    )

    # 6. Exporta para memória (BytesIO) em formato PNG
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer