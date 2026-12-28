
# -*- coding: utf-8 -*-

import os
import random
import unicodedata
from urllib.parse import quote
from datetime import datetime

from configuracoes import ARQUIVO_CONTROLE_IMAGENS


PASTA_ASSETS = "assets"

LIMITE_REGISTROS = 400

EXTENSOES_IMAGENS = (
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
)

# ==========================================================
# CONFIGURAÇÃO DO REPOSITÓRIO GITHUB
# ==========================================================

GITHUB_USUARIO = "marcodaher-diario"
GITHUB_REPOSITORIO = "emagrecer_saude_bot"
GITHUB_BRANCH = "main"

GITHUB_RAW_BASE = (
    f"https://raw.githubusercontent.com/"
    f"{GITHUB_USUARIO}/"
    f"{GITHUB_REPOSITORIO}/"
    f"{GITHUB_BRANCH}/"
)


# ==========================================================
# CATEGORIAS E RESPECTIVAS PASTAS
# ==========================================================

CATEGORIAS_IMAGENS = {
    "emagrecimento saudável": "emagrecimento",
    "metabolismo": "metabolismo",
    "nutrição": "nutricao",
    "exercícios": "exercicios",
    "vida saudável": "vida_saudavel",
    "receitas funcionais": "receitas_funcionais",
    "novidades e técnicas atuais": "novidades_tecnicas"
}


