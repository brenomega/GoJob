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
    texto = re.sub(r"\[([^\]\n]+)\]\([^)\n]+\)", r"\1", texto)
    texto = texto.replace("`", "").replace("**", "")
    frases = re.split(r"(?<=[.!?;])\s+|\n\s*\n", texto.casefold())
    return [" ".join(frase.split()) for frase in frases]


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

    def test_limites_distinguem_presenca_publica_de_afericao_operacional(self):
        frases = frases_markdown(self.relatorio)
        oraculos = {
            "as duas listagens sem resposta":
                r"\blistagens\b.*\bgreenhouse\b.*\blever\b.*\bfalharam\b.*\bdns\b",
            "aferição das APIs bloqueada sem resposta HTTP":
                r"\baferição ao vivo\b.*\bapis\b.*\bblocked\b.*\bsem respostas? http\b",
            "retorno e recall bloqueados sem captura por ID":
                r"\bretorno e (?:o )?recall por (?:adaptador|coletor)\b.*"
                r"\bblocked\b.*\bsem capturas?\b.*\breconciliad\w+ por id\b",
            "tabela limitada à presença pública na amostra":
                r"\btabela\b.*\b(?:apenas|somente) presença pública por rota\b.*\bamostra\b",
        }
        for limite, oraculo in oraculos.items():
            with self.subTest(limite=limite):
                self.assertTrue(any(re.search(oraculo, frase) for frase in frases), limite)

        medicao = r"\b(?:recall|retorno|rendimento) por (?:adaptador|coletor)\b|\baferição ao vivo\b"
        confirmacao = (
            r"\b(?:(não)\s+)?(?:foi|foram|está|estão|ficou|ficaram)\s+"
            r"(?:medid|aferid|comprovad|validad|confirmad|verificad)[oa]s?\b"
        )
        for frase in frases:
            if re.search(medicao, frase):
                for afirmacao in re.finditer(confirmacao, frase):
                    self.assertIsNotNone(afirmacao[1], frase)

    def test_conclusoes_limitam_cobertura_a_amostra(self):
        resumo = frases_markdown(self.relatorio.split("\n## ", 1)[0])
        self.assertTrue(
            any(re.search(r"\b(?:totais|resultados|contagens|incidências)\b.*\bamostra\b", frase)
                for frase in resumo),
            "O resumo deve delimitar os resultados à amostra observada",
        )

        # A conclusão pode citar 100% ao negar uma promessa ou ao medir a própria amostra.
        alcance_total = re.compile(
            r"\b(?:"
            r"100\s*%\s+(?:do mercado|das (?:vagas|ofertas|oportunidades))\b"
            r"|cobertura\s+(?:integral|total|completa)\s+do mercado\b"
            r"|todo\s+o\s+mercado\b"
            r"|cobertura\s+(?:de|do)\s+mercado\s+(?:é de\s+)?100\s*%"
            r"|(?:cobre|abrange|mapeia|garante)\s+todas as (?:vagas|ofertas|oportunidades)\b"
            r")"
        )
        for frase in frases_markdown(self.relatorio):
            for total in alcance_total.finditer(frase):
                antes, depois = frase[:total.start()], frase[total.end():]
                antes = re.split(r"\b(?:mas|porém|contudo)\b", antes)[-1]
                negado = re.search(r"\bnão\b|\bsem (?:prometer|promessa)\b", antes)
                negado = negado or re.match(r"\s+não\b", depois)
                na_amostra = "mercado" not in total[0] and re.search(
                    r"^[^,;]*\b(?:da|desta|na|nesta) amostra\b", depois
                )
                self.assertTrue(negado or na_amostra, frase)

    def test_resumo_distingue_presenca_da_blip_de_exclusividade_da_rota(self):
        resumo = frases_markdown(self.relatorio.split("\n## ", 1)[0])
        presenca = r"\bcampanha\b.*\b(?:confirma|comprova) a presença\b.*\bempregador\b"
        self.assertTrue(
            any(re.search(presenca, frase) for frase in resumo),
            "O resumo deve registrar a presença da campanha na rota Empregador",
        )
        exclusividade = (
            r"\bexclusiv\w+\b|\b(?:apenas|só|somente)\s+(?:a rota|o empregador)\b"
            r"|\búnica rota\b"
        )
        certeza = (
            r"\b(?:(não)\s+)?(?:é|foi|está)\s+(?:exclusiv[oa]|a única rota)\b"
            r"|\bexclusividade\b[^,;]*?(?:(não)\s+)?(?:foi|está) confirmada\b"
        )
        ressalvas = []
        for frase in resumo:
            if not re.search(r"\b(?:empregador|blip|ada)\b", frase):
                continue
            if re.search(exclusividade, frase):
                for afirmacao in re.finditer(certeza, frase):
                    self.assertTrue(any(afirmacao.groups()), frase)
                self.assertRegex(
                    frase, r"\bem aberto\b|\b(?:pendente|indeterminad|condicionad)\w*\b"
                    r"|\bnão (?:confirmad\w+|se sabe)\b",
                )
                ressalvas.append(frase)
        self.assertRegex(" ".join(ressalvas), r"\b(?:card|ada)\b")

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
