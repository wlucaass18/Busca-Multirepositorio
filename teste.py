import os
import subprocess
import tempfile
import unittest
from algoritmo import (
    buscar_ingenua,
    buscar_kmp,
    calcular_tabela_prefixos,
    mapear_ocorrencias,
)
from busca import executar_busca


class TestMotorBusca(unittest.TestCase):
    def assertAlgoritmosEquivalentes(self, texto: str, padrao: str, esperado: list[int]): #Garante que ingênuo e KMP retornam exatamente as mesmas posições.
        res_ingenua, comp_ing = buscar_ingenua(texto, padrao)
        lps, comp_prep = calcular_tabela_prefixos(padrao)
        res_kmp, comp_kmp = buscar_kmp(texto, padrao, lps)

        self.assertEqual(res_ingenua, esperado)
        self.assertEqual(res_kmp, esperado)
        self.assertEqual(res_ingenua, res_kmp)
        self.assertGreaterEqual(comp_ing, 0)
        self.assertGreaterEqual(comp_prep, 0)
        self.assertGreaterEqual(comp_kmp, 0)

    def test_texto_vazio_e_padrao_maior_que_texto(self):
        self.assertAlgoritmosEquivalentes("", "abc", [])
        self.assertAlgoritmosEquivalentes("ab", "abc", [])

    def test_padrao_vazio_ou_com_quebra_de_linha_rejeitado(self):
        with self.assertRaises(ValueError):
            buscar_ingenua("abc", "")
        with self.assertRaises(ValueError):
            calcular_tabela_prefixos("")
        with self.assertRaises(ValueError):
            executar_busca("", "kmp", [])
        with self.assertRaises(ValueError):
            executar_busca("linha1\nlinha2", "kmp", [])

    def test_padrao_igual_ao_texto_e_um_caractere(self):
        self.assertAlgoritmosEquivalentes("import os", "import os", [0])
        self.assertAlgoritmosEquivalentes("banana", "a", [1, 3, 5])

    def test_ocorrencias_sobrepostas(self):
        #exemplo: "ABA" em "ABABABA" -> colunas 1, 3 e 5 (índices 0, 2, 4)
        texto = "ABABABA"
        self.assertAlgoritmosEquivalentes(texto, "ABA", [0, 2, 4])

        mapeado = mapear_ocorrencias(texto, [0, 2, 4])
        self.assertEqual(
            mapeado,
            [
                {"linha": 1, "coluna": 1, "conteudo": "ABABABA"},
                {"linha": 1, "coluna": 3, "conteudo": "ABABABA"},
                {"linha": 1, "coluna": 5, "conteudo": "ABABABA"},
            ],
        )

    def test_prefixos_e_sufixos_repetidos(self):
        self.assertAlgoritmosEquivalentes("ABABDABABCABAB", "ABABCABAB", [5])
        self.assertAlgoritmosEquivalentes("AAAAA", "AAAA", [0, 1])

    def test_padrao_ausente_e_diferenca_de_caixa(self):
        self.assertAlgoritmosEquivalentes("import os\nimport sys", "Import", [])
        self.assertAlgoritmosEquivalentes("import os\nimport sys", "json", [])

    def test_espacos_pontuacao_e_caracteres_acentuados(self):
        texto = "linha 1\nfunção:ação_teste! fim"
        padrao = "ação_teste!"
        #"função:" tem 7 caracteres Unicode -> 'a' começa no índice 7 (coluna 8)
        indices, _ = buscar_ingenua(texto, padrao)
        mapeado = mapear_ocorrencias(texto, indices)
        self.assertEqual(
            mapeado,
            [{"linha": 2, "coluna": 8, "conteudo": "função:ação_teste! fim"}],
        )

    def test_arquivos_e_repositorios_distintos(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            repo1_dir = os.path.join(tmpdir, "repo1")
            repo2_dir = os.path.join(tmpdir, "repo2")
            os.makedirs(repo1_dir)
            os.makedirs(repo2_dir)

            #inicializa dois repositórios Git locais para testar git ls-files
            for rdir in (repo1_dir, repo2_dir):
                subprocess.run(["git", "init"], cwd=rdir, capture_output=True, check=True)
                subprocess.run(["git", "config", "user.email", "t@t.com"], cwd=rdir, check=True)
                subprocess.run(["git", "config", "user.name", "Teste"], cwd=rdir, check=True)

            #Repo 1: 2 arquivos válidos com ocorrências + 1 arquivo binário (ignorado)
            with open(os.path.join(repo1_dir, "a.py"), "w", encoding="utf-8") as f:
                f.write("import os\nprint('oi')\n")
            with open(os.path.join(repo1_dir, "b.py"), "w", encoding="utf-8") as f:
                f.write("# comentario\nimport os\n")
            with open(os.path.join(repo1_dir, "binario.dat"), "wb") as f:
                f.write(b"\xff\xfe\x00\x01")

            subprocess.run(["git", "add", "."], cwd=repo1_dir, check=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=repo1_dir, capture_output=True, check=True)

            #Repo 2: 1 arquivo válido sem ocorrências (total deve ser 0)
            with open(os.path.join(repo2_dir, "c.py"), "w", encoding="utf-8") as f:
                f.write("import sys\n")

            subprocess.run(["git", "add", "."], cwd=repo2_dir, check=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=repo2_dir, capture_output=True, check=True)

            repos = [
                {"id": "org/repo1", "url": "https://github.com/org/repo1", "caminho": repo1_dir, "commit": "1"},
                {"id": "org/repo2", "url": "https://github.com/org/repo2", "caminho": repo2_dir, "commit": "2"},
            ]

            rel_kmp = executar_busca("import os", "kmp", repos)
            rel_naive = executar_busca("import os", "naive", repos)

            #ambos os algoritmos devem encontrar exatamente os mesmos resultados
            self.assertEqual(rel_kmp["resultados_repositorios"], rel_naive["resultados_repositorios"])
            self.assertEqual(rel_kmp["total_geral"], 2)
            self.assertEqual(rel_kmp["arquivos_pesquisados"], 3)
            self.assertEqual(rel_kmp["arquivos_ignorados"], 1)
            self.assertEqual(rel_kmp["resultados_repositorios"][0]["total"], 2)
            self.assertEqual(rel_kmp["resultados_repositorios"][1]["total"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)