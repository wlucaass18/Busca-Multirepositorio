import argparse
import sys
from algoritmo import (
    buscar_ingenua,
    buscar_kmp,
    calcular_tabela_prefixos,
    mapear_ocorrencias,
    validar_padrao,
)
from repositorio import (
    ARQUIVO_CADASTRO,
    adicionar_repositorio,
    carregar_cadastro,
    listar_arquivos_textuais,
)


def executar_busca(
    padrao: str,
    algoritmo: str = "kmp",
    repositorios: list[dict] | None = None,
) -> dict: 
    validar_padrao(padrao)
    algoritmo = algoritmo.lower()
    if algoritmo not in ("kmp", "naive"):
        raise ValueError("Algoritmo inválido. Escolha 'kmp' ou 'naive'.")

    if repositorios is None:
        repositorios = carregar_cadastro()

    lps = []
    comp_preprocessamento = 0
    if algoritmo == "kmp":
        lps, comp_preprocessamento = calcular_tabela_prefixos(padrao)

    comp_busca_total = 0
    total_ocorrencias_geral = 0
    total_arquivos_pesquisados = 0
    total_arquivos_ignorados = 0
    resultados_por_repo = []

    for repo in repositorios:
        arquivos, ignorados = listar_arquivos_textuais(repo["caminho"])
        total_arquivos_ignorados += ignorados
        total_repo = 0
        arquivos_com_ocorrencia = []

        for rel_path, conteudo in arquivos:
            total_arquivos_pesquisados += 1
            if algoritmo == "kmp":
                indices, comp_arq = buscar_kmp(conteudo, padrao, lps)
            else:
                indices, comp_arq = buscar_ingenua(conteudo, padrao)

            comp_busca_total += comp_arq

            if indices:
                ocorrencias_mapeadas = mapear_ocorrencias(conteudo, indices)
                qtd_arq = len(ocorrencias_mapeadas)
                total_repo += qtd_arq
                total_ocorrencias_geral += qtd_arq
                arquivos_com_ocorrencia.append({
                    "arquivo": rel_path,
                    "total": qtd_arq,
                    "ocorrencias": ocorrencias_mapeadas,
                })

        resultados_por_repo.append({
            "id": repo["id"],
            "total": total_repo,
            "arquivos": arquivos_com_ocorrencia,
        })

    return {
        "padrao": padrao,
        "algoritmo": algoritmo,
        "resultados_repositorios": resultados_por_repo,
        "total_geral": total_ocorrencias_geral,
        "arquivos_pesquisados": total_arquivos_pesquisados,
        "arquivos_ignorados": total_arquivos_ignorados,
        "comparacoes_preprocessamento": comp_preprocessamento,
        "comparacoes_busca": comp_busca_total,
        "comparacoes_totais": comp_preprocessamento + comp_busca_total,
    }

#formata os resultados segundo o contrato de busca
def imprimir_resultado_busca(relatorio: dict) -> None: 
    for repo in relatorio["resultados_repositorios"]:
        for arq in repo["arquivos"]:
            for oc in arq["ocorrencias"]:
                print(f"{repo['id']}: {arq['arquivo']}:{oc['linha']}:{oc['coluna']}: {oc['conteudo']}")
            print(f"Total {arq['arquivo']}: {arq['total']}")
        print(f"Total {repo['id']}: {repo['total']}")

    print(f"Total geral: {relatorio['total_geral']}")
    print(f"Arquivos pesquisados: {relatorio['arquivos_pesquisados']}")
    print(f"Arquivos ignorados: {relatorio['arquivos_ignorados']}")
    print(f"Comparacoes (pre-processamento): {relatorio['comparacoes_preprocessamento']}")
    print(f"Comparacoes (busca): {relatorio['comparacoes_busca']}")
    print(f"Comparacoes (total): {relatorio['comparacoes_totais']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Motor de busca em código-fonte de múltiplos repositórios.")
    subparsers = parser.add_subparsers(dest="comando", required=True)

    #adicionar repositório
    parser_add = subparsers.add_parser("add", help="Cadastra e clona um repositório público do GitHub.")
    parser_add.add_argument("url", help="URL do repositório (ex: https://github.com/pallets/flask)")

    #listar repositórios
    subparsers.add_parser("list", help="Lista os repositórios cadastrados.")

    #procurar padrão
    parser_search = subparsers.add_parser("search", help="Busca um padrão nos repositórios cadastrados.")
    parser_search.add_argument("padrao", help="Cadeia literal a ser pesquisada.")
    parser_search.add_argument(
        "--algorithm",
        choices=["kmp", "naive"],
        default="kmp",
        help="Algoritmo de busca: kmp ou naive (padrão: kmp).",
    )

    args = parser.parse_args()

    try:
        if args.comando == "add":
            repo = adicionar_repositorio(args.url)
            print(f"Repositório '{repo['id']}' cadastrado com sucesso (commit: {repo['commit']}).")

        elif args.comando == "list":
            repos = carregar_cadastro(ARQUIVO_CADASTRO)
            if not repos:
                print("Nenhum repositório cadastrado.")
            else:
                for r in repos:
                    print(f"- {r['id']} | URL: {r['url']} | Commit: {r['commit']} | Pasta: {r['caminho']}")

        elif args.comando == "search":
            relatorio = executar_busca(args.padrao, args.algorithm)
            imprimir_resultado_busca(relatorio)

    except (ValueError, RuntimeError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()