# Pipeline Principal - POC Fábrica de Bolos ML

Este documento descreve como usar o script principal `main.py` para executar o pipeline completo da POC Fábrica de Bolos ML.

## Visão Geral

O script `main.py` implementa um pipeline completo que integra todas as etapas do sistema:

1. **Geração** - Criação de dados sintéticos de 5 anos
2. **Bronze→Silver** - Limpeza e enriquecimento dos dados
3. **Silver→Gold** - Agregação e criação de features para ML
4. **Treinamento** - Treinamento do modelo XGBoost
5. **Previsão** - Geração de previsões futuras de 12 meses

## Uso Básico

### Execução Completa

```bash
python main.py
```

Executa todas as etapas em sequência, validando dependências entre elas.

### Execução de Etapa Específica

```bash
python main.py --etapa geracao           # Apenas geração de dados
python main.py --etapa bronze-silver    # Apenas processamento Bronze→Silver
python main.py --etapa silver-gold      # Apenas processamento Silver→Gold
python main.py --etapa treinamento      # Apenas treinamento do modelo
python main.py --etapa previsao         # Apenas geração de previsões
```

### Validação de Dependências

```bash
python main.py --validar-deps           # Verifica se todas as dependências estão satisfeitas
python main.py --listar-etapas          # Lista todas as etapas disponíveis
```

## Opções Avançadas

### Pular Etapas com Arquivos Existentes

```bash
python main.py --pular-existentes
```

Pula automaticamente etapas cujos arquivos de saída já existem.

### Executar Sem Validação de Dependências

```bash
python main.py --etapa treinamento --sem-validacao
```

⚠️ **Cuidado**: Use apenas se tiver certeza de que as dependências estão satisfeitas.

### Saída Detalhada

```bash
python main.py --verbose
```

Ativa logs mais detalhados para debugging.

## Dependências Entre Etapas

O pipeline possui as seguintes dependências:

```
geracao (sem dependências)
    ↓
bronze-silver (depende de: geracao)
    ↓
silver-gold (depende de: bronze-silver)
    ↓
treinamento (depende de: silver-gold)
    ↓
previsao (depende de: treinamento)
```

## Arquivos Gerados

### Etapa: Geração

- `dados/bronze/vendas_diarias.csv`
- `dados/bronze/custos_producao.csv`

### Etapa: Bronze→Silver

- `dados/silver/vendas_limpas.csv`
- `dados/silver/custos_limpos.csv`
- `dados/silver/vendas_enriquecidas.csv`
- `dados/silver/custos_enriquecidos.csv`

### Etapa: Silver→Gold

- `dados/gold/diario_agregado.csv`
- `dados/gold/semanal_agregado.csv`
- `dados/gold/mensal_agregado.csv`
- `dados/gold/ml_features_agregado.csv`
- `dados/gold/ml_features_completo_agregado.csv`
- `dados/gold/relatorio_validacao.json`

### Etapa: Treinamento

- `modelos/xgboost_demanda_YYYYMMDD_HHMMSS.pkl`
- `modelos/relatorio_performance_YYYYMMDD_HHMMSS.json`
- Arquivos de versionamento em `modelos/versoes/`

### Etapa: Previsão

- `dados/gold/previsoes_demanda_YYYYMMDD_HHMMSS.csv`
- `dados/gold/previsoes_demanda_YYYYMMDD_HHMMSS_metadados.json`

## Logs e Relatórios

### Logs

Todos os logs são salvos em `logs/`:

- `logs/main.log` - Log principal do pipeline
- `logs/fabrica_bolos.log` - Log geral do sistema
- Logs específicos por módulo

### Relatórios de Execução

- `logs/relatorio_pipeline_YYYYMMDD_HHMMSS.json` - Relatório completo da execução

## Exemplos de Uso Comum

### 1. Primeira Execução (Sistema Novo)

```bash
# Verificar dependências
python main.py --validar-deps

# Executar pipeline completo
python main.py
```

### 2. Retreinar Apenas o Modelo

```bash
# Verificar se dados estão prontos
python main.py --validar-deps

# Treinar novo modelo
python main.py --etapa treinamento
```

### 3. Gerar Novas Previsões

```bash
# Gerar previsões com modelo existente
python main.py --etapa previsao
```

### 4. Atualizar Dados e Retreinar

```bash
# Regenerar dados
python main.py --etapa geracao

# Executar pipeline a partir do processamento
python main.py --etapa bronze-silver
python main.py --etapa silver-gold
python main.py --etapa treinamento
python main.py --etapa previsao
```

### 5. Execução Rápida (Pular Existentes)

```bash
# Executar apenas etapas necessárias
python main.py --pular-existentes
```

## Tratamento de Erros

### Dependências Não Satisfeitas

Se uma etapa falhar por dependências não satisfeitas:

```bash
# Verificar quais arquivos estão faltando
python main.py --validar-deps

# Executar etapas anteriores necessárias
python main.py --etapa geracao
python main.py --etapa bronze-silver
# etc.
```

### Falha em Etapa Específica

Se uma etapa falhar:

1. Verifique os logs em `logs/`
2. Corrija o problema
3. Execute novamente apenas a etapa que falhou
4. Continue com as etapas seguintes

### Interrupção do Pipeline

Se o pipeline for interrompido (Ctrl+C):

- O progresso das etapas concluídas é mantido
- Você pode continuar de onde parou executando as etapas restantes

## Configuração

As configurações do pipeline estão em `config.py`:

- Parâmetros de dados sintéticos
- Configurações do modelo XGBoost
- Caminhos de arquivos
- Configurações de logging

## Requisitos do Sistema

- Python 3.8+
- Bibliotecas listadas em `requirements.txt`
- Espaço em disco: ~500MB para dados completos
- RAM: ~2GB recomendado para treinamento

## Solução de Problemas

### Erro de Importação

```bash
# Verificar se está no diretório correto
pwd

# Verificar se requirements.txt foi instalado
pip install -r requirements.txt
```

### Erro de Permissão

```bash
# No Windows, executar como administrador se necessário
# No Linux/Mac, verificar permissões de escrita nas pastas
```

### Erro de Memória

```bash
# Executar com menos dados ou aumentar swap
# Verificar configurações em config.py
```

Para mais detalhes, consulte os logs em `logs/` ou execute com `--verbose` para saída detalhada.
