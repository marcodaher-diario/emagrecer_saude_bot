# -*- coding: utf-8 -*-

import os
import re
import random
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from configuracoes import (
    BLOG_ID,
    AGENDA_POSTAGENS,
    JANELA_MINUTOS,
    CATEGORIAS_EDITORIAIS,
    ARQUIVO_CONTROLE_AGENDAMENTO,
    ARQUIVO_CONTROLE_TEMAS,
    DIAS_BLOQUEIO_TEMA,
    BLOCO_FIXO_FINAL
)

from gemini_engine import GeminiEngine
from imagem_engine import ImageEngine
from template_blog import obter_esqueleto_html


# ==========================================================
# CONFIGURAÇÕES LOCAIS
# ==========================================================

FUSO_BRASILIA = ZoneInfo("America/Sao_Paulo")


# ==========================================================
# CONTROLE DA JANELA DE POSTAGEM
# ==========================================================

try:
    JANELA_POSTAGEM = int(
        os.getenv(
            "JANELA_POSTAGEM_MINUTOS",
            str(max(JANELA_MINUTOS, 90))
        )
    )
except ValueError:
    JANELA_POSTAGEM = max(JANELA_MINUTOS, 90)

