
# -*- coding: utf-8 -*-

import os
import random
import unicodedata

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

    def _registrar_imagem(self, categoria, imagem):

        historico = self._ler_historico()

        hoje = datetime.utcnow().strftime("%Y-%m-%d")

        historico.append({
            "data": hoje,
            "categoria": categoria,
            "imagem": imagem
        })

        # Mantém somente os 400 registros mais recentes.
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

        except Exception as erro:

            print(
                f"Erro ao registrar imagem: {erro}"
            )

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

        imagens = self._listar_imagens(pasta)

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

        # Se todas as imagens já foram utilizadas,
        # inicia um novo ciclo para esta categoria.

        if len(imagens_utilizadas) >= len(imagens):

            print(
                f"Ciclo completo para '{categoria}'. "
                "Iniciando nova rotação."
            )

            historico = [
                registro
                for registro in historico
                if self._normalizar_texto(
                    registro["categoria"]
                ) != categoria_normalizada
            ]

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

            except Exception as erro:

                print(
                    f"Erro ao reiniciar rotação: {erro}"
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

        # Registra a utilização.

        self._registrar_imagem(
            categoria_normalizada,
            imagem_escolhida
        )

        print(
            f"Imagem selecionada: {imagem_escolhida}"
        )

        print(
            f"Imagens disponíveis nesta categoria: "
            f"{len(imagens_disponiveis) - 1}"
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
