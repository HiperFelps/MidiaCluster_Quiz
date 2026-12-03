import io
import textwrap
from PIL import Image, ImageDraw, ImageFont


def carregar_fonte(caminho, tamanho):
    """Carrega fonte .ttf local com fallback seguro para qualquer versão do Pillow."""
    try:
        return ImageFont.truetype(caminho, tamanho)
    except IOError:
        try:
            return ImageFont.load_default(size=tamanho)
        except TypeError:
            return ImageFont.load_default()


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


def formatar_bairro(nome_bairro):
    """Evita escrever 'Bairro Centro'."""
    if nome_bairro.strip().lower() == "centro":
        return "Centro"
    return f"Bairro {nome_bairro}"


def desenhar_card_compacto(draw, x_esq, y_topo, largura, altura, titulo, percentual, rodape_texto, fontes):
    """Desenha um card compacto (usado na linha de 2 colunas para Bairro e Geração)."""
    draw.rounded_rectangle(
        [(x_esq, y_topo), (x_esq + largura, y_topo + altura)],
        radius=28,
        fill=(25, 42, 66),
        outline=(56, 189, 148),
        width=2,
    )

    centro_x = x_esq + (largura // 2)
    draw.text((centro_x, y_topo + 32), titulo.upper(), font=fontes["label_sm"], fill=(148, 210, 189), anchor="mm")
    draw.text((centro_x, y_topo + 88), f"{percentual}%", font=fontes["numero_md"], fill=(255, 255, 255), anchor="mm")

    # Quebra ou encurta nomes longos (ex.: Dr. Florêncio Aquino Guimarães)
    texto_curto = textwrap.shorten(rodape_texto, width=26, placeholder="...")
    draw.text((centro_x, y_topo + 142), texto_curto, font=fontes["corpo_sm"], fill=(203, 213, 225), anchor="mm")


def desenhar_bloco_estatistica(draw, y_topo, titulo, percentual, descricao, fontes):
    """Desenha um bloco horizontal arredondado com o percentual em destaque."""
    margem_x = 80
    largura_box = 1080 - (margem_x * 2)
    altura_box = 200

    draw.rounded_rectangle(
        [(margem_x, y_topo), (margem_x + largura_box, y_topo + altura_box)],
        radius=28,
        fill=(25, 42, 66),
        outline=(56, 189, 148),
        width=2,
    )

    # Título no topo do bloco
    draw.text((margem_x + 36, y_topo + 26), titulo.upper(), font=fontes["label"], fill=(148, 210, 189))

    # Percentual em destaque à esquerda
    draw.text((margem_x + 36, y_topo + 74), f"{percentual}%", font=fontes["numero"], fill=(255, 255, 255))

    # Texto explicativo à direita com quebra de linha automática
    linhas = textwrap.wrap(descricao, width=30)
    y_texto = y_topo + 80
    for linha in linhas[:3]:
        draw.text((margem_x + 340, y_texto), linha, font=fontes["corpo"], fill=(226, 232, 240))
        y_texto += 38


def gerar_card_stories(respostas, stats):
    """Gera a imagem 1080x1920 em memória e retorna um objeto BytesIO pronto para download."""
    LARGURA, ALTURA = 1080, 1920

    # 1. Fundo em degradê
    img = criar_gradiente(LARGURA, ALTURA, cor_topo=(11, 24, 43), cor_base=(17, 56, 52))
    draw = ImageDraw.Draw(img)

    # 2. Carregamento das fontes
    fontes = {
        "tag": carregar_fonte("assets/Montserrat-Bold.ttf", 26),
        "titulo": carregar_fonte("assets/Montserrat-Bold.ttf", 60),
        "subtitulo": carregar_fonte("assets/Montserrat-Regular.ttf", 30),
        "label": carregar_fonte("assets/Montserrat-Bold.ttf", 24),
        "label_sm": carregar_fonte("assets/Montserrat-Bold.ttf", 22),
        "numero": carregar_fonte("assets/Montserrat-Bold.ttf", 78),
        "numero_md": carregar_fonte("assets/Montserrat-Bold.ttf", 64),
        "corpo": carregar_fonte("assets/Montserrat-Regular.ttf", 29),
        "corpo_sm": carregar_fonte("assets/Montserrat-Regular.ttf", 24),
        "rodape": carregar_fonte("assets/Montserrat-Regular.ttf", 24),
    }

    # 3. Cabeçalho (abaixo da safe zone superior do Instagram)
    draw.rounded_rectangle([(310, 190), (770, 246)], radius=28, fill=(16, 185, 129))
    draw.text((540, 218), "MÍDIA CLUSTER • SÃO BORJA", font=fontes["tag"], fill=(11, 24, 43), anchor="mm")

    draw.text((540, 305), "Meu Perfil de Mídia", font=fontes["titulo"], fill=(255, 255, 255), anchor="mm")

    bairro_label = formatar_bairro(respostas.get("bairro", ""))
    subtitulo = textwrap.shorten(
        f"{bairro_label} • {respostas.get('faixa_etaria', '')}",
        width=48,
        placeholder="...",
    )
    draw.text((540, 368), subtitulo, font=fontes["subtitulo"], fill=(180, 205, 220), anchor="mm")

    # 4. Linha superior em 2 colunas (Bairro + Faixa Etária)
    desenhar_card_compacto(
        draw,
        x_esq=80,
        y_topo=425,
        largura=445,
        altura=175,
        titulo="No seu bairro",
        percentual=stats.get("pct_bairro", 0.0),
        rodape_texto=bairro_label,
        fontes=fontes,
    )
    desenhar_card_compacto(
        draw,
        x_esq=555,
        y_topo=425,
        largura=445,
        altura=175,
        titulo="Na sua geração",
        percentual=stats.get("pct_idade", 0.0),
        rodape_texto=respostas.get("faixa_etaria", ""),
        fontes=fontes,
    )

    # 5. Blocos horizontais de hábitos de mídia
    desenhar_bloco_estatistica(
        draw,
        y_topo=630,
        titulo=f"Rádio • {respostas.get('frequencia_radio', '')}",
        percentual=stats.get("pct_radio_geral", 0.0),
        descricao=f"da cidade têm esse hábito ({stats.get('pct_radio_idade', 0.0)}% na sua faixa etária).",
        fontes=fontes,
    )

    desenhar_bloco_estatistica(
        draw,
        y_topo=860,
        titulo=f"Jornal • {respostas.get('frequencia_jornal', '')}",
        percentual=stats.get("pct_jornal_geral", 0.0),
        descricao=f"da cidade têm esse hábito ({stats.get('pct_jornal_bairro', 0.0)}% no seu bairro).",
        fontes=fontes,
    )

    rede = respostas.get("rede_social", "")
    desenhar_bloco_estatistica(
        draw,
        y_topo=1090,
        titulo=f"Rede social • {rede}",
        percentual=stats.get("pct_rede_social", 0.0),
        descricao=f"dos entrevistados em São Borja também utilizam {rede}.",
        fontes=fontes,
    )

    turno = respostas.get("parte_dia", "")
    desenhar_bloco_estatistica(
        draw,
        y_topo=1320,
        titulo=f"Turno conectado • {turno}",
        percentual=stats.get("pct_parte_dia", 0.0),
        descricao=f"acessam mídias sociais no turno da {turno.lower()}.",
        fontes=fontes,
    )

    # 6. Rodapé com CTA e créditos (acima da safe zone inferior)
    draw.line([(160, 1565), (920, 1565)], fill=(56, 189, 148), width=2)
    draw.text(
        (540, 1615),
        "Descubra o seu perfil em midiacluster.com.br",
        font=fontes["subtitulo"],
        fill=(255, 255, 255),
        anchor="mm",
    )
    draw.text(
        (540, 1665),
        "Fonte: Pesquisa Consumo de Mídia 2026 — Unipampa São Borja",
        font=fontes["rodape"],
        fill=(148, 163, 184),
        anchor="mm",
    )

    # 7. Exporta para memória em PNG
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer