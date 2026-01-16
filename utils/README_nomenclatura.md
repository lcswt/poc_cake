# Sistema de Validação de Nomenclatura

Este sistema implementa validação automática de nomenclatura em português brasileiro para o projeto POC Fábrica de Bolos ML.

## Funcionalidades

### ✅ Validação Automática

- Detecção de termos em inglês
- Verificação de padrões snake_case e PascalCase
- Validação de tamanhos de nomes
- Verificação de consistência com padrões do projeto

### 🔧 Correção Automática

- Sugestões de tradução para português
- Correção de formatos (snake_case, PascalCase)
- Geração de scripts de correção

### 📊 Relatórios Detalhados

- Estatísticas de conformidade
- Violações organizadas por tipo e arquivo
- Relatórios em formato texto

### 🔄 Integração com Workflow

- Hooks do Git para validação automática
- Integração com CI/CD pipelines
- Validação de arquivos modificados

## Como Usar

### 1. Validação Básica

```bash
# Validar projeto completo
python scripts/executar_validacao_nomenclatura.py

# Validar com relatório detalhado
python scripts/executar_validacao_nomenclatura.py --relatorio

# Validar com informações detalhadas
python scripts/executar_validacao_nomenclatura.py --verbose --relatorio
```

### 2. Validação de Arquivos Específicos

```python
from utils.validacao_nomenclatura import ValidadorNomenclatura

validador = ValidadorNomenclatura()

# Validar um arquivo
violacoes = validador.analisar_arquivo_python("meu_arquivo.py")

# Validar um diretório
violacoes_por_arquivo = validador.validar_diretorio("scripts/")
```

### 3. Verificação de Nomes Individuais

```python
from utils.validacao_nomenclatura import verificar_nome_portugues, sugerir_nome_portugues

# Verificar se um nome está em português
eh_portugues = verificar_nome_portugues("dados_vendas")  # True
eh_portugues = verificar_nome_portugues("file_path")     # False

# Sugerir tradução
sugestao = sugerir_nome_portugues("file_path")  # "arquivo_caminho"
```

### 4. Correção Automática

```python
from utils.correcao_nomenclatura import corrigir_nome_automatico

# Corrigir nomes automaticamente
nome_corrigido = corrigir_nome_automatico("file_path", "variavel")     # "arquivo_caminho"
nome_corrigido = corrigir_nome_automatico("process_data", "funcao")    # "processar_dados"
nome_corrigido = corrigir_nome_automatico("DataProcessor", "classe")   # "DadosProcessador"
```

### 5. Integração com Git

```bash
# Instalar hooks do Git
python scripts/integrar_validacao_nomenclatura.py --install-hooks

# Validar apenas arquivos modificados
python scripts/integrar_validacao_nomenclatura.py --modified-only

# Executar como pre-commit hook
python scripts/integrar_validacao_nomenclatura.py --pre-commit
```

## Configuração

### Arquivo de Configuração

Crie um arquivo `configuracao_nomenclatura.json` para personalizar as regras:

```json
{
  "tamanho_min_nome": 2,
  "tamanho_max_nome": 50,
  "verificar_termos_ingles": true,
  "termos_ingles_permitidos": ["id", "url", "api", "json", "csv"],
  "prefixos_classes_aceitos": ["Gerador", "Validador", "Processador"],
  "prefixos_funcoes_aceitos": ["gerar", "validar", "processar"]
}
```

### Gerar Configuração de Exemplo

```bash
python utils/configuracao_nomenclatura.py
```

## Tipos de Violações

### 🔴 Críticas

- **palavra_reservada**: Uso de palavras reservadas do Python
- **caracteres_invalidos**: Caracteres não permitidos em nomes

### 🟡 Altas

- **termo_ingles**: Termos em inglês detectados
- **formato_incorreto**: Formato não conforme (snake_case, PascalCase)

### 🟠 Médias

- **nome_muito_curto**: Nomes com menos de 2 caracteres
- **nome_muito_longo**: Nomes com mais de 50 caracteres

### 🟢 Baixas

- **inconsistencia_padrao**: Não segue padrões específicos do projeto

## Padrões de Nomenclatura

### Variáveis e Funções (snake_case)

```python
# ✅ Correto
dados_vendas = []
configuracao_sistema = {}
gerar_relatorio()
processar_dados()

# ❌ Incorreto
fileData = []
user_input = {}
processData()
generateReport()
```

