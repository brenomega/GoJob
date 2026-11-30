"""Valida o catálogo de produto contra os requisitos da Issue GoJob #16."""

import json
import unittest
from graphlib import CycleError, TopologicalSorter
from pathlib import Path


BACKLOG = Path(__file__).resolve().parents[1] / "docs" / "BACKLOG.json"

# Arestas da base bca5ca4, mais a inclusão e a troca exigidas na Issue #16.
# Preservar as arestas diretas impede atalhos que deixam os fechos iguais.
DEPENDENCIAS_DIRETAS = {
    "0.1.1": set(),
    "0.1.2": set(),
    "0.1.3": set(),
    "0.2.1": {"0.1.1", "0.1.2", "0.1.3"},
    "0.2.2": {"0.1.1", "0.1.3"},
    "1.1.1": {"0.2.2"},
    "1.2.1": {"1.1.1"},
    "1.3.1": {"1.1.1"},
    "2.1.1": {"0.2.1"},
    "2.2.1": {"2.1.1"},
    "2.3.1": {"2.1.1"},
    "3.1.1": {"0.1.2", "2.3.1"},
    "3.2.1": {"3.1.1", "2.2.1"},
    "3.3.1": {"3.1.1"},
    "4.1.1": {"3.3.1"},
    "4.2.1": {"1.2.1", "1.3.1", "3.2.1", "3.3.1", "4.1.1"},
}
ANTECEDENTES_DO_SPIKE = {"0.1.1", "0.1.2", "0.1.3", "0.2.1", "2.1.1", "2.3.1"}
ANTECEDENTES_ORIGINAIS_DO_ROLLOUT = ANTECEDENTES_DO_SPIKE | {
    "1.1.1", "1.2.1", "1.3.1", "2.2.1", "3.1.1", "3.2.1", "3.3.1", "4.1.1",
}


class DependenciasDaDescoberta(unittest.TestCase):
    def test_catalogo_separa_descoberta_e_preserva_caminhos_do_rollout(self):
        tarefas = json.loads(BACKLOG.read_text(encoding="utf-8"))["tasks"]
        por_id = {tarefa["id"]: tarefa for tarefa in tarefas}
        self.assertEqual(len(por_id), len(tarefas), "ID de EAP duplicado")
        self.assertCountEqual(por_id.keys(), DEPENDENCIAS_DIRETAS.keys(), "Escopo da EAP 90.540")

        grafo = {id_eap: tarefa["dependencies"] for id_eap, tarefa in por_id.items()}
        for id_eap, dependencias in grafo.items():
            self.assertIsInstance(dependencias, list, f"Dependências devem ser uma lista em {id_eap}")
            self.assertEqual(len(dependencias), len(set(dependencias)), f"Dependência repetida em {id_eap}")
            self.assertEqual(set(dependencias) - por_id.keys(), set(), f"Dependência órfã em {id_eap}")

        try:
            ordem = list(TopologicalSorter(grafo).static_order())
        except CycleError as erro:
            self.fail(f"Ciclo no catálogo de produto: {erro}")

        self.assertEqual(por_id["0.2.2"]["type"], "docs")
        for id_eap, esperado in DEPENDENCIAS_DIRETAS.items():
            with self.subTest(eap=id_eap):
                self.assertEqual(set(grafo[id_eap]), esperado)

        antecedentes = {}
        for id_eap in ordem:
            imediatos = grafo[id_eap]
            antecedentes[id_eap] = set(imediatos).union(*(antecedentes[dep] for dep in imediatos))

        self.assertEqual(antecedentes["1.1.1"], {"0.1.1", "0.1.3", "0.2.2"})
        self.assertEqual(antecedentes["3.1.1"], ANTECEDENTES_DO_SPIKE)
        self.assertEqual(antecedentes["4.2.1"], ANTECEDENTES_ORIGINAIS_DO_ROLLOUT | {"0.2.2"})
