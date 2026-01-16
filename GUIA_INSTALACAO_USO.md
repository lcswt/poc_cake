# Guia Completo de Instalação e Uso - POC Fábrica de Bolos ML

## 📋 Visão Geral

Este guia fornece instruções completas para instalação, configuração e uso da POC Fábrica de Bolos ML. O sistema implementa uma solução completa de análise de dados e machine learning para previsão de demanda e modelagem de custos.

## 🚀 Guia Rápido de Instalação

### Pré-requisitos

- **Python 3.8+** (recomendado Python 3.9 ou superior)
- **pip** (gerenciador de pacotes Python)
- **Git** (para clonar o repositório)
- **4GB RAM** mínimo (8GB recomendado para melhor performance)
- **2GB espaço em disco** para dados e modelos
- **Conexão com internet** para download de dependências

### Instalação Passo a Passo

#### 1. Clonar o Repositório

```bash
git clone <url-do-repositorio>
cd fabrica-bolos-ml
```

#### 2. Criar Ambiente Virtual (Recomendado)

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
# No Windows:
venv\Scripts\activate

# No Linux/Mac:
source venv/bin/activate
```

#### 3. Instalar Dependências

```bash
# Instalar todas as dependências
pip install -r requirements.txt

# Verificar instalação
python -c "import pandas, numpy, xgboost, streamlit; print('✅ Dependências instaladas com sucesso!')"
```

#### 4. Verificar Estrutura do Projeto

```bash
# Executar teste de estrutura
python test_estrutura_pastas.py

# Deve mostrar: ✅ Estrutura de pastas validada
```

## 📊 Guia de Uso Completo

### Execução Rápida (Recomendada)

Para executar todo o pipeline de uma vez:

```bash
# 1. Gerar dados sintéticos (5 anos)
python scripts/gerador_dados_principal.py

# 2. Processar Bronze → Silver
python scripts/processamento_bronze_silver.py

# 3. Processar Silver → Gold
python scripts/processamento_silver_gold.py

# 4. Treinar modelo XGBoost
python scripts/treinamento_modelo.py

# 5. Gerar previsões
python scripts/gerador_previsoes.py

# 6. Calcular custos
python scripts/calculo_custos.py

# 7. Executar análises
python scripts/analise_sazonal.py
python scripts/analise_impacto_feriados.py
python scripts/analise_padroes_semanais.py

# 8. Iniciar dashboard
streamlit run app/dashboard_streamlit.py
```

### Execução Detalhada por Etapa

#### Etapa 1: Geração de Dados Sintéticos

```bash
python scripts/gerador_dados_principal.py
```

**O que faz:**

- Gera 5 anos de dados sintéticos (2019-2023)
- Cria dados de vendas com 6 tipos de bolo
- Gera custos correlacionados com a demanda
- Inclui sazonalidade e impacto de feriados brasileiros
- Salva na camada Bronze (`dados/bronze/`)

**Arquivos gerados:**

- `dados/bronze/vendas_diarias.csv`
- `dados/bronze/custos_producao.csv`

**Tempo estimado:** 2-3 minutos

#### Etapa 2: Processamento Bronze → Silver

```bash
python scripts/processamento_bronze_silver.py
```

**O que faz:**

- Limpa e valida dados brutos
- Remove outliers e valores inconsistentes
- Adiciona features temporais (mês, dia da semana, etc.)
- Enriquece com informações de feriados
- Salva na camada Silver (`dados/silver/`)

**Arquivos gerados:**

- `dados/silver/vendas_limpas.csv`
- `dados/silver/custos_limpos.csv`
- `dados/silver/vendas_enriquecidas.csv`
- `dados/silver/custos_enriquecidos.csv`

**Tempo estimado:** 1-2 minutos

#### Etapa 3: Processamento Silver → Gold

```bash
python scripts/processamento_silver_gold.py
```

**O que faz:**

- Agrega dados em diferentes granularidades
- Calcula médias móveis e tendências
- Cria features para machine learning
- Prepara dados para análise e modelagem
- Salva na camada Gold (`dados/gold/`)

**Arquivos gerados:**

- `dados/gold/diario_agregado.csv`
- `dados/gold/semanal_agregado.csv`
- `dados/gold/mensal_agregado.csv`
- `dados/gold/ml_features_completo.csv`

**Tempo estimado:** 2-3 minutos

#### Etapa 4: Treinamento do Modelo

```bash
python scripts/treinamento_modelo.py
```

**O que faz:**

- Carrega dados da camada Gold
- Treina modelo XGBoost com validação cruzada
- Avalia performance (RMSE, MAE, R²)
- Salva modelo treinado com metadados
- Gera relatório de performance

**Arquivos gerados:**

- `modelos/xgboost_demanda_YYYYMMDD_HHMMSS.pkl`
- `modelos/relatorio_performance_YYYYMMDD_HHMMSS.json`

**Tempo estimado:** 3-5 minutos

#### Etapa 5: Geração de Previsões

```bash
python scripts/gerador_previsoes.py
```

**O que faz:**

- Carrega modelo treinado mais recente
- Gera previsões para próximos 12 meses
- Calcula intervalos de confiança (80% e 95%)
- Salva previsões na camada Gold

**Arquivos gerados:**

- `dados/gold/previsoes_demanda_YYYYMMDD_HHMMSS.csv`
- `dados/gold/previsoes_demanda_YYYYMMDD_HHMMSS_metadados.json`

**Tempo estimado:** 1 minuto

#### Etapa 6: Cálculo de Custos

```bash
python scripts/calculo_custos.py
```

**O que faz:**

- Calcula custos totais por categoria
- Agrega custos mensalmente
- Estima custos futuros baseados na demanda
- Analisa sazonalidade nos custos

**Arquivos gerados:**

- `dados/gold/custos_calculados.csv`
- `dados/gold/custos_mensais_agregados.csv`
- `dados/gold/relatorio_estimativa_custos_futuros_YYYYMMDD_HHMMSS.json`

**Tempo estimado:** 1-2 minutos

#### Etapa 7: Análises Especializadas

```bash
# Análise sazonal
python scripts/analise_sazonal.py

# Análise de impacto de feriados
python scripts/analise_impacto_feriados.py

# Análise de padrões semanais
python scripts/analise_padroes_semanais.py
```

**O que fazem:**

- Detectam padrões sazonais (picos em dezembro)
- Quantificam impacto de feriados brasileiros
- Analisam diferenças entre fins de semana e dias úteis
- Geram visualizações e relatórios

**Arquivos gerados:**

- `dados/gold/analise_sazonal_YYYYMMDD_HHMMSS.json`
- `dados/gold/analise_impacto_feriados_YYYYMMDD_HHMMSS.json`
- `dados/gold/analise_padroes_semanais_YYYYMMDD_HHMMSS.json`
- `dados/gold/visualizacao_padroes_semanais_YYYYMMDD_HHMMSS.png`

**Tempo estimado:** 2-3 minutos cada

#### Etapa 8: Dashboard Interativo

```bash
streamlit run app/dashboard_streamlit.py
```

**O que faz:**

- Carrega todos os dados e análises geradas
- Apresenta interface web interativa
- Permite filtros e exploração dos dados
- Mostra visualizações e métricas principais

**Acesso:** http://localhost:8501

**Seções disponíveis:**

- **Visão Geral**: KPIs e métricas principais
- **Demanda Histórica**: Gráficos temporais com filtros
- **Previsões**: Projeções futuras com intervalos de confiança
- **Análise de Custos**: Breakdown por categoria e tendências
- **Impacto de Feriados**: Análise específica de feriados brasileiros

## 🔧 Personalização e Configuração

### Modificar Configurações

Edite o arquivo `config.py` para personalizar:

```python
# Alterar período dos dados
DADOS_CONFIG = {
    "data_inicio": datetime(2020, 1, 1),  # Nova data de início
    "data_fim": datetime(2024, 12, 31),   # Nova data de fim
    # ... outras configurações
}

# Alterar tipos de bolo
DADOS_CONFIG["tipos_bolo"] = [
    "chocolate", "baunilha", "morango",
    "cenoura", "coco", "limao", "brigadeiro"  # Novo tipo
]

# Alterar parâmetros do modelo
MODELO_CONFIG = {
    "n_estimators": 200,      # Mais árvores
    "max_depth": 8,           # Maior profundidade
    "learning_rate": 0.05,    # Taxa menor
    # ... outros parâmetros
}
```

### Adicionar Novos Feriados

Edite `utils/feriados_brasileiros.py`:

```python
def __init__(self):
    self.feriados_fixos = {
        (1, 1): "Confraternização Universal",
        (4, 21): "Tiradentes",
        # ... feriados existentes
        (6, 24): "São João",  # Novo feriado regional
    }
