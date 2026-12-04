def validar_padrao(padrao: str) -> None: #regras do contrato
    if not padrao:
        raise ValueError("O padrão de busca não pode ser vazio.")
    if "\n" in padrao or "\r" in padrao:
        raise ValueError("O padrão de busca não pode conter quebras de linha.")


def calcular_tabela_prefixos(padrao: str) -> tuple[list[int], int]:
    validar_padrao(padrao)
    m = len(padrao)
    lps = [0] * m
    comprimento = 0
    i = 1
    comparacoes = 0

    while i < m:
        comparacoes += 1
        if padrao[i] == padrao[comprimento]:
            comprimento += 1
            lps[i] = comprimento
            i += 1
        else:
            if comprimento != 0:
                comprimento = lps[comprimento - 1]
            else:
                lps[i] = 0
                i += 1

    return lps, comparacoes

#busca ingenua = força bruta
def buscar_ingenua(texto: str, padrao: str) -> tuple[list[int], int]: 
    validar_padrao(padrao)
    n = len(texto)
    m = len(padrao)
    ocorrencias = []
    comparacoes = 0

    if m > n:
        return ocorrencias, comparacoes

    for i in range(n - m + 1):
        casou = True
        for j in range(m):
            comparacoes += 1
            if texto[i + j] != padrao[j]:
                casou = False
                break
        if casou:
            ocorrencias.append(i)

    return ocorrencias, comparacoes


def buscar_kmp(texto: str, padrao: str, lps: list[int]) -> tuple[list[int], int]:
    validar_padrao(padrao)
    n = len(texto)
    m = len(padrao)
    ocorrencias = []
    comparacoes = 0

    if m > n:
        return ocorrencias, comparacoes

    i = 0  #índice no texto
    j = 0  #índice no padrão

    while i < n:
        comparacoes += 1
        if texto[i] == padrao[j]:
            i += 1
            j += 1
            if j == m:
                ocorrencias.append(i - j)
                j = lps[j - 1]
        else:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1

    return ocorrencias, comparacoes


def mapear_ocorrencias(texto: str, indices: list[int]) -> list[dict]:
    if not indices:
        return []

    linhas = texto.splitlines(keepends=True)
    resultados = []
    idx_ocorrencia = 0
    total_ocorrencias = len(indices)
    offset_inicio_linha = 0

    for num_linha, linha_bruta in enumerate(linhas, start=1):
        offset_fim_linha = offset_inicio_linha + len(linha_bruta)
        conteudo_limpo = linha_bruta.rstrip("\r\n")

        while idx_ocorrencia < total_ocorrencias and indices[idx_ocorrencia] < offset_fim_linha:
            pos = indices[idx_ocorrencia]
            coluna = (pos - offset_inicio_linha) + 1
            resultados.append({
                "linha": num_linha,
                "coluna": coluna,
                "conteudo": conteudo_limpo,
            })
            idx_ocorrencia += 1

        if idx_ocorrencia >= total_ocorrencias:
            break

        offset_inicio_linha = offset_fim_linha

    return resultados