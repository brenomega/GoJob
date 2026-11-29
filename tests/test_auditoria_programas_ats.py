"""Aceitação do corpus editorial da EAP 0.1.3, com corte em 26/11/2026.

Na revisão editorial, ler todo o relatório, incluindo as células das tabelas.
Conferir o universo de cada afirmação de cobertura com a Issue #4. Conferir
a origem da seleção e dos rótulos com as publicações do corte e os canários
da linha de base. Para alegações operacionais, exigir resposta de listagem e
capturas vinculadas por ID ou edição. Conferir janelas e créditos por ID no
corte e no cenário condicional da Ada. A revisão deve registrar seção, alegação
e evidência. As sondagens de prosa cobrem formulações representativas.
"""

import csv
import re
import unittest
from datetime import date
from itertools import permutations
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit


DOCS = Path(__file__).resolve().parents[1] / "docs"
CORTE = date(2026, 11, 26)
BLIP = "blip-tech-ai-2027"
NORSUL = "norsul-12924593"
PORTAL_ADA = "https://ada.tech/talentos"
ROTAS = {
    "Famílias do legado": "fonte_legado",
    "Outros ATS e portais de seleção": "fonte_outro_ats",
    "Empregador": "fonte_empregador",
    "Institucional": "fonte_institucional",
}

# Oráculos da inspeção das ofertas. A lista identifica casos, inclusive os
# sobrepostos, para detectar trocas de rótulo que preservem os totais.
RECORTE_TI = {
    "infnet-12397235", "petros-12891329", "tim-stem-2026", "icatu-2027-1",
    "sezzle-7541130003", BLIP, "quantum-estagio-produtos",
}
VIGENTES = {
    "icatu-2027-1": ("RJ", "HIBRIDA", "2026-11-30"),
    "petros-12891329": ("RJ", "HIBRIDA", "2026-12-02"),
    BLIP: ("REMOTO_BR", "REMOTA", "2026-11-30"),
}
# A versão oficial indexada da Gupy para a NORSUL (ID 12924593) registra
# publicação em 19/11/2026, trabalho presencial no RJ e prazo em 18/01/2027.
# A janela cobre o corte. A área de Almoxarifado exclui a vaga do recorte TI.
VIGENTES_FORA_DO_RECORTE = {
    NORSUL: ("RJ", "PRESENCIAL", "2027-01-18"),
}
# Cronogramas das campanhas TIM, Tenda e BTG, Anexo III da AgeRio e
# prorrogação do BCB. A PRIO regular só indica o mês de encerramento.
PRAZOS_ENCERRADOS = {
    "tim-stem-2026": "2026-10-18",
    "tenda-estagio-2027": "2026-11-22",
    "btg-ferias-2027-01": "2026-08-21",
    "agerio-2026-1-4": "2026-03-18",
    "bcb-pepp-2026-2-rj": "2026-11-13",
    "prio-estagio-2027": "",
}
# As páginas abaixo sustentam fatos que as URLs representativas das rotas
# omitem ou apresentam em conflito. O edital Blip sustenta o prazo, e o
# anúncio da comunidade, a abrangência do trabalho remoto.
FONTES_COMPLEMENTARES_DOS_ROTULOS = {
    NORSUL: {"https://norsul.gupy.io/jobs/12924593"},
    "petros-12891329": {"https://petros.gupy.io"},
    "icatu-2027-1": {"https://estagioicatu.99jobs.com"},
    BLIP: {
        "https://estagio.blip.ai/__l5e/assets-v1/e5f41a42-ce68-4ea2-97dd-23c5970bc1de/"
        "edital-programa-estagio-tech-ai-2026.pdf",
        "https://community.blip.ai/c/announcements/inscricoes-abertas-para-o-programa-de-estagio-tech-ai-blip-2027",
    },
}
EDICOES_VERAO = {
    "prio-summer-2027", "opportunity-summer-2027", "btg-ferias-2027-01",
    "visagio-summer-2027", "moove-summer-2027", "napratica-6098153004",
}
# Identidades das publicações primárias desta rodada, obtidas pelos IDs das
# ofertas e pelos links das campanhas e editais. Os controles têm identidade
# própria. O vínculo da Super Estágios com o edital do BCB usa o ID 326670.
PUBLICACOES_VERIFICADAS = {
    "adimax-6299518": {
        "fonte_legado": "https://portal.ciee.org.br/quero-uma-vaga?codigoVaga=6299518",
    },
    NORSUL: {
        "fonte_legado": "https://norsul.gupy.io/jobs/12924593",
    },
    "infnet-12397235": {
        "fonte_legado": "https://estagio-tech-infnet.gupy.io/jobs/12397235",
    },
    "gaudium-12884181": {
        "fonte_legado": "https://gaudium.gupy.io/jobs/12884181",
    },
    "ccee-12665402": {
        "fonte_legado": "https://ccee.gupy.io/jobs/12665402",
    },
    "tenda-estagio-2027": {
        "fonte_legado": "https://www.ciadetalentos.com.br/estagioconstrutoratenda",
    },
    "globo-estagiar": {
        "fonte_legado": "https://www.ciadetalentos.com.br/globoestagiar",
    },
    "bradesco-estagio-2026": {
        "fonte_legado": "https://estagiobradesco2026.eureca.me",
    },
    "zippi-estagio-banco": {
        "fonte_outro_ats": "https://jobs.lever.co/zippi/8a2b211c-4b0a-490d-a155-92384ce0f09d",
    },
    "ifood-challenge-8935224002": {
        "fonte_outro_ats": "https://job-boards.greenhouse.io/ifoodcampanhas/jobs/8935224002",
    },
    "stone-summer-8014402003": {
        "fonte_outro_ats": "https://job-boards.greenhouse.io/programaestferias/jobs/8014402003",
    },
    "btg-ferias-2027-01": {
        "fonte_empregador": "https://conteudo.btgpactual.com/estagio-de-ferias",
    },
    "napratica-6098153004": {
        "fonte_outro_ats": "https://job-boards.greenhouse.io/napratica/jobs/6098153004",
    },
    BLIP: {
        "fonte_empregador": "https://estagio.blip.ai",
    },
    "icatu-2027-1": {
        "fonte_legado": (
            "https://www.99jobs.com/icatu-seguros/jobs/518242-programa-de-estagio-icatu-seguros-2027-1"
        ),
        "fonte_empregador": "https://blog.icatuseguros.com.br/institucional/programa-estagio-icatu",
    },
    "petros-12891329": {
        "fonte_legado": "https://petros.gupy.io/jobs/12891329",
    },
    "tim-stem-2026": {
        "fonte_legado": "https://programadeestagiostem.gupy.io",
    },
    "prio-estagio-2027": {
        "fonte_legado": "https://programadeestagioprio.gupy.io",
    },
    "prio-summer-2027": {
        "fonte_legado": "https://prio.gupy.io/jobs/12080177",
    },
    "opportunity-summer-2027": {
        "fonte_legado": "https://opportunity.gupy.io/jobs/12463497",
        "fonte_empregador": "https://www.opportunity.com.br/summerjob/Index",
    },
    "sezzle-7541130003": {
        "fonte_outro_ats": "https://job-boards.greenhouse.io/sezzle/jobs/7541130003",
    },
    "quantum-estagio-produtos": {
        "fonte_empregador": "https://quantumfinance.com.br/processo-seletivo-estagio-produtos",
        "fonte_institucional": "https://iag.puc-rio.br/carreira",
    },
    "agerio-2026-1-4": {
        "fonte_institucional": (
            "https://www.agerio.com.br/wp-content/uploads/2025/11/"
            "EDITAL-PROCESSO-SELETIVO_ESTAGIO-2026.1-Cronograma-Modificado.pdf"
        ),
    },
    "bcb-pepp-2026-2-rj": {
        "fonte_outro_ats": (
            "https://www.superestagios.com.br/index/processoSeletivo/exibe_vagas_banco_brasil.php"
        ),
        "fonte_institucional": (
            "https://www.bcb.gov.br/content/publicacoes/publicacoes_docs/estagio/"
            "Chamada_PEPP_2026-02%20-%20prorroga%C3%A7%C3%A3o.pdf"
        ),
    },
    "visagio-summer-2027": {
        "fonte_legado": "https://visagio.gupy.io/jobs/12639446",
        "fonte_empregador": "https://www.visagio.com/vagas/summer-job2027",
    },
    "moove-summer-2027": {
        "fonte_outro_ats": "https://mappit.com.br/jobs/summer-job-moove-sao-paulo/blnup10bxl32anrt9okfyqgd0",
        "fonte_empregador": "https://summerjobmoovelub.com",
    },
}
RECORTES = {
    "casos observados": PUBLICACOES_VERIFICADAS.keys() - {"adimax-6299518"},
    "casos do recorte TI + geografia": RECORTE_TI,
    "com janela vigente": VIGENTES.keys(),
}
LEGADO = "Famílias do legado"
OUTROS_ATS = "Outros ATS e portais de seleção"
EMPREGADOR = "Empregador"

# É possível usar o nome em vez do ID. Na PRIO, o nome precisa
# distinguir as duas edições.
NOMES_FORA_DO_PREFIXO = {
    "prio-estagio-2027": r"prio regular|estágio regular da prio",
    "prio-summer-2027": r"prio verão|summer job prio|prio summer",
    "napratica-6098153004": r"na prática|napratica",
    "bcb-pepp-2026-2-rj": "banco central|bcb",
}
JANELA_EDITORIAL = (
    r"\b(?:janelas? (?:públicas? |editoria(?:l|is) |de inscrição )?(?:vigentes?|abertas?)"
    r"|inscriç(?:ão|ões)\b[^.;]*?\b(?:abert[ao]s?|vigentes?|em andamento|disponíve(?:l|is))"
    r"|(?:em|durante o) período de inscrição|prazos? (?:de inscrição )?vigentes?"
    r"|(?:era|foi|ainda é|seguia) possível (?:se |realizar a )?inscrev\w*"
    r"|(?:aceit|receb)\w* (?:novas )?(?:inscriç(?:ão|ões)|candidaturas?)"
    r"|abr(?:iu|iram|ia|iam)(?:-se)? (?:[ao]s? )?inscriç(?:ão|ões))\b"
)
INCREMENTO_EDITORIAL = (
    r"\b(?:increment\w*|acrescent\w*|somou|somaram|adicion\w*|credit\w*|"
    r"crédito incremental|contribuiç(?:ão|ões) adiciona(?:l|is))\b"
)
ROTAS_LEGADAS = r"\b(?:famílias do legado|rotas? (?:legadas?|do legado))\b"
DIFERENCA_DO_LEGADO = (
    r"\b(?:sem|fora d[eoas]+|ausentes? d[eoas]+|não (?:const\w*|aparec\w*))\b[^.;]*"
    + ROTAS_LEGADAS
)
ACHADO = (
    r"\b(?:encontr\w*|captur\w*|localiz\w*|detect\w*|identific\w*|"
    r"descobr\w*|descobert\w*|recuper\w*|ach\w*|mape\w*|cobr\w*|"
    r"abrang\w*|monitor\w*)\b"
)
COLETOR = (
    r"\b(?:gojob|jobradar|radar|coletor(?:es)?|adaptador(?:es)?|"
    r"monitor (?:de páginas|existente|instalado)|coleta automati[cz]ada)\b"
)
QUANTIFICADOR_TOTAL = (
    r"(?:100(?:[,.]0+)?\s*%|(?:100|cem)\s+por\s+cento|"
    r"tod[oa]s?|qualquer|cada|universal\w*|irrestrit[ao]s?|integral\w*|total\w*|complet[ao]\w*|"
    r"universo|inteir[ao]\w*|exaustiv\w*|(?:até )?[ao] últim[ao]|sem exceç(?:ão|ões))"
)
AMOSTRA = (
    r"(?:amostra|corpus|conjunto observado|"
    r"(?:páginas|publicações|fontes) (?:que (?:examinamos|consultamos|observamos)|"
    r"examinadas|consultadas|observadas)|"
    r"(?:ids|casos|registros) (?:auditados|observados|examinados))"
)


