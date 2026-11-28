"""Aceitação do corpus editorial da EAP 0.1.3, com corte em 26/11/2026."""

import csv
import re
import unittest
from datetime import date
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit


DOCS = Path(__file__).resolve().parents[1] / "docs"
CORTE = date(2026, 11, 26)
BLIP = "blip-tech-ai-2027"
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
    "norsul-12924593": {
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


def incidencias(ids_por_rota, recortes):
    resultado = {}
    for descricao, ids in recortes.items():
        por_rota = {rota: ids & publicacoes for rota, publicacoes in ids_por_rota.items()}
        anteriores = set()
        metricas = {}
        for rota, visiveis in por_rota.items():
            outras = set().union(*(
                publicacoes for nome, publicacoes in por_rota.items() if nome != rota
            ))
            metricas[rota] = (
                len(visiveis), len(visiveis - anteriores), len(visiveis - outras)
            )
            anteriores.update(visiveis)
        resultado[descricao] = metricas
    return resultado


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
            r"|,?\s+e\s+(?=(?:o|a|os|as)\s+(?:gojob|radar|amostra|totais|"
            r"coletor(?:es)?|blip|ada)\b|(?:cobre|abrange|garante|mapeia|detecta|"
            r"encontra|captura)\b))",
            frase,
        )


