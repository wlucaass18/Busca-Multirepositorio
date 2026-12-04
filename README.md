# Busca Multirrepositório (Algoritmo KMP)

Motor de busca textual em linha de comando para múltiplos repositórios Git locais, implementado em Python utilizando apenas a biblioteca padrão. O projeto compara o algoritmo **Knuth-Morris-Pratt (KMP)** com a **busca ingênua** por meio da contagem de comparações de caracteres.

Trabalho desenvolvido para a disciplina de **Algoritmos e Estruturas de Dados (UFRPE)** — Aluno: Wendel Lucas Oliveira Freitas.

## Requisitos

- **Python 3** (apenas biblioteca padrão, sem dependências externas)
- **Git** instalado e disponível no terminal (`git clone` e `git ls-files`)

## Estrutura do Projeto

- `algoritmo.py`: validação do padrão de busca, construção da tabela de prefixos (LPS), implementação da busca ingênua e do KMP (com contagem de comparações) e mapeamento de índices para linha e coluna.
- `repositorio.py`: gerenciamento do cadastro persistente em `cadastro.json`, clonagem dos repositórios públicos em `repositorios/` e filtragem de arquivos textuais UTF-8 versionados.
- `busca.py`: interface de linha de comando (`add`, `list` e `search`) que pré-processa o padrão uma única vez e reutiliza a tabela LPS em todo o corpus.
- `teste.py`: testes unitários automatizados (`unittest`) validando casos de borda e a equivalência entre os resultados do KMP e da busca ingênua.
- `experimento.py`: script utilizado para executar as séries experimentais e coletar as métricas de comparação do relatório técnico.

## Como Usar

### 1. Cadastrar um repositório público do GitHub
```bash
python busca.py add [https://github.com/antirez/kilo](https://github.com/antirez/kilo)