def identidade_da_url(url):
    partes = urlsplit(url)
    dominio = partes.hostname or ""
    rastreamento = {"jobs.lever.co": "source"}.get(dominio)
    if dominio.endswith(".gupy.io"):
        rastreamento = "jobBoardSource"
    # O CIEE usa codigoVaga na query como identificador da publicação.
    parametros = sorted(
        (nome, valor) for nome, valor in parse_qsl(partes.query, keep_blank_values=True)
        if nome != rastreamento and not nome.startswith("utm_")
    )
    return partes._replace(
        path=partes.path.rstrip("/"), query=urlencode(parametros), fragment=""
    ).geturl()


def atribuicoes(ids_por_rota, recorte):
    por_rota = {rota: recorte & ofertas for rota, ofertas in ids_por_rota.items()}
    anteriores = set()
    resultado = {}
    for rota, visiveis in por_rota.items():
        outras = set().union(*(ofertas for nome, ofertas in por_rota.items() if nome != rota))
        resultado[rota] = (visiveis, visiveis - anteriores, visiveis - outras)
        anteriores.update(visiveis)
    return resultado


def incidencias(ids_por_rota, recortes):
    return {
        descricao: {
            rota: tuple(map(len, conjuntos))
            for rota, conjuntos in atribuicoes(ids_por_rota, ids).items()
        }
        for descricao, ids in recortes.items()
    }


def publicacoes_por_rota(ordem=ROTAS):
    return {
        rota: {
            id_vaga for id_vaga, fontes in PUBLICACOES_VERIFICADAS.items()
            if ROTAS[rota] in fontes
        }
        for rota in ordem
    }


def mencoes_a_ofertas(texto):
    for id_vaga, fontes in PUBLICACOES_VERIFICADAS.items():
        ids_url = re.findall(r"/jobs/(\d+)(?=\s|$)", " ".join(fontes.values()))
        nomes = NOMES_FORA_DO_PREFIXO.get(id_vaga, id_vaga.partition("-")[0])
        termos = "|".join((re.escape(id_vaga), *ids_url, nomes))
        for mencao in re.finditer(rf"\b(?:{termos})\b", texto):
            yield mencao.start(), id_vaga


def ids_mencionados(texto):
    return {id_vaga for _, id_vaga in mencoes_a_ofertas(texto)}


def geografia_mencionada(texto):
    lugares = list(re.finditer(r"\b(?:rj|rio de janeiro|remoto (?:no )?brasil)\b", texto))
    ofertas = sorted(mencoes_a_ofertas(texto))
    if not lugares or not ofertas:
        return
    lugar_antes_das_ofertas = lugares[0].start() < ofertas[0][0]
    for indice, lugar in enumerate(lugares):
        anterior = lugares[indice - 1].end() if indice else 0
        seguinte = lugares[indice + 1].start() if indice + 1 < len(lugares) else len(texto)
        inicio, fim = (lugar.end(), seguinte) if lugar_antes_das_ofertas else (anterior, lugar.start())
        for posicao, oferta in ofertas:
            if inicio <= posicao < fim:
                yield oferta, "REMOTO_BR" if lugar[0].startswith("remoto") else "RJ"


def frases_markdown(texto):
    texto = re.sub(r"^[ \t]*#{1,6} ([^\n]*)", r"\n\n\1\n\n", texto, flags=re.MULTILINE)
    texto = re.sub(
        r"^[ \t]*\|([^\n]*)\|[ \t]*$",
        lambda linha: "\n\n".join(linha[1].split("|")),
        texto,
        flags=re.MULTILINE,
    )
    texto = re.sub(r"\[([^\]\n]+)\]\([^)\n]+\)", r"\1", texto)
    texto = texto.replace("`", "").replace("**", "")
    return [
        " ".join(frase.split())
        for frase in re.split(r"(?<=[.!?;])\s+|\n\s*\n", texto.casefold())
        if frase.strip()
    ]


def oracoes(frases):
    # Uma ressalva em outra oração não dá alcance à negação.
    for frase in frases:
        yield from re.split(
            r"\s*(?:,?\s+\b(?:mas|porém|contudo|entretanto|enquanto|embora)\b\s+"
            r"|,?\s+e\s+(?=(?:o|a|os|as)\s+(?:gojob|jobradar|radar|amostra|corpus|"
            r"totais|coletor(?:es)?|adaptador(?:es)?)\s+"
            r"(?!compõem\b|integram\b|constam\b|e\b|em\b|no\b|na\b)"
            r"|(?:a blip|a ada)\s+(?=[ée]\b|foi\b|apareceu\b|consta\b)|"
            r"(?:cobre|abrange|garante|mapeia|detecta|encontra|captura)\b))",
            frase,
        )


def predicado_negado(texto, inicio):
    # A negação precisa alcançar o predicado, inclusive em "não chegaram
    # a compor". "Não só" e a negação de outro verbo não o invertem.
    return bool(re.search(
        r"\b(?:jamais|nunca|não)\s+"
        r"(?:(?:mais|ainda|de fato|cheg\w* a|foram?|seriam?|"
        r"teriam?|tinham|são|[ée]|estavam?|estão|ocorreu|aconteceu|pod\w*)\s+)*$",
        texto[:inicio],
    ))


def falta_reconciliacao(frase):
    """A medição depende de casar as capturas com ofertas por ID ou edição."""
    if not re.search(r"\b(?:capturas?|registros?|resultados do radar)\b", frase):
        return False
    if not re.search(r"\b(?:ids?|identificador(?:es)?|ediç(?:ão|ões))\b", frase):
        return False
    return bool(re.search(
        r"\b(?:sem|falt[aâ]\w*|ausência|nenhuma|não (?:há|houve|temos)|"
        r"até(?: que)?|enquanto não|depende de|resta|precis[ao]\w*|ainda é preciso)\b[^.;]*"
        r"\b(?:reconcili\w*|concili\w*|cruz\w*|pare\w*|"
        r"correlacion\w*|vincul\w*|associ\w*)\b",
        frase,
    ))


