"""Verifica a independência da descoberta e as trilhas obrigatórias do rollout."""

import json
import unittest
from graphlib import CycleError, TopologicalSorter
from pathlib import Path


BACKLOG = Path(__file__).resolve().parents[1] / "docs" / "BACKLOG.json"

# Trilhas preservadas pela Issue GoJob #16. Um atalho que mantenha o mesmo
# fecho transitivo ainda pode remover uma etapa obrigatória de uma trilha.
DEPENDENCIAS_OBRIGATORIAS = {
    "0.2.1": {"0.1.1", "0.1.2", "0.1.3"},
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


class DependenciasDaDescoberta(unittest.TestCase):
    def test_catalogo_separa_descoberta_e_preserva_caminhos_do_rollout(self):
        tarefas = json.loads(BACKLOG.read_text(encoding="utf-8"))["tasks"]
        por_id = {tarefa["id"]: tarefa for tarefa in tarefas}
        self.assertEqual(len(por_id), len(tarefas), "ID de EAP duplicado")

        grafo = {id_eap: tarefa["dependencies"] for id_eap, tarefa in por_id.items()}
        for id_eap, dependencias in grafo.items():
            self.assertIsInstance(dependencias, list, f"Dependências devem ser uma lista em {id_eap}")
            self.assertEqual(len(dependencias), len(set(dependencias)), f"Dependência repetida em {id_eap}")
            self.assertEqual(set(dependencias) - por_id.keys(), set(), f"Dependência órfã em {id_eap}")

        try:
            ordem = list(TopologicalSorter(grafo).static_order())
        except CycleError as erro:
            self.fail(f"Ciclo no catálogo de produto: {erro}")

        self.assertIn("0.2.2", por_id)
        self.assertIn("1.1.1", por_id)
        self.assertEqual(por_id["0.2.2"]["type"], "docs")
        self.assertEqual(set(grafo["0.2.2"]), {"0.1.1", "0.1.3"})
        self.assertEqual(set(grafo["1.1.1"]), {"0.2.2"})
        for id_eap, obrigatorias in DEPENDENCIAS_OBRIGATORIAS.items():
            with self.subTest(eap=id_eap):
                self.assertIn(id_eap, grafo)
                ausentes = obrigatorias - set(grafo[id_eap])
                self.assertFalse(ausentes, f"Dependências obrigatórias ausentes: {sorted(ausentes)}")

        antecedentes = {}
        for id_eap in ordem:
            imediatos = grafo[id_eap]
            antecedentes[id_eap] = set(imediatos).union(*(antecedentes[dep] for dep in imediatos))

        self.assertEqual(antecedentes["1.1.1"], {"0.1.1", "0.1.3", "0.2.2"})
