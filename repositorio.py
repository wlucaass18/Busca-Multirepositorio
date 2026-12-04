import json
import os
import shutil
import subprocess
from urllib.parse import urlparse

ARQUIVO_CADASTRO = "cadastro.json"
PASTA_REPOSITORIOS = "repositorios"

#extrai 'proprietario/nome' de uma URL pública do GitHub.
def extrair_id_repositorio(url: str) -> str: 
    url_limpa = url.strip().rstrip("/")
    if url_limpa.endswith(".git"):
        url_limpa = url_limpa[:-4]

    parsed = urlparse(url_limpa)
    partes = [p for p in parsed.path.split("/") if p]

    if parsed.scheme not in ("http", "https") or parsed.netloc.lower() != "github.com" or len(partes) != 2:
        raise ValueError("URL inválida. Use o formato: https://github.com/proprietario/repositorio")

    return f"{partes[0]}/{partes[1]}"

#lê a lista de repositórios cadastrados do arquivo json
def carregar_cadastro(caminho_cadastro: str = ARQUIVO_CADASTRO) -> list[dict]:
    
    if not os.path.exists(caminho_cadastro):
        return []
    try:
        with open(caminho_cadastro, "r", encoding="utf-8") as f:
            dados = json.load(f)
            return dados if isinstance(dados, list) else []
    except (json.JSONDecodeError, OSError):
        return []

#salva a lista de repositórios cadastrados de forma segura
def salvar_cadastro(repositorios: list[dict], caminho_cadastro: str = ARQUIVO_CADASTRO) -> None:    
    with open(caminho_cadastro, "w", encoding="utf-8") as f:
        json.dump(repositorios, f, indent=2, ensure_ascii=False)

#obtém o hash do commit atual do repositório clonado
def obter_commit_atual(caminho_local: str) -> str: 
    res = subprocess.run(
        ["git", "-C", caminho_local, "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
    )
    return res.stdout.strip() if res.returncode == 0 else "desconhecido"

#clona um repositório público com --depth 1 e salva no cadastro
def adicionar_repositorio(
    url: str,
    caminho_cadastro: str = ARQUIVO_CADASTRO,
    pasta_base: str = PASTA_REPOSITORIOS,
) -> dict: 
    repo_id = extrair_id_repositorio(url)
    repositorios = carregar_cadastro(caminho_cadastro)

    for repo in repositorios:
        if repo["id"].lower() == repo_id.lower():
            raise ValueError(f"O repositório '{repo_id}' já está cadastrado.")

    os.makedirs(pasta_base, exist_ok=True)
    nome_pasta = repo_id.replace("/", "__")
    destino = os.path.join(pasta_base, nome_pasta)

    if os.path.exists(destino):
        shutil.rmtree(destino, ignore_errors=True)

    resultado = subprocess.run(
        ["git", "clone", "--depth", "1", url, destino],
        capture_output=True,
        text=True,
    )

    if resultado.returncode != 0:
        if os.path.exists(destino):
            shutil.rmtree(destino, ignore_errors=True)
        erro = resultado.stderr.strip() or "Falha desconhecida ao executar git clone."
        raise RuntimeError(f"Erro ao clonar '{repo_id}': {erro}")

    commit = obter_commit_atual(destino)
    novo_repo = {
        "id": repo_id,
        "url": url.strip(),
        "caminho": destino,
        "commit": commit,
    }
    repositorios.append(novo_repo)
    salvar_cadastro(repositorios, caminho_cadastro)
    return novo_repo


def listar_arquivos_textuais(caminho_local: str) -> tuple[list[tuple[str, str]], int]:
    if not os.path.isdir(caminho_local):
        return [], 0

    res = subprocess.run(
        ["git", "-C", caminho_local, "ls-files", "-z"],
        capture_output=True,
    )
    if res.returncode != 0:
        return [], 0

    caminhos_brutos = [p.decode("utf-8", errors="surrogateescape") for p in res.stdout.split(b"\x00") if p]
    arquivos_validos = []
    ignorados = 0

    for rel_path in caminhos_brutos:
        caminho_completo = os.path.join(caminho_local, rel_path.replace("/", os.sep))

        #não seguir links simbólicos e verificar se é arquivo regular
        if os.path.islink(caminho_completo) or not os.path.isfile(caminho_completo):
            ignorados += 1
            continue

        try:
            with open(caminho_completo, "r", encoding="utf-8") as f:
                conteudo = f.read()
            #arquivos com byte nulo são tratados como binários
            if "\x00" in conteudo:
                ignorados += 1
                continue
            arquivos_validos.append((rel_path.replace("\\", "/"), conteudo))
        except (UnicodeDecodeError, OSError):
            ignorados += 1

    return arquivos_validos, ignorados