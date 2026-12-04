from busca import executar_busca
from repositorio import carregar_cadastro, listar_arquivos_textuais

#calcula arquivos pesquisados, ignorados e tamanho N (em caracteres) de cada repo.
def calcular_estatisticas_repos(repositorios: list[dict]) -> list[dict]:    
    estatisticas = []
    for repo in repositorios:
        arquivos, ignorados = listar_arquivos_textuais(repo["caminho"])
        total_chars = sum(len(conteudo) for _, conteudo in arquivos)
        estatisticas.append({
            "repo": repo,
            "arquivos_pesquisados": len(arquivos),
            "arquivos_ignorados": ignorados,
            "tamanho_N": total_chars,
        })
    return estatisticas

#executa KMP e a Busca Ingênua sobre um conjunto de repositórios e imprime as métricas.
def rodar_comparacao(nome_serie: str, repos: list[dict], padroes: list[tuple[str, str]]) -> None: 
    arquivos_totais = 0
    tamanho_N = 0
    for r in repos:
        arqs, _ = listar_arquivos_textuais(r["caminho"])
        arquivos_totais += len(arqs)
        tamanho_N += sum(len(c) for _, c in arqs)

    print(f"\n {nome_serie} | Repos: {len(repos)} | Arquivos (k): {arquivos_totais} | Corpus (N): {tamanho_N} chars ")
    cabecalho = (
        f"{'Tipo':<10} | {'Padrao':<30} | {'m':>2} | {'Ocorr(z)':>8} | "
        f"{'Naive Comp':>11} | {'KMP Prep':>8} | {'KMP Busca':>10} | {'KMP Total':>10} | {'Igual?':<6}"
    )
    print(cabecalho)
    print("-" * len(cabecalho))

    for tipo, padrao in padroes:
        res_naive = executar_busca(padrao, "naive", repos)
        res_kmp = executar_busca(padrao, "kmp", repos)

        #verifica se o conjunto exato de ocorrências (arquivo, linha, coluna) é idêntico
        mesmo_conjunto = res_naive["resultados_repositorios"] == res_kmp["resultados_repositorios"]
        assert mesmo_conjunto, f"Divergência encontrada para o padrão '{padrao}'!"

        print(
            f"{tipo:<10} | {padrao:<30} | {len(padrao):>2} | {res_kmp['total_geral']:>8} | "
            f"{res_naive['comparacoes_totais']:>11} | {res_kmp['comparacoes_preprocessamento']:>8} | "
            f"{res_kmp['comparacoes_busca']:>10} | {res_kmp['comparacoes_totais']:>10} | "
            f"{'SIM' if mesmo_conjunto else 'NAO':<6}"
        )


def main() -> None:
    repos = carregar_cadastro()
    if len(repos) < 3:
        print("Cadastre pelo menos 3 repositórios com 'python busca.py add <url>' antes de rodar.")
        return

    print("1. METADADOS DOS REPOSITORIOS")
    stats = calcular_estatisticas_repos(repos)
    for s in stats:
        r = s["repo"]
        print(
            f"- {r['id']} | URL: {r['url']} | Commit: {r['commit']} | "
            f"Pesquisados: {s['arquivos_pesquisados']} | Ignorados: {s['arquivos_ignorados']} | "
            f"Tamanho: {s['tamanho_N']} caracteres"
        )

    # Série 1: Variando o tamanho do corpus N em 3 patamares (1 repo, 2 repos, 3 repos)
    padroes_serie_N = [
        ("Frequente", "return "),
        ("Raro", "Serializer"),
        ("Ausente", "algoritmo_kmp"),
    ]
    rodar_comparacao("SERIE 1A - Corpus Pequeno", repos[:1], padroes_serie_N)
    rodar_comparacao("SERIE 1B - Corpus Medio", repos[:2], padroes_serie_N)
    rodar_comparacao("SERIE 1C - Corpus Grande", repos[:3], padroes_serie_N)

    # Série 2: Variando o comprimento m do padrão (3 tamanhos por categoria) no corpus completo
    padroes_serie_m = [
        ("Frequente", "def"),                          # m = 3
        ("Frequente", "return "),                      # m = 7
        ("Frequente", "isinstance("),                  # m = 11
        ("Raro", "utf-8"),                             # m = 5
        ("Raro", "Serializer"),                        # m = 10
        ("Raro", "struct winsize"),                    # m = 14
        ("Ausente", "xyz"),                            # m = 3
        ("Ausente", "algoritmo_kmp"),                  # m = 13
        ("Ausente", "busca_multirepositorio_ufrpe"),   # m = 28
    ]
    rodar_comparacao("SERIE 2 - Variacao de m (Corpus Completo)", repos[:3], padroes_serie_m)


if __name__ == "__main__":
    main()