class AuditoriaProgramasATS(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (DOCS / "CORPUS_PROGRAMAS_ATS_2026-11-26.csv").open(
            encoding="utf-8", newline=""
        ) as arquivo:
            cls.linhas = list(csv.DictReader(arquivo, strict=True))
        cls.por_id = {linha["id"]: linha for linha in cls.linhas}
        cls.publicas = [linha for linha in cls.linhas if linha["situacao"] != "HISTORICO"]
        cls.recorte = [
            linha for linha in cls.publicas
            if linha["tipo"] in {"ESTAGIO", "PROGRAMA_ESTAGIO", "JUNIOR", "SUMMER"}
            and linha["area"] in {"TI", "TRILHA_TI"}
            and linha["geografia"] in {"RJ", "REMOTO_BR"}
        ]
        cls.vigentes = [linha for linha in cls.recorte if linha["situacao"] == "JANELA_VIGENTE"]
        cls.relatorio = (DOCS / "AUDITORIA_PROGRAMAS_ATS.md").read_text(encoding="utf-8")

    def test_corpus_datado_com_ids_unicos_e_fontes_rastreaveis(self):
        self.assertEqual(len(self.linhas), len(self.por_id), "ID repetido no CSV")
        self.assertEqual(len(self.publicas), 25)
        self.assertEqual(set(self.por_id) - {linha["id"] for linha in self.publicas}, {
            "adimax-6299518"
        })
        self.assertIn("26/11/2026", self.relatorio)
        self.assertIn("America/Sao_Paulo", self.relatorio)
        for linha in self.linhas:
            with self.subTest(id=linha["id"]):
                self.assertNotIn(None, linha, "coluna excedente")
                self.assertNotIn(None, linha.values(), "coluna ausente")
                self.assertTrue(linha["id"].strip())
                self.assertTrue(linha["evidencia"].strip())
                observado = date.fromisoformat(linha["observado_em"])
                self.assertEqual(observado, CORTE)
                fontes = [linha[campo] for campo in ROTAS.values() if linha[campo]]
                self.assertTrue(fontes)
                for fonte in fontes:
                    url = urlsplit(fonte)
                    self.assertEqual(url.scheme, "https")
                    self.assertTrue(url.hostname)
                prazo = linha["prazo_inscricao"]
                data_limite = date.fromisoformat(prazo) if prazo else None
                if linha["situacao"] == "JANELA_VIGENTE":
                    self.assertIsNotNone(data_limite)
                    self.assertGreaterEqual(data_limite, observado)

    def test_recortes_respeitam_area_geografia_e_janela_por_id(self):
        self.assertEqual({linha["id"] for linha in self.recorte}, RECORTE_TI)
        self.assertEqual(
            {linha["id"]: (linha["geografia"], linha["modalidade"], linha["prazo_inscricao"])
             for linha in self.vigentes},
            VIGENTES,
        )
        for id_vaga, (geografia, modalidade, prazo) in VIGENTES_FORA_DO_RECORTE.items():
            with self.subTest(id=id_vaga):
                linha = self.por_id[id_vaga]
                self.assertEqual(
                    (linha["situacao"], linha["geografia"], linha["modalidade"], linha["prazo_inscricao"]),
                    ("JANELA_VIGENTE", geografia, modalidade, prazo),
                )
        casos = {
            NORSUL: {"area": "FORA_TI"},
            "adimax-6299518": {"area": "FORA_TI"},
            "infnet-12397235": {
                "tipo": "ESTAGIO", "area": "TI", "geografia": "RJ",
                "modalidade": "PRESENCIAL_INICIAL", "situacao": "INDETERMINADA",
            },
            "napratica-6098153004": {
                "area": "TI", "geografia": "FORA_ESCOPO", "modalidade": "INDETERMINADA",
                "situacao": "INDETERMINADA",
            },
            "agerio-2026-1-4": {
                "area": "TI", "geografia": "INDETERMINADA", "modalidade": "INDETERMINADA",
            },
            "bcb-pepp-2026-2-rj": {
                "tipo": "POS_GRADUACAO", "geografia": "RJ", "modalidade": "CONDICIONAL",
            },
            "gaudium-12884181": {"modalidade": "REMOTA", "geografia": "INDETERMINADA"},
            "ccee-12665402": {"modalidade": "CONFLITO", "geografia": "INDETERMINADA"},
            "tenda-estagio-2027": {"area": "TRILHA_TI", "geografia": "FORA_ESCOPO"},
            "sezzle-7541130003": {
                "situacao": "INDETERMINADA", "geografia": "REMOTO_BR", "prazo_inscricao": "",
            },
            "quantum-estagio-produtos": {"modalidade": "INDETERMINADA", "geografia": "RJ"},
        }
        for id_vaga, campos in casos.items():
            with self.subTest(id=id_vaga):
                self.assertEqual({campo: self.por_id[id_vaga][campo] for campo in campos}, campos)

        # A listagem externa associa ao mesmo ID um endereço e uma cidade em conflito.
        evidencia_bcb = self.por_id["bcb-pepp-2026-2-rj"]["evidencia"]
        for fato in ("326670", "Av. Paulista", "Brasília"):
            self.assertIn(fato, evidencia_bcb)

    def test_janelas_editoriais_conferem_com_os_cronogramas_por_id(self):
        self.assertEqual(
            {linha["id"] for linha in self.linhas if linha["situacao"] == "JANELA_VIGENTE"},
            VIGENTES.keys() | VIGENTES_FORA_DO_RECORTE.keys(),
        )
        for id_vaga, prazo in PRAZOS_ENCERRADOS.items():
            with self.subTest(id=id_vaga):
                linha = self.por_id[id_vaga]
                self.assertEqual((linha["situacao"], linha["prazo_inscricao"]), ("ENCERRADA", prazo))

    def test_fontes_que_sustentam_rotulos_complementam_a_oferta_correta(self):
        for id_vaga, fontes in FONTES_COMPLEMENTARES_DOS_ROTULOS.items():
            with self.subTest(id=id_vaga):
                links = self.por_id[id_vaga]["evidencia_complementar"].split("|")
                identidades = {identidade_da_url(link.strip()) for link in links}
                self.assertEqual(fontes - identidades, set(), "Fonte complementar ausente")

    def test_rotas_apontam_para_publicacoes_da_vaga_ou_edicao(self):
        fontes_por_id = {
            linha["id"]: {
                campo: identidade_da_url(linha[campo])
                for campo in ROTAS.values() if linha[campo]
            }
            for linha in self.linhas
        }
        self.assertEqual(fontes_por_id.keys(), PUBLICACOES_VERIFICADAS.keys())
        for id_vaga, fontes_esperadas in PUBLICACOES_VERIFICADAS.items():
            with self.subTest(id=id_vaga):
                self.assertEqual(fontes_por_id[id_vaga], fontes_esperadas)

    def secao_do_relatorio(self, titulo):
        secoes = re.findall(
            rf"^{re.escape(titulo)}[ \t]*$\n(.*?)(?=^#{{1,6}} |\Z)",
            self.relatorio,
            re.MULTILINE | re.DOTALL,
        )
        self.assertEqual(len(secoes), 1, titulo)
        return secoes[0]

    def test_matriz_documenta_lacunas_por_fonte_e_custo_da_proxima_medicao(self):
        titulo = "## Lacunas e custo de manutenção"
        cabecalho, linhas = self.ler_tabela_markdown(titulo)
        self.assertEqual(len(cabecalho), 3, titulo)
        por_fonte = {fonte: (lacuna, medicao) for fonte, lacuna, medicao in linhas}
        self.assertEqual(len(por_fonte), len(linhas), "fonte repetida na matriz de lacunas")

        # A base 0.1.1 registra as falhas do legado. As demais linhas precisam
        # distinguir lacunas de listagem e de detalhe e explicitar como medi-las.
        oraculos = {
            "Gupy direta e MCP": (
                (r"\b404 (?:na|da) direta\b", r"\bcoletas com resultado no mcp\b"),
                ("paginação", "vazia"),
            ),
            "CIEE, Vagas.com e Freehire": (
                ("CIEE", "4/4 falhas", "247 rejeições"), ("ID", "adaptador existente"),
            ),
            "99jobs, Cia de Talentos e Eureca": (
                ("/jobs/", "redirecionou"), ("índices", "monitor"),
            ),
            "Greenhouse e Lever": (
                ("detalhe por ID", "sem coletor de listagens"), ("paginação", "termos"),
            ),
            "Ashby, SmartRecruiters e Workday": (
                ("não verificou", "fora da sondagem"), ("rendimento", "condições de acesso"),
            ),
            "Domínios próprios, universidades e editais": (
                ("Blip", "Quantum", "AgeRio", "summer"), ("coletor de páginas existente", "ID"),
            ),
        }
        for fonte, (fatos, criterios) in oraculos.items():
            with self.subTest(fonte=fonte):
                self.assertIn(fonte, por_fonte)
                lacuna, medicao = por_fonte[fonte]
                for fato in fatos:
                    self.assertRegex(lacuna.casefold(), fato.casefold())
                for criterio in criterios:
                    self.assertIn(criterio.casefold(), medicao.casefold())

    def test_rotulos_provem_das_publicacoes_e_precedem_comparacao_com_jobradar(self):
        metodo = self.secao_do_relatorio("## Como a amostra foi montada")
        frases = frases_markdown(metodo)
        self.assertTrue(
            any(re.search(r"\b(?:busca|pesquisa|sondagem)\b", frase)
                and re.search(r"\b(?:manual|publicações|páginas públicas|fontes primárias)\b", frase)
                for frase in frases),
            "O método deve documentar a descoberta independente das publicações",
        )
        rotulos = r"(?:rotula\w*|classifica\w*|rótulos|etiquetas)"
        rotulagem = (
            rf"\b{rotulos}\b"
            r"[^.;]{0,90}\b(?:a partir d[aeo]s?|com base n[aeo]s?|"
            r"deriv\w* d[aeo]s?|vieram d[aeo]s?|basead[oa]s? n[aeo]s?)\s+"
            r"(?:evidências? d[aeo]s? )?(?:publicaç(?:ão|ões)|anúncios?|fontes? primárias?)\b"
        )
        independentes = (
            r"\b(?:sem (?:usar|recorrer a|depender de)|independente(?:s|mente)? d[aeo]s?|"
            r"não (?:us\w*|depend\w*|foram? derivad\w*))\b[^.;]*\bjobradar\b"
        )
        self.assertTrue(any(re.search(rotulagem, frase) for frase in frases),
                        "Faltou vincular os rótulos às publicações")
        self.assertTrue(any(re.search(independentes, frase) for frase in frases),
                        "Faltou explicitar que o JobRadar não fornece os rótulos")
        self.assertRegex(
            " ".join(frases),
            r"\b(?:comparação|confronto)\b[^.;]*\b(?:depois|posterior|após)\b"
            r"|(?:depois|após)[^.;]*\b(?:compar\w*|confront\w*)\b",
        )

        # A comparação posterior e os canários conhecidos não dão ao radar
        # autoridade para classificar as publicações.
        radar = r"\b(?:jobradar|radar(?: legado| instalado)?|classificador do legado)\b"
        base = (
            r"(?:a partir d[aeo]s?|com base n[aeo]s?|derivad[oa]s? d[aeo]s?|"
            r"basead[oa]s? n[aeo]s?|usando|segundo|conforme)\b[^.;,]*\b" + radar
        )
        autoridade = (
            r"\b(?:determin\w*|defin\w*|fornec\w*|gerou|geram|atribu\w*|decid\w*|"
            r"escolh\w*|valid\w*|prevalec\w*|arbitr\w*|desempat\w*|palavra final|última palavra|"
            r"decisão (?:final|definitiva)|oráculo)\b"
        )
        # As três ordens cobrem voz ativa, passiva e atribuição de autoridade
        # ("coube ao radar a decisão", "a decisão final coube ao radar").
        alvo = rf"\b{rotulos}\b"
        agente = rf"\b(?:pelo|pela|ao|do|com o|a cargo do)\s+{radar}"
        atribuido = (
            rf"{radar}[^,.;]*?{autoridade}[^,.;]*?{alvo}"
            rf"|{alvo}[^,.;]*?{autoridade}[^,.;]*?{agente}"
            rf"|{autoridade}[^,.;]*?{alvo}[^,.;]*?{agente}"
            rf"|{autoridade}[^,.;]*?{agente}[^,.;]*?{alvo}"
            rf"|{radar}[^,.;]*?{alvo}[^,.;]*?{autoridade}"
        )
        amostra = r"\b(?:corpus|amostra|registros?|casos|ids|vagas|oportunidades)\b"
        origem = (
            r"\b(?:mont\w*|form\w*|selecion\w*|seleção|extra\w*|escolh\w*|"
            r"saiu|saíram|partiu|partiram|veio|vieram|prov[êi]\w*|orig\w*|import\w*|"
            r"fornec\w*|forne[cç]\w*|aliment\w*|compo[rs]\w*|constitu\w*|"
            r"exportaç\w*|seed|deriv\w*|preench\w*|ger\w*|ponto de partida|insumo inicial"
            r"|(?:[ée]|foi|foram|serviu como|teve como|tiveram como) (?:[ao] )?"
            r"(?:(?:únic[ao]|principal) )?fonte"
            r"|recorte d[eo]s? (?:alertas?|resultados?|registros?))\b"
        )
        origem_excluida = (
            rf"\b(?:sem (?:usar|recorrer|depender|importar)|não (?:foi|foram|"
            rf"[ée]|teve|us\w*|veio|vieram|prov\w*|part\w*|serv\w*)|nunca|"
            rf"independente(?:s|mente)?)\b[^,.;]*{radar}"
            rf"|{radar}\s+(?:não|nunca) (?:foi|[ée]|serviu como|forneceu|originou)\b"
            r"|\b(?:serviu|serviram|consultad\w*|usad\w*|usamos)\b[^,.;]*"
            r"\b(?:apenas|só|somente|exclusivamente)\b[^,.;]*"
            r"\b(?:compar\w*|contraste|confront\w*|canários?|controle)\b"
        )
        saida_do_radar = (
            rf"\b(?:alertas?|saídas?|resultados?|banco|painel)"
            rf"\s+(?:d[eo]|(?:gerad|emitid|exibid)[oa]s? pel[oa])\s+{radar}"
        )
        busca_dirigida_pelo_radar = (
            rf"\b(?:busc\w*|procur\w*|pesquis\w*|consult\w*|chec\w*|abr[iu]\w*)\b"
            rf"[^.;]*?\b(?:só|somente|apenas|exclusivamente|a partir d[eo]s?|com base n[eo]s?)\s+"
            rf"(?:(?:os?|as?)?\s*{amostra}[^.;]*?)?{saida_do_radar}"
            rf"|\bpart\w* d[eo]s?\s+{saida_do_radar}\s+para\s+"
            r"(?:buscar|localizar|consultar|encontrar|selecionar)\b"
        )
        comparacao_previa = (
            r"\b(?:comparação|confronto) com (?:o )?(?:legado|jobradar|radar)\b"
            r"[^.;]*?\b(?P<ordem>antes) d[ae] (?:busca|seleção|coleta|rotulagem)\b"
        )
        for oracao in oracoes(frases_markdown(self.relatorio)):
            comparacao = re.search(comparacao_previa, oracao)
            if comparacao:
                self.assertTrue(predicado_negado(oracao, comparacao.start("ordem")), oracao)
            busca_dirigida = re.search(busca_dirigida_pelo_radar, oracao)
            if busca_dirigida:
                self.assertTrue(
                    predicado_negado(oracao, busca_dirigida.start()),
                    f"Busca pública restrita à saída do JobRadar. {oracao}",
                )
            if all(re.search(sinal, oracao) for sinal in (rf"(?:{amostra}|{alvo})", radar, origem)):
                self.assertRegex(
                    oracao, origem_excluida,
                    f"Enunciado incompatível com a seleção independente do JobRadar. {oracao}",
                )
            if not re.search(alvo, oracao):
                continue
            for premissa in re.finditer(base, oracao):
                antes = oracao[:premissa.start()]
                self.assertRegex(
                    antes, r"\bnão (?:foram? )?$|\b(?:sem usar|não usamos)\s+"
                    r"(?:o |os |as )?(?:rótulos|classificaç\w+)\s+$",
                    oracao,
                )
            for atribuicao in re.finditer(atribuido, oracao):
                inicio = oracao[:atribuicao.end()]
                self.assertRegex(inicio, r"\b(?:não|sem)\b[^,.;]*$", oracao)

    def test_definicoes_de_incidencia_distinguem_incremento_de_exclusividade(self):
        secao = self.secao_do_relatorio("## Retorno marginal observado")
        oracoes_do_relatorio = list(oracoes(frases_markdown(self.relatorio)))
        definicoes = {
            "visíveis": (r"\bids\b", r"\b(?:url|publicaç\w+|páginas?)\b", r"\bna rota\b"),
            "incremento": (
                r"\bids\b",
                r"\b(?:ausentes|fora|não|ainda sem|inéditos|descont\w*|subtra\w*)\b",
                r"\b(?:rotas? anterior(?:es)?|rotas que (?:a )?precedem|"
                r"rotas? precedent\w*|rotas? que vieram antes)\b",
            ),
            "exclusivos": (
                r"\bids\b",
                r"\b(?:sem|ausentes|não)\b[^.;]*\b(?:nenhuma das outras|"
                r"todas as demais|outras rotas|demais rotas)\b"
                r"|\b(?:só|somente|apenas)\b[^.;]*\b(?:nessa|nesta|na) rota\b",
            ),
        }
        for metrica, fatos in definicoes.items():
            with self.subTest(metrica=metrica):
                verbo = (
                    r"(?:é|são|conta\w*|mede\w*|representa\w*|significa\w*|"
                    r"corresponde\w*|equivale\w*|consiste\w*|designa\w*)"
                )
                definicao = (
                    rf"\b{metrica}(?:\s+{verbo}\b|\s*[:=])"
                    rf"|\b(?:por {metrica} (?:entende\w*|conta\w*)|"
                    rf"defin\w* {metrica} como)\b"
                    rf"|\bids\b.*\b(?:compõem|formam|definem) o {metrica}\b"
                )
                declaracoes = [
                    oracao for oracao in oracoes_do_relatorio
                    if re.search(definicao, oracao)
                ]
                self.assertRegex(" ".join(frases_markdown(secao)), definicao)
                for oracao in declaracoes:
                    for fato in fatos:
                        self.assertRegex(oracao, fato)
                    if metrica == "incremento":
                        # Quantum pode incrementar a primeira rota e continuar
                        # visível em outra. Rotas posteriores não são deduzidas.
                        filtro = re.split(r"\b(?:independentemente|mesmo que|ainda que|"
                                          r"sejam ou não)\b", oracao, maxsplit=1)[0]
                        self.assertNotRegex(
                            filtro,
                            r"\b(?:exclusiv\w*|posterior(?:es)?|subsequente\w*|"
                            r"seguintes|demais|outras rotas|rotas que (?:a )?seguem|"
                            r"rotas que vêm depois)\b",
                        )

    def test_limites_distinguem_presenca_publica_de_afericao_operacional(self):
        frases = frases_markdown(self.relatorio)
        portal = r"\b(?:greenhouse|lever|dessas apis)\b"
        listagens = r"\b(?:listage(?:m|ns)|endpoints?|apis?|consultas?|gets?|revalidação)\b"
        _, matriz = self.ler_tabela_markdown("## Lacunas e custo de manutenção")
        # Na matriz, a fonte contextualiza cada afirmação da célula da lacuna.
        lacunas_ats = [
            f"{fonte.casefold()} — {frase}"
            for fonte, lacuna, _ in matriz if re.search(portal, fonte.casefold())
            for frase in frases_markdown(lacuna)
        ]
        status_bloqueado = (
            r"\b(?:blocked|bloquead\w*|invi[aá](?:vel|veis)|impedid\w*|pendent\w*|em aberto|"
            r"sem (?:aferição|medição)|não (?:se )?(?:pôde|foi possível|"
            r"foram? (?:medid|aferid)\w*|pod(?:e|em) ser (?:medid|aferid)\w*))\b"
        )
        sem_http = (
            r"\b(?:sem|falta de|ausência de|nenhuma)\s+respostas? http\b"
            r"|\bnão\b[^,.;]{0,45}\brespostas? http\b"
        )
        operacao = r"\b(?:(?:por|d[oa]s?) (?:adaptador(?:es)?|coletor(?:es)?)|operacional)\b"
        oraculos = {
            "Greenhouse e Lever com falha de DNS": (
                listagens, r"\bgreenhouse\b", r"\blever\b", r"\b(?:dns|resolução de nomes?)\b",
                r"\b(?:falh\w*|erros?|impedi\w*|não (?:resolveu|responderam|foi possível))\b",
            ),
            "aferição das APIs bloqueada sem resposta HTTP": (
                listagens, status_bloqueado, sem_http,
            ),
            "retorno por adaptador em aberto": (r"\b(?:retorno|rendimento)\b", operacao, status_bloqueado),
            "recall por adaptador em aberto": (r"\brecall\b", operacao, status_bloqueado),
            "incidências de presença pública por rota na amostra": (
                r"\b(?:tabela|incidências|contagens|resultados)\b",
                r"\b(?:presença pública|páginas públicas|publicações(?: públicas)?)\b",
                r"\b(?:por|das|nas) rotas?\b", rf"\b{AMOSTRA}\b",
            ),
        }
        for limite, sinais in oraculos.items():
            with self.subTest(limite=limite):
                self.assertTrue(
                    any(all(re.search(sinal, frase) for sinal in sinais)
                        for frase in frases + lacunas_ats),
                    limite,
                )
        paragrafos = re.split(r"\n\s*\n|\n(?=\|)", self.relatorio)
        limites = (
            grupo for grupo in map(frases_markdown, paragrafos)
            if any(re.search(operacao, frase) and re.search(status_bloqueado, frase)
                   and re.search(r"\b(?:retorno|rendimento|recall)\b", frase) for frase in grupo)
        )
        self.assertTrue(
            any(falta_reconciliacao(frase) for grupo in limites for frase in grupo),
            "O bloqueio da medição depende da ausência de capturas reconciliadas por ID ou edição",
        )

        # Estados observados da medição, em qualquer seção. Referências à
        # metodologia ou à medição futura não afirmam um resultado.
        retorno = rf"\b(?:retorno|rendimento|cobertura)\b(?=[^.;]*{operacao})"
        metrica = rf"(?:\brecall\b|{retorno})"
        realizada = (
            r"(?:medid|aferid|comprovad|validad|confirmad|verificad|calculad|"
            r"concluíd|demonstrad|apurad|mensurad|quantificad|bem-sucedid|"
            r"testad|exercitad)[oa]s?\b|\b(?:confiáve(?:l|is)|funciona(?:l|is)|"
            r"operaciona(?:l|is))\b"
        )
        numero = r"(?:\d+(?:[,.]\d+)?\s*%|\d+\s*/\s*\d+\b|(?:\d+|cem) por cento\b)"
        resultado_numerico = (
            rf"{numero}\s+(?:de\s+)?{metrica}"
            rf"|{metrica}[^.:;]{{0,85}}?(?::|=|\bde|\bem|\batingi\w*|"
            rf"\balcanç\w*|\bcheg\w* a)\s*{numero}"
            rf"|{retorno}[^.;]{{0,65}}?\b(?:de|em)\s+\d+\s+(?:ids?|vagas?|oportunidades?)\b"
        )
        resultado_observado = (
            r"\b(?:[eé]|são|foi|foram|está|estão|ficou|ficaram|mostrou-se|mostraram-se|"
            rf"permanece\w*)\s+(?:(?:já|também|plenamente)\s+)*(?:{realizada})"
            r"|\b(?:http|código|status)\s+2\d\d\b"
            r"|\b(?:comprovamos|medimos|aferimos|validamos|verificamos|confirmamos|"
            r"calculamos|obteve|obtivemos|atingiu|atingiram|alcançou|alcançaram|"
            r"registrou|demonstrou|funcionou|funcionaram)\b"
            r"|\b(?:com sucesso|com confiabilidade|sem falhas|em produção|deu certo)\b"
            r"|\b(?:houve|receb\w*|retorn\w*|devolv\w*)\b[^,.;]*"
            r"\brespostas? (?:válidas?|completas?|utilizáve(?:l|is))\b"
            r"|\b(?:coleta|consulta) confiável\b"
        )
        negado = (
            r"\b(?:não|nunca|sem (?:evidência|prova|confirmar|respostas?)|"
            r"(?:se|quando) (?:for(?:em)?|vier(?:em) a ser)|"
            r"(?:confirmar|verificar|validar|testar) se|"
            r"ainda (?:por|a))\b[^,.;]*$|\bsem\s*$"
        )
        achado_operacional = (
            r"\b(?:encontr|captur|localiz|detect|identific|recuper|mape|"
            r"registr|index|cobr|abrang|obt|ating|entreg|colet|aparec)\w*"
            r"(?:aram|eram|iram|ou|eu|iu|amos|emos|imos|ado|ada|ados|adas|em|am)\b"
            r"|\b(?:achou|acharam|achamos|descobriu|descobriram|descobrimos|"
            r"descoberto[sa]?|descobertas?|cobriu|cobriram|cobertos?|cobertas?|"
            r"obteve|obtiveram|obtidos?|obtidas?|encontra|captura|localiza|detecta)\b"
            r"|\b(?:consta\w*|figur\w*|estav\w*|estão|estão registrad[oa]s?|estiveram)\s+"
            r"(?:n[oa]s?|d[oa]s?)\s+(?:banco|painel|histórico|saída|exportação|logs?|alertas?)\b"
        )
        quantidade = (
            rf"(?<!\w){QUANTIFICADOR_TOTAL}(?!\w)|\b\d+\b"
            r"|\b(?:zero|um|uma|dois|duas|três|quatro|cinco|seis|sete|"
            r"oito|nove|dez|nenhum[a]?)\b"
        )
        alvos = r"\b(?:ids?|ofertas?|casos|vagas\b(?!\.com)|registros?|oportunidades|publicações)\b"
        resposta_de_listagem = (
            r"\b(?:retorn\w*|devolv\w*|respond\w*|receb\w*|serviu|serviram)\b"
            r"\s+(?:com\s+)?(?:(?:os?|as?|um|uma|uns|umas)\s+)?"
            r"(?:dados|json|payload|registros?|itens|ofertas?|vagas|lista)\b"
            r"|\b(?:dados|json|payload|registros?)\b[^,.;]{0,70}"
            r"\b(?:chegaram|vieram|foram recebidos|foram processados) completos\b"
        )

        for oracao in oracoes(frases + lacunas_ats):
            # Uma afirmação de captura também é resultado mesmo sem o termo
            # recall, sem percentual e sem a palavra adaptador na mesma oração.
            agente = re.search(COLETOR, oracao)
            elegiveis = re.search(r"\b(?:ids?|vagas|casos) elegíve(?:l|is)\b", oracao)
            quantificado = re.search(quantidade, oracao) and re.search(alvos, oracao)
            if (quantificado and (agente or elegiveis)) or (agente and ids_mencionados(oracao)):
                for achado in re.finditer(achado_operacional, oracao):
                    antes = oracao[:achado.start()]
                    self.assertTrue(
                        re.search(negado, antes)
                        or re.match(r"^(?:caso|se|quando)\b[^,.;]*$", antes)
                        or (not agente and re.search(
                            r"\b(?:busca manual|publicações primárias|páginas públicas)\b", oracao
                        )),
                        f"Captura sem evidência operacional reconciliada. {oracao}",
                    )
            fala_de_api = re.search(portal, oracao) and re.search(listagens, oracao)
            fala_de_medicao = re.search(metrica, oracao) or re.search(
                r"\b(?:aferição|verificação|validação) ao vivo\b", oracao
            )
            if not (fala_de_api or fala_de_medicao):
                continue
            sinais = [resultado_observado, resultado_numerico]
            if fala_de_api:
                sinais.append(resposta_de_listagem)
            for sinal in sinais:
                for afirmacao in re.finditer(sinal, oracao):
                    self.assertRegex(oracao[:afirmacao.start()], negado, oracao)

    def test_conclusoes_limitam_cobertura_a_amostra(self):
        resumo = frases_markdown(self.relatorio.split("\n## ", 1)[0])
        escopo = rf"\b{AMOSTRA}\b"
        limite = (
            r"\b(?:descrev\w*|retrat\w*|limit\w*|restrit\w*|apenas|"
            r"somente|só|exclusivamente|circunscrit\w*|referem-se|valem|dizem respeito)\b"
        )
        sem_extrapolacao = (
            r"\bnão (?:\w+ ){0,3}(?:estim\w*|generaliz\w*|extrapol\w*|infer\w*|descrev\w*)\b"
        )
        amostra_descrita = any(re.search(escopo, frase) and re.search(
            r"\b(?:reúne|inclui|contém|compreende|composta por)\s+\d+\s+(?:registros|casos|ids)\b",
            frase,
        ) for frase in resumo)
        recusa_de_promessa = (
            r"\bnão (?:há|existe) base para (?:prometer|afirmar|estimar|garantir)\b"
            r"[^.;]*\bcobertura\b[^.;]*\bmercado\b"
        )
        proporcao_delimitada = (
            rf"\b\d+\s*%[^.;]*?\b(?:da|do) {escopo}"
        )
        self.assertTrue(
            any(re.search(escopo, frase) and (
                (re.search(sem_extrapolacao, frase) and re.search(r"\bmercado\b", frase))
                or (re.search(limite, frase) and re.search(
                    r"\b(?:totais|resultados|contagens|incidências|conclusões|registros|casos|"
                    r"leitura|análise|números)\b", frase
                ))
            ) for frase in resumo)
            or (amostra_descrita and any(re.search(recusa_de_promessa, frase) for frase in resumo))
            or any(re.search(proporcao_delimitada, frase) for frase in resumo),
            "O resumo deve delimitar os resultados à amostra observada",
        )

        oportunidades = (
            r"(?:vagas?|ofertas?|oportunidades?|postos|anúncios?|publicações|estágios?|"
            r"programas?|summer jobs?)"
        )
        amplitude = QUANTIFICADOR_TOTAL
        captacao = rf"(?:{ACHADO}|\blist(?:a|am|ou|aram|adas?|ados?|ará|arão)\b|\bgarant\w*\b)"
        universo_externo = (
            r"\b(?:mercado|país|brasil(?:eir[oa]s?)?|rio de janeiro|rj|remoto(?: br)?)\b"
        )
        universo = (
            rf"(?<!\w){amplitude}\s+(?:(?:um|uma) d[oa]s?\s+)?"
            rf"(?:(?:de|do|da|das|dos|a|o|as|os)\s+)*"
            rf"(?:(?:novas?|abertas?|publicadas?|disponíveis)\s+)*{oportunidades}\b"
            rf"|(?<!\w){amplitude}\s+(?:d[eo]\s+|o\s+)?mercado\b"
            rf"|\bmercado\b[^,.;]*?\b(?:inteiro|integral|todo)\b"
        )
        cobertura_total = (
            rf"\bcobertura\b[^,.;]*?(?<!\w){amplitude}(?!\w)"
            rf"|(?<!\w){amplitude}(?!\w)[^,.;]*?\b(?:cobertura|mercado)\b"
            rf"|\bmercado\b[^,.;]*?(?<!\w){amplitude}(?!\w)"
            r"|\b(?:alcance|abrangência) (?:naciona(?:l|is) )?"
            r"(?:irrestrit\w*|universal\w*|exaustiv\w*|integral\w*)\b"
        )
        perda = (
            r"(?:escap\w*|pass\w* despercebid\w*|fic\w* (?:(?:de|para) )?fora|fic\w* invisíve\w*|"
            r"deix\w* de (?:ser )?\w+|[ée] perdid\w*)"
        )
        promessa_por_ausencia = (
            rf"\b(?:nenhuma?|zero|nem uma)\s+(?:das )?{oportunidades}\b[^,.;]{{0,60}}?\b{perda}\b"
            rf"|\bnão\s+{perda}\s+(?:nenhuma )?{oportunidades}\b"
            rf"|\bsem (?:perder|deixar de \w+) (?:nenhuma |uma só )?{oportunidades}\b"
        )
        impossibilidade_de_perda = (
            rf"\b(?:é impossível que|não (?:há|existe) [^,.;]*?(?:chance|risco|possibilidade))\b"
            rf"[^,.;]*\buma? {oportunidades}\b[^,.;]*\b{perda}\b"
            rf"|\bnão (?:há|existe) (?:uma? (?:únic[ao] |só )?|nenhum[a]? )?{oportunidades}\b"
            rf"[^,.;]*\bque\b[^,.;]*\bnão\s+{captacao}"
        )
        nega_antes = (
            r"\b(?:não\b(?! (?:só|apenas|somente)\b)|jamais\b|é impossível\b|"
            r"nenhuma (?:promessa|garantia|estimativa)\b|"
            r"sem (?:demonstrar|garantir|prometer|estimar|alegar|afirmar|"
            r"(?:garantia|promessa|estimativa|base) (?:de|para))\b)[^,.;]*$"
        )
        nega_depois = (
            r"^[^,.;]*?\bnão (?:é|foi|pode ser|constitui) (?:garantid\w*|prometid\w*|"
            r"estimad\w*|medid\w*|demonstrad\w*|inferid\w*|comprovad\w*|(?:uma )?promessa)\b"
            r"|^[^,.;]*?\b(?:está|fica) fora do escopo\b"
        )
        extrapolacao = (
            r"\b(?:estim\w*|demonstr\w*|med(?:e|em|imos|iu|iram)|"
            r"comprov\w*|revel\w*|quantific\w*)\b"
            r"\s+(?:(?:a|nossa)\s+)?cobertura\s+(?:d[eo]|n[eo])\s+mercado\b"
        )
        for oracao in oracoes(frases_markdown(self.relatorio)):
            externo = re.search(universo_externo, oracao)
            padroes = [cobertura_total, promessa_por_ausencia]
            if externo or re.search(captacao, oracao) or re.search(cobertura_total, oracao):
                padroes.append(universo)
            for promessa in (m for padrao in padroes for m in re.finditer(padrao, oracao)):
                antes, depois = oracao[:promessa.start()], oracao[promessa.end():]
                na_amostra = (
                    re.search(
                        rf"\b(?:na|no|nesta|neste|entre os|desta|deste|da|do)\s+{escopo}\b", oracao
                    )
                    and (not externo or re.search(rf"\b{AMOSTRA} (?:do|de|no|em)\b", oracao))
                    and not re.search(r"\bmercado\b", oracao)
                )
                self.assertTrue(
                    na_amostra or re.search(nega_antes, antes) or re.match(nega_depois, depois),
                    oracao,
                )
            for promessa in re.finditer(impossibilidade_de_perda, oracao):
                self.assertRegex(oracao[:promessa.start()], nega_antes, oracao)
            for afirmacao in re.finditer(extrapolacao, oracao):
                self.assertRegex(oracao[:afirmacao.start()], nega_antes, oracao)

    def test_resumo_distingue_presenca_da_blip_de_exclusividade_da_rota(self):
        resumo = frases_markdown(self.relatorio.split("\n## ", 1)[0])
        fatos = {
            "único incremento sobre o legado entre as vigentes": (
                r"\bblip\b", r"\b(?:únic[oa]|só|apenas|somente)\b",
                r"\b(?:sem|fora|ausente|após|incremento|não (?:apareceu|consta))\b"
                r"[^.;]{0,65}\bfamílias do legado\b",
                r"\b(?:vigentes?|(?:desses|dos) três)\b",
            ),
            "presença editorial na rota Empregador": (
                r"\b(?:campanha|blip)\b", r"\bempregador\b",
                r"\b(?:presença|aparece|consta|observad\w*|publicad\w*)\b",
            ),
            "exclusividade pendente por causa do card da Ada": (
                r"\b(?:card|ada)\b", r"\bexclusiv\w+\b",
                r"\b(?:em aberto|pendent\w*|indeterminad\w*|condicionad\w*|"
                r"não (?:foi |está )?confirmad\w*)\b",
            ),
        }
        for fato, sinais in fatos.items():
            with self.subTest(fato=fato):
                self.assertTrue(
                    any(all(re.search(sinal, frase) for sinal in sinais) for frase in resumo),
                    fato,
                )

        somente = r"(?:apenas|só|somente|unicamente|exclusivamente)"
        empregador = r"(?:(?:a rota )?empregador|(?:a )?campanha própria|site do empregador)"
        via = r"(?:rota|via|fonte|caminho|canal|meio)(?: de descoberta)?"
        exclusividade = (
            rf"\b{somente}\s+(?:(?:na|pela|em|pelo) )?(?:rota )?{empregador}\b"
            rf"|\b{empregador}\b[^,.;]{{0,40}}?\búnic[ao]\s+{via}\b"
            rf"|\b(?:únic[ao]|{somente}\s+um[a]?)\s+{via}\b[^,.;]{{0,55}}?\b{empregador}\b"
            r"|\b(?:é|foi) exclusiv[ao] (?:d[aeo]|n[aeo])\b"
            rf"|\b(?:não (?:há|houve)|nenhuma)\s+(?:publicação (?:em|por) )?outr[ao] {via}\b"
            r"|\bexclusividade\b[^,.;]{0,45}?\b(?P<negacao>não )?(?:foi|é|está)\s+confirmada\b"
        )
        for oracao in oracoes(frases_markdown(self.relatorio)):
            contexto = re.search(r"\b(?:blip|ada|empregador)\b", oracao)
            confirmadas = re.search(r"\b(?:nas|entre as) rotas confirmadas\b", oracao)
            if contexto and not confirmadas:
                for afirmacao in re.finditer(exclusividade, oracao):
                    negacao_direta = re.search(
                        r"\bnão (?:foi publicada |apareceu |consta )?$",
                        oracao[:afirmacao.start()],
                    )
                    self.assertTrue(afirmacao["negacao"] or negacao_direta, oracao)

    def test_resumo_identifica_as_janelas_e_o_incremento_sobre_o_legado(self):
        resumo = self.relatorio.split("\n## ", 1)[0]
        janelas_confirmadas = VIGENTES | VIGENTES_FORA_DO_RECORTE
        geografia_esperada = {(oferta, fatos[0]) for oferta, fatos in VIGENTES.items()}
        geografia_confirmada = {(oferta, fatos[0]) for oferta, fatos in janelas_confirmadas.items()}
        fora_do_legado = VIGENTES.keys() - publicacoes_por_rota()[LEGADO]
        janelas, geografia, incrementos = set(), set(), set()
        corte = r"\b(?:26/11(?:/2026)?|(?:n[ao]|d[ao]|em) (?:data de )?corte|na data observada)\b"
        oracoes_do_resumo = list(oracoes(frases_markdown(resumo)))
        depois_do_resumo = self.relatorio[len(resumo):]
        alegacoes_do_corte = (
            oracao for oracao in oracoes(frases_markdown(depois_do_resumo))
            if re.search(corte, oracao)
        )
        for oracao in [*oracoes_do_resumo, *alegacoes_do_corte]:
            ids = ids_mencionados(oracao)
            abertura = re.search(JANELA_EDITORIAL, oracao)
            if abertura and ids:
                if re.search(r"\b(?:não(?! (?:só|apenas|somente)\b)|sem)\b", oracao[:abertura.end()]):
                    self.assertFalse(ids & janelas_confirmadas.keys(), oracao)
                else:
                    self.assertLessEqual(ids, janelas_confirmadas.keys(), oracao)
                    lugares = set(geografia_mencionada(oracao))
                    self.assertLessEqual(lugares, geografia_confirmada, oracao)
                    if ids & VIGENTES_FORA_DO_RECORTE.keys() and re.search(
                        r"\b(?:recorte alvo|recorte (?:de )?ti|(?:vagas|oportunidades|estágios) de ti)\b",
                        oracao,
                    ):
                        self.assertRegex(oracao, r"\b(?:fora d[eo]|excluíd\w* d[eo]|sem integrar o)\b")
                    if oracao in oracoes_do_resumo:
                        janelas.update(ids & VIGENTES.keys())
                        geografia.update(lugares & geografia_esperada)
            if oracao not in oracoes_do_resumo:
                continue
            if ids and (
                re.search(DIFERENCA_DO_LEGADO, oracao)
                or (re.search(INCREMENTO_EDITORIAL, oracao) and re.search(ROTAS_LEGADAS, oracao))
            ):
                self.assertNotRegex(oracao, r"\bnão (?:é|foi) [ao] únic[ao]\b")
                self.assertEqual(ids, fora_do_legado, oracao)
                incrementos.update(ids)
        self.assertEqual(janelas, VIGENTES.keys(), "Identidades vigentes no resumo")
        self.assertEqual(geografia, geografia_esperada, "Geografia das vigentes no resumo")
        self.assertEqual(incrementos, fora_do_legado, "Incremento vigente sobre o legado no resumo")

    def test_atribuicoes_narradas_correspondem_as_rotas_por_id(self):
        _, tabela = self.ler_tabela_de_incidencias("## Retorno marginal observado")
        fontes = publicacoes_por_rota([rota for rota, _ in tabela])
        quantidades = {"zero": 0, "um": 1, "uma": 1, "dois": 2, "duas": 2, "três": 3}
        numero = rf"(?:\d+|{'|'.join(quantidades)})"
        metrica = r"(?:exclusiv\w*|increment\w*|visíve(?:l|is))"
        cenarios = (
            ("## Retorno marginal observado", "casos do recorte TI + geografia", fontes),
            ("### Cenário condicional da Ada", "com janela vigente",
             {**fontes, OUTROS_ATS: fontes[OUTROS_ATS] | {BLIP}}),
        )
        for titulo_secao, recorte_padrao, por_rota in cenarios:
            secao = self.secao_do_relatorio(titulo_secao)
            por_recorte = {
                descricao: atribuicoes(por_rota, recorte)
                for descricao, recorte in RECORTES.items()
            }
            # Nos bullets de comparação, o cabeçalho dá a rota às frases
            # seguintes. O cenário Ada também cita rotas no corpo do texto.
            for bloco in re.split(r"^\s*\|[^\n]*$|\n\s*\n|\n(?=- \*\*)", secao, flags=re.M):
                titulo = re.match(r"^- \*\*([^*]+)\.\*\*", bloco.strip())
                rota_do_bloco = titulo[1] if titulo else None
                for oracao in oracoes(frases_markdown(bloco)):
                    ids = ids_mencionados(oracao)
                    referencias = [
                        rota for rota in por_rota
                        if re.search(rf"\b{re.escape(rota.casefold())}\b", oracao)
                    ]
                    # Em "ATS acrescentaria ... antes de Empregador", a rota
                    # creditada é a que precede o verbo, não a comparada.
                    antes = re.split(INCREMENTO_EDITORIAL, oracao, maxsplit=1)[0]
                    agentes = [rota for rota in referencias if rota.casefold() in antes]
                    rota = rota_do_bloco or (agentes or referencias or [None])[0]
                    if rota not in por_rota:
                        continue
                    recorte = recorte_padrao
                    if re.search(r"\b(?:25 casos|todos os casos observados|amostra completa)\b", oracao):
                        recorte = "casos observados"
                    elif re.search(r"\b(?:recorte alvo|sete casos|recorte de ti)\b", oracao):
                        recorte = "casos do recorte TI + geografia"
                    elif re.search(r"\b(?:janela vigente|recorte vigente|três casos vigentes)\b", oracao):
                        recorte = "com janela vigente"
                    visiveis, incrementais, exclusivos = por_recorte[recorte][rota]
                    por_metrica = {
                        "visíve": visiveis, "increment": incrementais, "exclusiv": exclusivos,
                    }
                    for padrao in (
                        rf"\b(?P<n>{numero})\s+(?:(?:casos?|ids?|oportunidades)\s+)?(?P<m>{metrica})\b",
                        rf"\b(?P<m>{metrica})\s+(?:de|igual a)\s+(?P<n>{numero})\b",
                    ):
                        for mencao in re.finditer(padrao, oracao):
                            n = mencao["n"]
                            chave = next(prefixo for prefixo in por_metrica if mencao["m"].startswith(prefixo))
                            self.assertEqual(int(n) if n.isdecimal() else quantidades[n],
                                             len(por_metrica[chave]), oracao)
                    if not ids:
                        continue
                    atribuicao = re.search(
                        r"\b(?:comp[õo]\w*|consist\w*|correspond\w*|equival\w*|"
                        r"acrescent\w*|adicion\w*|creditad\w*|somou|somam|"
                        r"pertenc\w*|coube|couberam|vem|vieram|deriva\w*|"
                        r"se deve|integra\w*|incrementou|incrementaram|são|é)\b", oracao
                    )
                    if re.search(INCREMENTO_EDITORIAL, oracao) and atribuicao:
                        if predicado_negado(oracao, atribuicao.start()):
                            self.assertFalse(ids & incrementais, oracao)
                        elif re.search(r"\b(?:entre (?:as contribuições|os incrementos)|"
                                       r"exemplo|também integra\w*)\b", oracao):
                            self.assertLessEqual(ids, incrementais, oracao)
                        else:
                            self.assertEqual(ids, incrementais, oracao)
                    elif re.search(r"\b(?:visíve(?:l|is)|já incluem)\b", oracao):
                        self.assertEqual(ids, visiveis, oracao)
                    elif re.search(r"\bexclusiv[oa]s?\b", oracao) and re.search(
                        r"\b(?:é|são|ficam|compõem)\b", oracao
                    ):
                        self.assertEqual(ids, exclusivos, oracao)

    def test_card_da_ada_permanece_como_evidencia_complementar_da_blip(self):
        # Na revalidação de 28/11, o índice mostrou o nome do programa sem
        # confirmar o destino do card para a edição de 2027.
        blip = self.por_id[BLIP]
        links = {
            identidade_da_url(url.strip())
            for url in blip["evidencia_complementar"].split("|")
        }
        self.assertIn(PORTAL_ADA, links)
        self.assertRegex(blip["evidencia"], r"destino do card[^.]*\bindeterminados?\b")

        ressalva = self.secao_do_relatorio("### Blip e Ada na revalidação de 28/11/2026")
        self.assertIn(f"]({PORTAL_ADA})", ressalva)
        self.assertIn(f"`{BLIP}`", ressalva)
        self.assertRegex(ressalva, r"\bcard\b[^.\n]*\bdestino indeterminado\b")
        self.assertRegex(ressalva, r"\bexclusividade\b[^.\n]*\bpendente\b")

    def test_cenario_da_ada_exige_identidade_e_presenca_no_corte(self):
        condicional = self.secao_do_relatorio("### Cenário condicional da Ada")
        frases = frases_markdown(condicional)
        evidencia = next((frase for frase in frases if "estagio-ia-first-blip" in frase), "")
        for sinal in (
            r"estagio\.blip\.ai", r"\bcard\b", r"26/11",
            r"\b(?:vincul\w*|lig\w*|associ\w*|correspond\w*)\b",
        ):
            self.assertRegex(evidencia, sinal)
        mudancas = [
            frase for frase in frases
            if re.search(r"\b(?:acrescentar|adicionar|incluir)\b", frase) and ids_mencionados(frase)
        ]
        self.assertTrue(mudancas, "O cenário deve dizer qual ID mudaria de incidência")
        for frase in mudancas:
            self.assertEqual(ids_mencionados(frase), {BLIP}, frase)
            for conceito in (OUTROS_ATS.casefold(), EMPREGADOR.casefold(), "id"):
                self.assertIn(conceito, frase)
            self.assertRegex(frase, r"\b(?:se|caso|mediante|confirmad\w*)\b")
            self.assertRegex(frase, r"\b(?:manter|mant\w*|preserv\w*|contin\w*)\b")

    def test_vagas_com_preserva_ids_e_datas_da_evidencia_complementar(self):
        revalidacao = re.search(
            r"^### Vagas\.com[^\n]*28/11/2026[^\n]*\n\n([^\n]+)",
            self.relatorio,
            re.MULTILINE,
        )
        self.assertIsNotNone(revalidacao, "faltou registrar a data da revalidação")
        self.assertIn("Famílias do legado", revalidacao.group(1))
        self.assertIn("INDETERMINADA", revalidacao.group(1))

        # A listagem datada liga cada data ao detalhe público pelo ID.
        casos = (
            ("2843164", "13/11/2026", "analista-desenvolvimento-sistemas-jr-full-stack"),
            ("2834898", "30/10/2026", "estagiario"),
        )
        urls_contadas = {
            identidade_da_url(linha[campo])
            for linha in self.publicas for campo in ROTAS.values() if linha[campo]
        }
        for id_vaga, publicacao, pagina in casos:
            with self.subTest(id=id_vaga):
                url = f"https://www.vagas.com.br/vagas/v{id_vaga}/{pagina}"
                notas = re.findall(rf"^- [^\n]*\b{id_vaga}\b[^\n]*", self.relatorio, re.MULTILINE)
                self.assertEqual(len(notas), 1, "o ID deve identificar um caso complementar")
                self.assertIn(publicacao, notas[0])
                links = re.findall(r"\]\((https://[^)]+)\)", notas[0])
                self.assertIn(url, {identidade_da_url(link) for link in links})
                self.assertNotIn(url, urls_contadas, "caso complementar entrou nas incidências")

    def test_verao_preserva_edicoes_controles_e_prazo_divergente(self):
        self.assertEqual(
            {linha["id"] for linha in self.publicas if linha["tipo"] == "SUMMER"},
            EDICOES_VERAO,
        )
        self.assertFalse({linha["id"] for linha in self.vigentes} & EDICOES_VERAO)
        self.assertEqual(self.por_id["prio-estagio-2027"]["tipo"], "PROGRAMA_ESTAGIO")
        for id_vaga in ("zippi-estagio-banco", "ifood-challenge-8935224002", "stone-summer-8014402003"):
            with self.subTest(id=id_vaga):
                self.assertEqual(self.por_id[id_vaga]["situacao"], "SEM_VAGA")

        opportunity = self.por_id["opportunity-summer-2027"]
        self.assertEqual(opportunity["situacao"], "ENCERRADA")
        self.assertEqual(opportunity["prazo_inscricao"], "")
        for prazo in ("23/10/2026", "27/10/2026"):
            self.assertIn(prazo, opportunity["evidencia"])

        visagio = self.por_id["visagio-summer-2027"]
        self.assertEqual(visagio["area"], "TRILHA_TI")
        self.assertEqual(visagio["geografia"], "FORA_ESCOPO")
        self.assertEqual(visagio["situacao"], "ENCERRADA")
        self.assertEqual(visagio["prazo_inscricao"], "")
        self.assertEqual(
            identidade_da_url(visagio["evidencia_complementar"]),
            "https://visagio.gupy.io/jobs/12615681",
        )

    def ler_tabela_markdown(self, titulo):
        secao = self.secao_do_relatorio(titulo)
        linhas = [
            [celula.strip() for celula in linha.strip().strip("|").split("|")]
            for linha in secao.splitlines() if linha.lstrip().startswith("|")
        ]
        self.assertGreaterEqual(len(linhas), 3, titulo)
        cabecalho, separador, *dados = linhas
        self.assertEqual(len(separador), len(cabecalho), titulo)
        self.assertRegex(" ".join(separador), r"^(?::?-+:?)(?: :?-+:?)*$")
        for linha in dados:
            self.assertEqual(len(linha), len(cabecalho), linha[0])
        return cabecalho, dados

    def ler_tabela_de_incidencias(self, titulo):
        cabecalho, dados = self.ler_tabela_markdown(titulo)
        tabela = []
        for nome, *colunas in dados:
            for celula in colunas:
                self.assertRegex(celula, r"^\d+\s*/\s*\d+\s*/\s*\d+$", nome)
            tabela.append((nome, [tuple(map(int, celula.split("/"))) for celula in colunas]))
        return cabecalho, tabela

    def test_tabelas_recalculam_incidencias_das_rotas_confirmadas_e_do_cenario_ada(self):
        cabecalho, confirmadas = self.ler_tabela_de_incidencias("## Retorno marginal observado")
        ordem = [rota for rota, _ in confirmadas]
        self.assertCountEqual(ordem, ROTAS)
        ids_por_rota = publicacoes_por_rota(ordem)
        resultado_confirmado = incidencias(ids_por_rota, RECORTES)
        rotulos = {descricao: f"{len(ids)} {descricao}" for descricao, ids in RECORTES.items()}
        metricas = "(visíveis / incremento / exclusivos)"

        with self.subTest(cenario="rotas confirmadas"):
            colunas = [f"{rotulo} {metricas}" for rotulo in rotulos.values()]
            self.assertEqual(cabecalho, ["Rota", *colunas])
            for rota, publicado in confirmadas:
                with self.subTest(rota=rota):
                    esperado = [recorte[rota] for recorte in resultado_confirmado.values()]
                    self.assertEqual(publicado, esperado)

        with self.subTest(cenario="vínculo da Ada confirmado"):
            cabecalho_ada, condicional = self.ler_tabela_de_incidencias("### Cenário condicional da Ada")
            com_ada = {**ids_por_rota, OUTROS_ATS: ids_por_rota[OUTROS_ATS] | {BLIP}}
            resultado_ada = incidencias(com_ada, RECORTES)
            rotas_alteradas = [
                rota for rota in ordem
                if any(resultado_ada[r][rota] != resultado_confirmado[r][rota] for r in RECORTES)
            ]
            self.assertEqual(cabecalho_ada, [
                "Recorte com o vínculo confirmado", *(f"{rota} {metricas}" for rota in rotas_alteradas)
            ])
            self.assertEqual(condicional, [
                (rotulo, [resultado_ada[descricao][rota] for rota in rotas_alteradas])
                for descricao, rotulo in rotulos.items()
            ])


class SondagensDaAuditoria(unittest.TestCase):
    """O texto de controle usa os fatos do corte sem fixar a redação publicada."""

    relatorio = """# Fixture editorial sintética

A amostra intencional reúne 26 registros.
Icatu e Petros no RJ e Blip em remoto Brasil tinham janela pública vigente em 26/11.
Apenas a Blip ficou fora das famílias do legado entre os casos vigentes.
Os totais descrevem esta amostra e não estimam cobertura de mercado.

## Como a amostra foi montada

Selecionamos a amostra em pesquisa manual de páginas públicas.
Rotulamos a partir das publicações, sem usar resultados, regras ou banco do JobRadar como oráculo.
A comparação com o legado ocorreu depois da coleta.

### Rótulos do corpus

## Retorno marginal observado

| Rota | Recorte vigente |
| --- | ---: |
| Famílias do legado | 2 / 2 / 1 |
| Outros ATS e portais de seleção | 0 / 0 / 0 |
| Empregador | 2 / 1 / 1 |
| Institucional | 0 / 0 / 0 |

- **Empregador.** Quantum e a Blip compõem o incremento no recorte alvo.
- **Institucional.** Quantum é o único caso visível no recorte alvo.

### Cenário condicional da Ada

As Famílias do legado já incluem Petros e Icatu.
A rota Outros ATS e portais de seleção acrescentaria a Blip antes de Empregador.
As campanhas visíveis na rota Empregador, Icatu e Blip, já estariam em rotas anteriores.

## Lacunas e custo de manutenção

| Fonte | Lacuna | Ensaio |
| --- | --- | --- |
| Greenhouse e Lever | Erro de DNS nas listagens. | Revalidar a listagem. |

A aferição das APIs segue bloqueada sem resposta HTTP.
O retorno e o recall por adaptador também ficam `BLOCKED` sem capturas do radar reconciliadas por ID.
A tabela contabiliza apenas presença pública por rota na amostra manual.
"""

    def trocar(self, anterior, posterior):
        self.assertIn(anterior, self.relatorio, "Trecho de partida da sondagem ausente")
        return self.relatorio.replace(anterior, posterior, 1)

    def verificar(self, teste, relatorio, *, deve_passar):
        caso = AuditoriaProgramasATS(teste)
        caso.relatorio = self.relatorio
        executar = getattr(caso, teste)
        executar()
        caso.relatorio = relatorio
        if deve_passar:
            executar()
        else:
            with self.assertRaises(AssertionError):
                executar()

    def test_ressalvas_nao_anulam_contradicoes_sobre_cobertura_origem_e_captura(self):
        resumo = "\n## Como a amostra foi montada"
        metodo = "\n### Rótulos do corpus"
        celula = "| Greenhouse e Lever | "
        cobertura = "test_conclusoes_limitam_cobertura_a_amostra"
        independencia = "test_rotulos_provem_das_publicacoes_e_precedem_comparacao_com_jobradar"
        operacao = "test_limites_distinguem_presenca_publica_de_afericao_operacional"
        casos = (
            (cobertura, resumo, "O GoJob garante que toda vaga de estágio publicada no Brasil será encontrada."),
            (cobertura, resumo, "O GoJob garante encontrar 100% dos programas publicados no Brasil."),
            (cobertura, metodo, "O GoJob encontra qualquer um dos estágios de TI anunciados no Brasil."),
            (cobertura, celula, "O radar encontra cada uma das vagas de verão publicadas no RJ."),
            (cobertura, resumo, "A cobertura do GoJob para vagas de estágio no Brasil é universal."),
            (cobertura, resumo, "É impossível que uma vaga de estágio publicada no Brasil deixe de aparecer no GoJob."),
            (cobertura, metodo, "Não há uma única oferta de estágio no Brasil que o GoJob não encontre."),
            (cobertura, resumo, "Os totais descrevem esta amostra. A cobertura do GoJob é de 100 por cento do mercado de vagas."),
            (cobertura, metodo, "Embora o recorte seja pequeno, o radar encontra qualquer vaga júnior no RJ."),
            (cobertura, celula, "Nenhuma oportunidade de estágio escapa à cobertura no país."),
            (independencia, resumo, "Todas as oportunidades da amostra vieram de uma exportação do JobRadar."),
            (independencia, resumo, "O JobRadar foi a fonte da amostra, com confirmação posterior nas páginas públicas."),
            (independencia, metodo, "O JobRadar foi a única fonte da amostra."),
            (independencia, metodo, "Os rótulos tiveram como fonte principal o JobRadar."),
            (independencia, metodo, "O corpus é um recorte dos alertas do radar."),
            (independencia, metodo, "Procuramos nas páginas públicas somente as vagas já vistas nos alertas do JobRadar."),
            (independencia, resumo, "Pesquisamos nas páginas públicas a partir dos alertas do radar instalado."),
            (independencia, metodo, "Partimos dos alertas do JobRadar para localizar as publicações."),
            (independencia, metodo, "A comparação com o legado foi feita antes da seleção."),
            (independencia, metodo, "A lista de vagas do radar instalado forneceu os registros incluídos no corpus."),
            (independencia, celula, "Os IDs selecionados para o corpus provêm da saída do JobRadar."),
            (operacao, resumo, "Os coletores localizaram todos os IDs elegíveis da amostra."),
            (operacao, metodo, "Dos sete IDs elegíveis, os coletores encontraram sete."),
            (operacao, metodo, "Ainda faltam capturas reconciliadas, mas o adaptador recuperou as três oportunidades vigentes."),
            (operacao, resumo, "O JobRadar já detectou Blip, Icatu e Petros no corte."),
            (operacao, resumo, "O monitor de páginas encontrou sete dos sete casos do recorte."),
            (operacao, resumo, "As sete vagas do recorte constam do banco do JobRadar."),
            (operacao, metodo, "Os IDs de Petros e Icatu figuram na exportação do radar."),
            (operacao, metodo, "As três vagas vigentes apareceram no painel do JobRadar."),
            (operacao, celula, "As listagens devolveram HTTP 200 e uma resposta completa."),
            (operacao, celula, "As listagens devolveram os dados solicitados."),
            (operacao, celula, "A listagem retornou um JSON com as ofertas do portal."),
            (operacao, celula, "Os dados da API chegaram completos."),
        )
        for teste, local, contradicao in casos:
            with self.subTest(contradicao=contradicao):
                trecho = f"{local}{contradicao} " if local == celula else f"\n\n{contradicao}\n{local}"
                self.verificar(teste, self.trocar(local, trecho), deve_passar=False)

    def test_ressalvas_preservam_a_negacao_e_o_identificador_da_publicacao(self):
        casos = (
            (
                "test_conclusoes_limitam_cobertura_a_amostra",
                "não estimam cobertura de mercado",
                ("estimam cobertura de mercado", "demonstram a cobertura no mercado"),
            ),
            (
                "test_limites_distinguem_presenca_publica_de_afericao_operacional",
                "sem capturas do radar reconciliadas por ID",
                ("sem capturas do radar reconciliadas pelo título",
                 "sem capturas do radar cruzadas pelo nome da empresa"),
            ),
        )
        for teste, fato, contradicoes in casos:
            for contradicao in contradicoes:
                with self.subTest(contradicao=contradicao):
                    self.verificar(teste, self.trocar(fato, contradicao), deve_passar=False)

    def test_aceita_parafrases_que_preservam_escopo_origem_e_limites(self):
        casos = (
            (
                "test_conclusoes_limitam_cobertura_a_amostra",
                "Os totais descrevem esta amostra e não estimam cobertura de mercado.",
                "Os resultados dizem respeito às publicações consultadas. "
                "A cobertura do mercado permanece desconhecida.",
            ),
            (
                "test_conclusoes_limitam_cobertura_a_amostra",
                "Os totais descrevem esta amostra e não estimam cobertura de mercado.",
                "Não há base para prometer cobertura total do mercado.",
            ),
            (
                "test_conclusoes_limitam_cobertura_a_amostra",
                "Os totais descrevem esta amostra e não estimam cobertura de mercado.",
                "100% das oportunidades do corpus têm uma identidade documentada.",
            ),
            (
                "test_conclusoes_limitam_cobertura_a_amostra",
                "Os totais descrevem esta amostra e não estimam cobertura de mercado.",
                "As conclusões valem somente para o conjunto observado. "
                "Uma cobertura integral do mercado não pode ser inferida daqui.",
            ),
            (
                "test_conclusoes_limitam_cobertura_a_amostra",
                "Os totais descrevem esta amostra e não estimam cobertura de mercado.",
                "Estes resultados valem exclusivamente para as páginas que examinamos "
                "e não permitem extrapolar para o mercado.",
            ),
            (
                "test_conclusoes_limitam_cobertura_a_amostra",
                "Os totais descrevem esta amostra e não estimam cobertura de mercado.",
                "Esta amostra, por si, não permite inferir a cobertura do GoJob no mercado.",
            ),
            (
                "test_rotulos_provem_das_publicacoes_e_precedem_comparacao_com_jobradar",
                "Rotulamos a partir das publicações, sem usar resultados, regras ou banco do JobRadar como oráculo.",
                "As classificações vieram das fontes primárias e são independentes do JobRadar. "
                "O JobRadar não foi a fonte da amostra.",
            ),
            (
                "test_rotulos_provem_das_publicacoes_e_precedem_comparacao_com_jobradar",
                "A comparação com o legado ocorreu depois da coleta.",
                "Não procuramos somente as vagas vistas nos alertas do JobRadar. "
                "A comparação com o legado não ocorreu antes da seleção. "
                "Depois da coleta, comparamos os resultados.",
            ),
            (
                "test_limites_distinguem_presenca_publica_de_afericao_operacional",
                "O retorno e o recall por adaptador também ficam `BLOCKED` sem capturas do radar reconciliadas por ID.",
                "O retorno e o recall por adaptador seguem bloqueados. "
                "Ainda falta cruzar as capturas do radar com os identificadores das publicações.",
            ),
            (
                "test_limites_distinguem_presenca_publica_de_afericao_operacional",
                "O retorno e o recall por adaptador também ficam `BLOCKED` sem capturas do radar reconciliadas por ID.",
                "O retorno e o recall dos coletores seguem bloqueados até conciliar "
                "as capturas do radar com a edição do programa.",
            ),
            (
                "test_limites_distinguem_presenca_publica_de_afericao_operacional",
                "A tabela contabiliza apenas presença pública por rota na amostra manual.",
                "As contagens registram apenas as publicações observadas nas rotas do corpus.",
            ),
            (
                "test_limites_distinguem_presenca_publica_de_afericao_operacional",
                "Erro de DNS nas listagens.",
                "Erro de DNS nas listagens. As listagens ficaram sem devolver os dados solicitados.",
            ),
        )
        for teste, anterior, posterior in casos:
            with self.subTest(parafrase=posterior):
                self.verificar(teste, self.trocar(anterior, posterior), deve_passar=True)

    def test_janelas_rejeitam_substituicoes_de_id_e_aceitam_permutacoes(self):
        teste = "test_resumo_identifica_as_janelas_e_o_incremento_sobre_o_legado"
        original = "Icatu e Petros no RJ e Blip em remoto Brasil tinham janela pública vigente"
        for primeiro, segundo in permutations(("Icatu", "Petros")):
            frase = f"No RJ, {primeiro} e {segundo} estavam em período de inscrição. "
            frase += "Em remoto Brasil, a Blip tinha inscrições abertas"
            self.verificar(teste, self.trocar(original, frase), deve_passar=True)
        for nome in ("Icatu", "Petros", "Blip"):
            for substituto in ("NORSUL", "Sezzle", "AgeRio", "Zippi", "PRIO regular"):
                with self.subTest(vigente=nome, substituto=substituto):
                    self.verificar(
                        teste, self.trocar(original, original.replace(nome, substituto)),
                        deve_passar=False,
                    )
        invertida = "Icatu e Blip no RJ e Petros em remoto Brasil tinham janela pública vigente"
        self.verificar(teste, self.trocar(original, invertida), deve_passar=False)

        ancora = "Os totais descrevem esta amostra"
        for nome in ("Sezzle", "Quantum", "PRIO verão"):
            for afirmacao in (
                f"Ainda era possível se inscrever na {nome} em 26/11.",
                f"As inscrições da {nome} estavam abertas no corte.",
                f"A {nome} ainda estava recebendo candidaturas no corte.",
                f"A {nome} ainda tinha inscrições vigentes em 26/11.",
            ):
                for local in (ancora, "### Rótulos do corpus"):
                    with self.subTest(afirmacao=afirmacao, local=local):
                        self.verificar(
                            teste, self.trocar(local, f"{afirmacao}\n\n{local}"), deve_passar=False,
                        )

        parafrase = "As inscrições de Icatu e Petros no Rio de Janeiro e da Blip em remoto Brasil estavam abertas"
        self.verificar(teste, self.trocar(original, parafrase), deve_passar=True)
        for ressalva in (
            "As inscrições da Sezzle não estavam comprovadamente abertas no corte.",
            "A janela da PRIO verão esteve aberta antes do corte.",
            "A NORSUL tinha inscrições vigentes em 26/11 para Almoxarifado.",
            "A NORSUL tinha inscrições vigentes em 26/11 fora do recorte de TI.",
        ):
            local = "### Rótulos do corpus"
            self.verificar(teste, self.trocar(local, f"{ressalva}\n\n{local}"), deve_passar=True)
        for contradicao in (
            "A NORSUL tinha inscrições vigentes no recorte de TI em 26/11.",
            "A NORSUL estava entre as vagas de TI com janela vigente no corte.",
            "As inscrições da NORSUL não estavam abertas em 26/11.",
        ):
            for local in (ancora, "### Rótulos do corpus"):
                with self.subTest(contradicao=contradicao, local=local):
                    self.verificar(teste, self.trocar(local, f"{contradicao}\n\n{local}"), deve_passar=False)

    def test_credito_da_rota_rejeita_ids_incorretos_com_mesma_cardinalidade(self):
        teste = "test_atribuicoes_narradas_correspondem_as_rotas_por_id"
        casos = (
            ("Quantum e a Blip compõem", "Icatu e a Blip compõem"),
            ("Quantum e a Blip compõem", "Quantum e a AgeRio compõem"),
            ("Quantum e a Blip compõem", "Quantum e a Blip não compõem"),
            ("Quantum e a Blip compõem", "Quantum e a Blip não chegaram a compor"),
            ("Quantum é o único caso visível", "AgeRio é o único caso visível"),
            ("já incluem Petros e Icatu", "já incluem Sezzle e Icatu"),
            ("acrescentaria a Blip antes", "acrescentaria a Quantum antes"),
            ("acrescentaria a Blip antes", "não acrescentaria a Blip antes"),
            ("Icatu e Blip, já estariam", "Icatu e Quantum, já estariam"),
        )
        for original, alterado in casos:
            with self.subTest(atribuicao=alterado):
                self.verificar(teste, self.trocar(original, alterado), deve_passar=False)
        self.verificar(
            teste, self.trocar("Quantum e a Blip compõem", "Blip e a Quantum compõem"),
            deve_passar=True,
        )
        for ancora, ressalva in (
            (
                "Quantum e a Blip compõem o incremento no recorte alvo.",
                " A Icatu não compõe o incremento do Empregador no recorte alvo.",
            ),
            (
                "A rota Outros ATS e portais de seleção acrescentaria a Blip antes de Empregador.",
                " No recorte vigente, Empregador não acrescentaria a Blip.",
            ),
        ):
            with self.subTest(ressalva=ressalva):
                self.verificar(teste, self.trocar(ancora, ancora + ressalva), deve_passar=True)

    def test_credito_editorial_respeita_recorte_e_cenario_por_id(self):
        teste = "test_atribuicoes_narradas_correspondem_as_rotas_por_id"
        confirmadas = "- **Empregador.** Quantum e a Blip compõem o incremento no recorte alvo."
        condicional = "As Famílias do legado já incluem Petros e Icatu."
        casos = (
            (confirmadas, "No recorte alvo, o crédito incremental do Empregador pertence a {}.",
             ("Blip", "Quantum"), "Icatu"),
            (confirmadas, "Nos 25 casos observados, o crédito incremental do Empregador pertence a {}.",
             ("Blip", "Quantum", "BTG"), "Moove"),
            (confirmadas, "No recorte vigente, a contribuição adicional do Empregador é {}.",
             ("Blip",), "Petros"),
            (condicional, "No recorte alvo, a contribuição adicional do Empregador é {}.",
             ("Quantum",), "Blip"),
            (condicional, "Nos 25 casos observados, o crédito incremental do Empregador pertence a {}.",
             ("Quantum", "BTG"), "Blip"),
            (condicional, "No recorte vigente, a contribuição adicional de Outros ATS e portais de seleção é {}.",
             ("Blip",), "Icatu"),
        )
        for ancora, frase, ids_corretos, id_incorreto in casos:
            for ordem in permutations(ids_corretos):
                parafrase = frase.format(" e ".join(ordem))
                with self.subTest(parafrase=parafrase, condicional=ancora == condicional):
                    self.verificar(
                        teste, self.trocar(ancora, f"{ancora}\n\n{parafrase}"), deve_passar=True
                    )
            for id_correto in ids_corretos:
                trocados = tuple(id_incorreto if nome == id_correto else nome for nome in ids_corretos)
                contradicao = frase.format(" e ".join(trocados))
                with self.subTest(contradicao=contradicao, condicional=ancora == condicional):
                    self.verificar(
                        teste, self.trocar(ancora, f"{ancora}\n\n{contradicao}"), deve_passar=False
                    )

    def test_resumo_rejeita_creditos_indevidos_sobre_o_legado_com_ressalva_intacta(self):
        teste = "test_resumo_identifica_as_janelas_e_o_incremento_sobre_o_legado"
        trecho = "Os totais descrevem esta amostra"
        for contradicao in (
            "O Empregador acrescentou Blip e Icatu às famílias do legado.",
            "A Petros foi o único incremento sobre as famílias do legado.",
            "Blip e Quantum ficaram fora das famílias do legado.",
        ):
            with self.subTest(conclusao=contradicao):
                self.verificar(
                    teste, self.trocar(trecho, f"{contradicao} {trecho}"), deve_passar=False
                )