class ImageEngine:

    def __init__(self):
        pass

    # ======================================================
    # NORMALIZAÇÃO DE TEXTO
    # ======================================================

    def _normalizar_texto(self, texto):

        texto = str(texto).strip().lower()

        texto = unicodedata.normalize(
            "NFKD",
            texto
        )

        texto = "".join(
            caractere
            for caractere in texto
            if not unicodedata.combining(caractere)
        )

        return texto

    # ======================================================
    # IDENTIFICAÇÃO DA CATEGORIA
    # ======================================================

    def _obter_pasta_categoria(self, categoria):

        categoria_normalizada = self._normalizar_texto(
            categoria
        )

        for nome_categoria, pasta in CATEGORIAS_IMAGENS.items():

            if self._normalizar_texto(nome_categoria) == categoria_normalizada:

                return pasta

        return None

    # ======================================================
    # CONVERSÃO DO CAMINHO LOCAL EM URL PÚBLICA
    # ======================================================

    def obter_url_publica(self, imagem):

        if not imagem:
            print("Nenhuma imagem informada para conversão.")
            return None

        caminho = str(imagem).replace("\\", "/").strip()

        # Impede caminhos externos à pasta assets.
        if not caminho.startswith("assets/"):

            print(
                f"Caminho de imagem inválido para conversão: {caminho}"
            )

            return None

        # Codifica espaços e caracteres especiais,
        # preservando as barras das pastas.
        caminho_codificado = quote(
            caminho,
            safe="/"
        )

        url = GITHUB_RAW_BASE + caminho_codificado

        print(f"URL pública da imagem: {url}")

        return url

    # ======================================================
    # LEITURA DO HISTÓRICO
    # ======================================================

    def _ler_historico(self):

        if not os.path.exists(ARQUIVO_CONTROLE_IMAGENS):
            return []

        historico = []

        try:

            with open(
                ARQUIVO_CONTROLE_IMAGENS,
                "r",
                encoding="utf-8"
            ) as arquivo:

                for linha in arquivo:

                    linha = linha.strip()

                    partes = linha.split("|", 2)

                    if len(partes) != 3:
                        continue

                    data, categoria, imagem = partes

                    if not categoria or not imagem:
                        continue

                    historico.append({
                        "data": data,
                        "categoria": categoria,
                        "imagem": imagem
                    })

        except Exception as erro:

            print(
                f"Erro ao ler histórico de imagens: {erro}"
            )

        return historico

    # ======================================================
    # GRAVAÇÃO DO HISTÓRICO
    # ======================================================

    def _salvar_historico(self, historico):

        historico = historico[-LIMITE_REGISTROS:]

        try:

            with open(
                ARQUIVO_CONTROLE_IMAGENS,
                "w",
                encoding="utf-8"
            ) as arquivo:

                for registro in historico:

                    arquivo.write(
                        f"{registro['data']}|"
                        f"{registro['categoria']}|"
                        f"{registro['imagem']}\n"
                    )

            return True

        except Exception as erro:

            print(
                f"Erro ao salvar histórico de imagens: {erro}"
            )

            return False

    # ======================================================
    # REGISTRO DE IMAGEM PUBLICADA
    # ======================================================

    def registrar_imagem(self, categoria, imagem):

        if not imagem:

            print(
                "Nenhuma imagem informada para registro."
            )

            return False

        categoria_normalizada = self._normalizar_texto(
            categoria
        )

        pasta = self._obter_pasta_categoria(
            categoria
        )

        if not pasta:

            print(
                f"Categoria não reconhecida: {categoria}"
            )

            return False

        imagens_categoria = self._listar_imagens(
            pasta
        )

        if imagem not in imagens_categoria:

            print(
                f"A imagem não pertence à categoria "
                f"'{categoria}': {imagem}"
            )

            return False

        historico = self._ler_historico()

        imagens_utilizadas = set()

        for registro in historico:

            if self._normalizar_texto(
                registro["categoria"]
            ) != categoria_normalizada:

                continue

            if registro["imagem"] in imagens_categoria:

                imagens_utilizadas.add(
                    registro["imagem"]
                )

        # Se todas as imagens já foram utilizadas,
        # o novo ciclo começa somente agora,
        # após a publicação confirmada.

        if len(imagens_utilizadas) >= len(imagens_categoria):

            print(
                f"Ciclo completo para '{categoria}'. "
                "Registrando novo ciclo."
            )

            historico = [
                registro
                for registro in historico
                if self._normalizar_texto(
                    registro["categoria"]
                ) != categoria_normalizada
            ]

        hoje = datetime.utcnow().strftime(
            "%Y-%m-%d"
        )

        historico.append({
            "data": hoje,
            "categoria": categoria_normalizada,
            "imagem": imagem
        })

        if self._salvar_historico(historico):

            print(
                f"Imagem registrada com sucesso: {imagem}"
            )

            return True

        return False

    # ======================================================
    # LOCALIZAÇÃO DAS IMAGENS DA CATEGORIA
    # ======================================================

    def _listar_imagens(self, pasta):

        caminho_pasta = os.path.join(
            PASTA_ASSETS,
            pasta
        )

        if not os.path.isdir(caminho_pasta):

            print(
                f"Pasta de imagens não encontrada: {caminho_pasta}"
            )

            return []

        imagens = []

        for arquivo in os.listdir(caminho_pasta):

            caminho_completo = os.path.join(
                caminho_pasta,
                arquivo
            )

            if not os.path.isfile(caminho_completo):
                continue

            if arquivo.lower().endswith(EXTENSOES_IMAGENS):

                caminho_relativo = os.path.join(
                    PASTA_ASSETS,
                    pasta,
                    arquivo
                )

                imagens.append(
                    caminho_relativo.replace("\\", "/")
                )

        return sorted(imagens)

    # ======================================================
    # SELEÇÃO E ROTAÇÃO DAS IMAGENS
    # ======================================================

    def _buscar_imagem_categoria(self, categoria, pasta):

        imagens = self._listar_imagens(
            pasta
        )

        if not imagens:

            print(
                f"Nenhuma imagem encontrada para: {categoria}"
            )

            return None

        historico = self._ler_historico()

        categoria_normalizada = self._normalizar_texto(
            categoria
        )

        # Recupera somente as imagens já utilizadas
        # nesta categoria.

        imagens_utilizadas = set()

        for registro in historico:

            if self._normalizar_texto(
                registro["categoria"]
            ) != categoria_normalizada:

                continue

            imagem = registro["imagem"]

            if imagem in imagens:

                imagens_utilizadas.add(imagem)

        # Se todas já foram utilizadas, seleciona
        # uma imagem para o próximo ciclo.
        #
        # IMPORTANTE:
        # Não apaga o histórico neste momento.
        # O histórico só será reiniciado quando
        # a publicação for confirmada.

        if len(imagens_utilizadas) >= len(imagens):

            print(
                f"Ciclo completo para '{categoria}'. "
                "Próxima imagem iniciará um novo ciclo."
            )

            imagens_utilizadas.clear()

        # Separa as imagens ainda não utilizadas.

        imagens_disponiveis = [
            imagem
            for imagem in imagens
            if imagem not in imagens_utilizadas
        ]

        if not imagens_disponiveis:

            print(
                f"Não foi possível selecionar imagem "
                f"para '{categoria}'."
            )

            return None

        # Escolha aleatória entre as imagens disponíveis.

        imagem_escolhida = random.choice(
            imagens_disponiveis
        )

        # NÃO REGISTRA A IMAGEM AQUI.
        # O registro será feito somente após
        # a confirmação da publicação no Blogger.

        print(
            f"Imagem selecionada: {imagem_escolhida}"
        )

        print(
            f"Imagens disponíveis nesta categoria: "
            f"{len(imagens_disponiveis)}"
        )

        return imagem_escolhida

    # ======================================================
    # FUNÇÃO PRINCIPAL
    # ======================================================

    def obter_imagem(self, titulo, categoria):

        print("=" * 55)

        print(
            f"Selecionando imagem para: {titulo}"
        )

        print(
            f"Categoria do artigo: {categoria}"
        )

        print("=" * 55)

        pasta = self._obter_pasta_categoria(
            categoria
        )

        if not pasta:

            print(
                f"Categoria não reconhecida: {categoria}"
            )

            return None

        imagem = self._buscar_imagem_categoria(
            categoria,
            pasta
        )

        if imagem:

            return imagem

        print(
            "Não foi possível obter uma imagem "
            "no banco próprio."
        )

        return None