def falta_reconciliacao(frase):
    """A medição depende de casar as capturas com ofertas por ID ou edição."""
    if not re.search(r"\b(?:capturas?|registros?|resultados do radar)\b", frase):
        return False
    if not re.search(r"\b(?:ids?|identificador(?:es)?|ediç(?:ão|ões))\b", frase):
        return False
    return bool(re.search(
        r"\b(?:sem|falt[aâ]\w*|ausência|nenhuma|não (?:há|houve|temos)|"
        r"até(?: que)?|enquanto não)\b[^.;]*"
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
        casos = {
            "norsul-12924593": {"area": "FORA_TI"},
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
                "situacao": "ENCERRADA", "prazo_inscricao": "2026-03-18",
            },
            "bcb-pepp-2026-2-rj": {
                "tipo": "POS_GRADUACAO", "geografia": "RJ", "modalidade": "CONDICIONAL",
                "situacao": "ENCERRADA", "prazo_inscricao": "2026-11-13",
            },
            "gaudium-12884181": {"modalidade": "REMOTA", "geografia": "INDETERMINADA"},
            "ccee-12665402": {"modalidade": "CONFLITO", "geografia": "INDETERMINADA"},
            "tenda-estagio-2027": {"area": "TRILHA_TI", "geografia": "FORA_ESCOPO"},
            "sezzle-7541130003": {"situacao": "INDETERMINADA", "geografia": "REMOTO_BR"},
            "quantum-estagio-produtos": {"modalidade": "INDETERMINADA", "geografia": "RJ"},
        }
        for id_vaga, campos in casos.items():
            with self.subTest(id=id_vaga):
                self.assertEqual({campo: self.por_id[id_vaga][campo] for campo in campos}, campos)

        # A listagem externa associa ao mesmo ID um endereço e uma cidade em conflito.
        evidencia_bcb = self.por_id["bcb-pepp-2026-2-rj"]["evidencia"]
        for fato in ("326670", "Av. Paulista", "Brasília"):
            self.assertIn(fato, evidencia_bcb)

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
        for oracao in oracoes(frases_markdown(self.relatorio)):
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
        listagens = r"\b(?:listage(?:m|ns)|endpoints?|apis?|consultas?|gets?|revalidação)\b"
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
                r"\b(?:tabela|incidências|contagens)\b", r"\bpresença pública\b",
                r"\b(?:por|das) rotas?\b", r"\bamostra\b",
            ),
        }
        for limite, sinais in oraculos.items():
            with self.subTest(limite=limite):
                self.assertTrue(
                    any(all(re.search(sinal, frase) for sinal in sinais) for frase in frases),
                    limite,
                )
        self.assertTrue(
            any(re.search(status_bloqueado, frase) and falta_reconciliacao(frase)
                for frase in frases),
            "O bloqueio da medição depende da ausência de capturas reconciliadas por ID ou edição",
        )

        # Estados observados da medição, em qualquer seção. Referências à
        # metodologia ou à medição futura não afirmam um resultado.
        retorno = rf"\b(?:retorno|rendimento|cobertura)\b(?=[^.;]*{operacao})"
        metrica = rf"(?:\brecall\b|{retorno})"
        portal = r"\b(?:greenhouse|lever|dessas apis)\b"
        realizada = (
            r"(?:medid|aferid|comprovad|validad|confirmad|verificad|calculad|"
            r"concluíd|demonstrad|apurad|mensurad|quantificad|bem-sucedid|"
            r"testad|exercitad)[oa]s?\b|\b(?:confiáve(?:l|is)|funciona(?:l|is)|"
            r"operaciona(?:l|is))\b"
        )
        numero = r"(?:\d+(?:[,.]\d+)?\s*%|\d+\s*/\s*\d+\b|cem por cento\b)"
        resultado_numerico = (
            rf"{numero}\s+(?:de\s+)?{metrica}"
            rf"|{metrica}[^.:;]{{0,85}}?(?::|=|\bde|\bem|\batingi\w*|"
            rf"\balcanç\w*|\bcheg\w* a)\s*{numero}"
            rf"|{retorno}[^.;]{{0,65}}?\b(?:de|em)\s+\d+\s+(?:ids?|vagas?|oportunidades?)\b"
        )
        resultado_observado = (
            r"\b(?:[eé]|são|foi|foram|está|estão|ficou|ficaram|mostrou-se|mostraram-se|"
            rf"permanece\w*)\s+(?:(?:já|também|plenamente)\s+)*(?:{realizada})"
            r"|\b(?:respond\w*|retorn\w*)\s+(?:com\s+)?http 2\d\d\b"
            r"|\b(?:comprovamos|medimos|aferimos|validamos|verificamos|confirmamos|"
            r"calculamos|obteve|obtivemos|atingiu|atingiram|alcançou|alcançaram|"
            r"registrou|demonstrou|funcionou|funcionaram)\b"
            r"|\b(?:com sucesso|com confiabilidade|sem falhas|em produção)\b"
            r"|\b(?:coleta|consulta) confiável\b"
        )
        negado = (
            r"\b(?:não|nunca|sem (?:evidência|prova|confirmar)|"
            r"(?:se|quando) (?:for(?:em)?|vier(?:em) a ser)|"
            r"ainda (?:por|a))\b[^,.;]*$"
        )

        # Na matriz, o nome dos portais pode estar só na primeira coluna.
        _, matriz = self.ler_tabela_markdown("## Lacunas e custo de manutenção")
        lacunas_ats = [frase for fonte, lacuna, _ in matriz if re.search(portal, fonte.casefold())
                       for frase in frases_markdown(lacuna)]
        contextos = [(oracao, bool(re.search(portal, oracao)))
                     for oracao in oracoes(frases)]
        contextos += [(oracao, True) for oracao in oracoes(lacunas_ats)]
        for oracao, fala_dos_portais in contextos:
            fala_de_api = fala_dos_portais and re.search(listagens, oracao)
            fala_de_medicao = re.search(metrica, oracao) or re.search(
                r"\b(?:aferição|verificação|validação) ao vivo\b", oracao
            )
            if not (fala_de_api or fala_de_medicao):
                continue
            for afirmacao in re.finditer(resultado_observado, oracao):
                self.assertRegex(oracao[:afirmacao.start()], negado, oracao)
            for afirmacao in re.finditer(resultado_numerico, oracao):
                antes = oracao[:afirmacao.start()]
                self.assertRegex(antes, negado, oracao)

    def test_conclusoes_limitam_cobertura_a_amostra(self):
        resumo = frases_markdown(self.relatorio.split("\n## ", 1)[0])
        escopo = r"\b(?:amostra|corpus|(?:ids|casos|registros) (?:auditados|observados|examinados))\b"
        self.assertTrue(
            any(re.search(r"\b(?:totais|resultados|contagens|incidências|registros|casos)\b", frase)
                and re.search(escopo, frase)
                for frase in resumo),
            "O resumo deve delimitar os resultados à amostra observada",
        )

        percentual = r"(?:100(?:[,.]0+)?\s*%|cem por cento)"
        oportunidades = r"(?:vagas?|ofertas?|oportunidades?)"
        amplitude = rf"(?:integral\w*|total\w*|complet[ao]\w*|{percentual})"
        captacao = r"(?:cobr\w*|abrang\w*|mape\w*|encontr\w*|captur\w*|detect\w*|list\w*|monitora\w*)"
        universo = (
            rf"\btodo (?:o )?mercado\b|\bmercado\b[^,.;]{{0,45}}?\b(?:inteiro|integral|todo)\b"
            rf"|\b(?:{percentual} (?:de |da[os]? )?|todas? a?s? |cada )\s*{oportunidades}\b"
        )
        cobertura_total = (
            rf"(?:\bcobertura\b|\b{captacao}\b)[^,.;]{{0,65}}?\b{amplitude}(?!\w)"
            rf"|\b{amplitude}(?!\w)[^,.;]{{0,35}}?\b(?:cobertura|mercado)\b"
            rf"|\bmercado\b[^,.;]{{0,45}}?\b{amplitude}(?!\w)"
            rf"|{universo}"
        )
        perda = (
            r"(?:escap\w*|passa despercebid\w*|fic\w* (?:de|para) fora|"
            r"deix\w* de (?:ser )?\w+|[ée] perdid\w*)"
        )
        promessa_por_ausencia = (
            rf"\b(?:nenhuma?|zero|nem uma)\s+(?:das )?{oportunidades}\b[^,.;]{{0,60}}?\b{perda}\b"
            rf"|\bnão\s+{perda}\s+(?:nenhuma )?{oportunidades}\b"
            rf"|\bsem (?:perder|deixar de \w+) (?:nenhuma |uma só )?{oportunidades}\b"
        )
        nega_antes = (
            r"\b(?:não\b(?! (?:só|apenas|somente)\b)|jamais\b|é impossível\b|"
            r"sem (?:demonstrar|garantir|prometer|estimar|alegar|afirmar|"
            r"(?:garantia|promessa|estimativa|base) (?:de|para))\b)[^,.;]*$"
        )
        nega_depois = (
            r"^[^,.;]*?\bnão (?:é|foi|pode ser|constitui) (?:garantid\w*|prometid\w*|"
            r"estimad\w*|medid\w*|demonstrad\w*|inferid\w*|comprovad\w*|(?:uma )?promessa)\b"
        )
        for oracao in oracoes(frases_markdown(self.relatorio)):
            mercado = re.search(r"\bmercado\b", oracao)
            for promessa in re.finditer(rf"{promessa_por_ausencia}|{cobertura_total}", oracao):
                antes, depois = oracao[:promessa.start()], oracao[promessa.end():]
                na_amostra = (
                    re.search(rf"\b(?:na|no|nesta|neste|entre os)\s+{escopo}[^,]*,\s*$", antes)
                    or re.search(rf"^[^,.;]{{0,45}}\b(?:na|no|nesta|neste|da|do|desta|deste)\s+{escopo}", depois)
                )
                self.assertTrue(
                    (na_amostra and not mercado)
                    or re.search(nega_antes, antes) or re.match(nega_depois, depois),
                    oracao,
                )

    def test_resumo_distingue_presenca_da_blip_de_exclusividade_da_rota(self):
        resumo = frases_markdown(self.relatorio.split("\n## ", 1)[0])
        casos_vigentes = VIGENTES.keys()
        no_legado = {
            id_vaga for id_vaga in casos_vigentes
            if "fonte_legado" in PUBLICACOES_VERIFICADAS[id_vaga]
        }
        self.assertEqual(casos_vigentes - no_legado, {BLIP})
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
        self.assertRegex(
            condicional,
            r"vincule o card à campanha `estagio\.blip\.ai` ou ao identificador"
            r" de inscrição `estagio-ia-first-blip`[^.\n]*\bpresença do card em 26/11\b",
        )
        self.assertRegex(
            condicional,
            rf"Se o vínculo e a data forem confirmados, [^.\n]*`{BLIP}`[^.\n]*"
            r"Outros ATS e portais de seleção[^.\n]*mesmo ID em Empregador",
        )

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
        ids_por_rota = {
            rota: {
                id_vaga for id_vaga, fontes in PUBLICACOES_VERIFICADAS.items()
                if ROTAS[rota] in fontes
            }
            for rota in ordem
        }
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
            rota_ada = "Outros ATS e portais de seleção"
            com_ada = {**ids_por_rota, rota_ada: ids_por_rota[rota_ada] | {BLIP}}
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