```

### Personalizar Dashboard

Modifique `app/dashboard_streamlit.py` para:

- Adicionar novas visualizações
- Modificar cores e layout
- Incluir novas métricas
- Personalizar filtros

## 🧪 Executar Testes

### Testes Unitários

```bash
# Executar todos os testes
python -m pytest

# Executar testes específicos
python test_gerador_previsoes.py
python test_calculo_custos.py
python test_estrutura_pastas.py
```

### Testes de Propriedades (PBT)

```bash
# Testes baseados em propriedades com Hypothesis
python test_agregacao_gold.py
python test_analise_sazonal.py
python test_completude_dados_vendas.py
```

### Validação Completa

```bash
# Script de validação completa
python scripts/validacao_sistema.py
```

## 📊 Monitoramento e Logs

### Visualizar Logs

```bash
# Logs em tempo real
tail -f logs/global.log

# Logs específicos
tail -f logs/treinamento_modelo.log
tail -f logs/dashboard_streamlit.log
```

### Estrutura de Logs

```
logs/
├── global.log                    # Log geral do sistema
├── gerador_dados.log            # Geração de dados
├── processamento_bronze_silver.log
├── processamento_silver_gold.log
├── treinamento_modelo.log
├── calculo_custos.log
└── dashboard_streamlit.log
```

### Limpeza de Logs

```bash
# Executar limpeza automática
python scripts/manutencao_logs.py

# Limpeza manual
rm logs/*.log.1 logs/*.log.2  # Remove backups antigos
```

## 🚨 Solução de Problemas

### Problemas Comuns

#### 1. Erro de Dependências

```bash
# Problema: ModuleNotFoundError
# Solução: Reinstalar dependências
pip install --upgrade -r requirements.txt
```

#### 2. Erro de Memória

```bash
# Problema: MemoryError durante treinamento
# Solução: Reduzir tamanho dos dados ou usar menos features
```

Edite `config.py`:

```python
MODELO_CONFIG["chunk_size"] = 5000  # Reduzir chunk size
```

#### 3. Dashboard Não Carrega

```bash
# Problema: Streamlit não inicia
# Solução: Verificar porta e dependências
streamlit run app/dashboard_streamlit.py --server.port 8502
```

#### 4. Dados Não Encontrados

```bash
# Problema: FileNotFoundError
# Solução: Executar pipeline completo
python scripts/gerador_dados_principal.py
```

### Logs de Erro

Verifique logs específicos:

```bash
# Erro na geração de dados
cat logs/gerador_dados.log | grep ERROR

# Erro no treinamento
cat logs/treinamento_modelo.log | grep ERROR

# Erro no dashboard
cat logs/dashboard_streamlit.log | grep ERROR
```

### Validação do Sistema

```bash
# Executar diagnóstico completo
python -c "
import os
print('✅ Estrutura de pastas:', os.path.exists('dados/bronze'))
print('✅ Dados Bronze:', os.path.exists('dados/bronze/vendas_diarias.csv'))
print('✅ Dados Silver:', os.path.exists('dados/silver/vendas_enriquecidas.csv'))
print('✅ Dados Gold:', os.path.exists('dados/gold/diario_agregado.csv'))
print('✅ Modelo:', len([f for f in os.listdir('modelos') if f.endswith('.pkl')]) > 0)
"
```

## 📈 Interpretação dos Resultados

### Métricas do Modelo

- **RMSE**: Erro médio quadrático (menor é melhor)
- **MAE**: Erro médio absoluto (menor é melhor)
- **R²**: Coeficiente de determinação (próximo de 1 é melhor)

### Intervalos de Confiança

- **IC 95%**: 95% de confiança nas previsões
- **IC 80%**: 80% de confiança (intervalo mais estreito)

### Análise de Custos

- **Custo Total**: Soma de todas as categorias
- **Margem**: Receita - Custos
- **Participação**: % de cada categoria no custo total

## 🤝 Suporte e Contribuição

### Obter Ajuda

1. **Consulte os logs** em `logs/`
2. **Verifique a documentação** em `DOCUMENTACAO_CODIGO.md`
3. **Execute testes** para validar o sistema
4. **Consulte exemplos** em `scripts/exemplo_*`

### Contribuir

1. **Fork** o repositório
2. **Crie branch** para sua feature
3. **Adicione testes** para novas funcionalidades
4. **Documente** seguindo os padrões
5. **Abra Pull Request**

---

**Tempo total estimado**: 15-20 minutos para execução completa  
**Requisitos de sistema**: Python 3.8+, 4GB RAM, 2GB disco  
**Suporte**: Consulte documentação e logs para troubleshooting