### Classes (PascalCase)

```python
# ✅ Correto
class GeradorDados:
    pass

class ValidadorNomenclatura:
    pass

# ❌ Incorreto
class DataProcessor:
    pass

class file_manager:
    pass
```

### Constantes (UPPER_SNAKE_CASE)

```python
# ✅ Correto
CAMINHO_DADOS = "dados/"
CONFIGURACAO_PADRAO = {}

# ❌ Incorreto
DATA_PATH = "data/"
DEFAULT_CONFIG = {}
```

## Integração com CI/CD

### GitHub Actions

```yaml
name: Validação de Nomenclatura

on: [push, pull_request]

jobs:
  nomenclatura:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: "3.9"
      - name: Instalar dependências
        run: pip install -r requirements.txt
      - name: Validar nomenclatura
        run: python scripts/integrar_validacao_nomenclatura.py --ci
```

### Pre-commit Hook

```bash
# Instalar hook automaticamente
python scripts/integrar_validacao_nomenclatura.py --install-hooks

# Ou criar manualmente em .git/hooks/pre-commit:
#!/bin/bash
python scripts/integrar_validacao_nomenclatura.py --pre-commit
exit $?
```

## Relatórios

### Exemplo de Relatório

```
=== RELATÓRIO DE VALIDAÇÃO DE NOMENCLATURA ===

Total de arquivos analisados: 25
Total de violações encontradas: 45

=== VIOLAÇÕES POR TIPO ===
termo_ingles: 20
formato_incorreto: 15
nome_muito_curto: 5
inconsistencia_padrao: 5

=== scripts/exemplo.py ===
Violações encontradas: 3

  Linha 10, Coluna 0:
    Tipo: termo_ingles
    Nome: 'file_path'
    Descrição: Termo em inglês detectado: 'file' em 'file_path'
    Sugestão: Use: arquivo_caminho
```

## Melhores Práticas

### 1. Nomes Descritivos

```python
# ✅ Bom
quantidade_vendas_dezembro = 1500
calcular_custo_total_producao()

# ❌ Ruim
x = 1500
calc()
```

### 2. Consistência

```python
# ✅ Consistente
dados_vendas = []
dados_custos = []
processar_dados_vendas()
processar_dados_custos()

# ❌ Inconsistente
sales_data = []
dados_custos = []
process_sales()
processar_custos()
```

### 3. Contexto Claro

```python
# ✅ Claro
eh_feriado = True
tem_dados_suficientes = False
pode_processar_arquivo = True

# ❌ Confuso
flag = True
check = False
ok = True
```

## Comandos Úteis

```bash
# Validação completa com relatório
python scripts/executar_validacao_nomenclatura.py --verbose --relatorio

# Validar apenas arquivos modificados
python scripts/integrar_validacao_nomenclatura.py --modified-only

# Gerar sugestões de correção para um arquivo
python -c "from utils.correcao_nomenclatura import gerar_sugestoes_arquivo; gerar_sugestoes_arquivo('meu_arquivo.py')"

# Verificar conformidade para CI/CD
python scripts/integrar_validacao_nomenclatura.py --ci

# Instalar hooks do Git
python scripts/integrar_validacao_nomenclatura.py --install-hooks
```

## Troubleshooting

### Problema: Muitas violações detectadas

**Solução**: Use o corretor automático para gerar sugestões e corrija gradualmente.

### Problema: Termos técnicos em inglês necessários

**Solução**: Adicione-os à lista `termos_ingles_permitidos` na configuração.

### Problema: Padrões específicos do projeto não reconhecidos

**Solução**: Personalize os prefixos e sufixos aceitos na configuração.

### Problema: Hook do Git não funciona

**Solução**: Verifique se o arquivo tem permissões de execução e se o Python está no PATH.

## Contribuindo

Para contribuir com melhorias no sistema de validação:

1. Adicione novos mapeamentos de tradução em `utils/correcao_nomenclatura.py`
2. Atualize padrões do projeto em `utils/validacao_nomenclatura.py`
3. Teste as mudanças com `python scripts/validacao_nomenclatura_exemplo.py`
4. Execute validação completa com `python scripts/executar_validacao_nomenclatura.py --relatorio`

## Suporte

Para dúvidas ou problemas:

1. Consulte os logs em `logs/relatorio_nomenclatura.txt`
2. Execute com `--verbose` para mais detalhes
3. Verifique a configuração em `configuracao_nomenclatura.json`
