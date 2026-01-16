# Documento de Design - POC Fábrica de Bolos ML

## Visão Geral

O sistema será implementado como uma POC de Engenharia de Dados e Machine Learning para previsão de demanda e modelagem de custos de uma fábrica de bolos. A arquitetura seguirá o padrão medallion (Bronze/Silver/Gold) com processamento em Python, utilizando XGBoost para machine learning e Streamlit para visualização.

## Arquitetura

### Arquitetura Geral do Sistema

```mermaid
graph TB
    A[Geração de Dados Sintéticos] --> B[Camada Bronze]
    B --> C[Processamento ETL]
    C --> D[Camada Silver]
    D --> E[Agregação e Features]
    E --> F[Camada Gold]
    F --> G[Treinamento XGBoost]
    F --> H[Cálculo de Custos]
    G --> I[Modelo Treinado]
    H --> J[Estimativas de Custo]
    I --> K[Dashboard Streamlit]
    J --> K
    F --> K
```

### Estrutura de Pastas

```
fabrica-bolos-ml/
├── dados/
│   ├── bronze/
│   ├── silver/
│   └── gold/
├── scripts/
│   ├── geracao_dados.py
│   ├── processamento_bronze_silver.py
│   ├── processamento_silver_gold.py
│   ├── treinamento_modelo.py
│   └── calculo_custos.py
├── modelos/
│   └── xgboost_demanda.pkl
├── app/
│   └── dashboard_streamlit.py
├── utils/
│   ├── feriados_brasileiros.py
│   └── funcoes_auxiliares.py
└── requirements.txt
```

## Componentes e Interfaces

### 1. Gerador de Dados Sintéticos

**Responsabilidade:** Criar dados realistas de 5 anos para treinamento
**Interface:**

- Input: Parâmetros de configuração (datas, tipos de bolo, ranges de preços)
- Output: Arquivos CSV na camada Bronze

**Dados Gerados:**

- `vendas_diarias.csv`: data, tipo_bolo, quantidade_vendida, preco_unitario
- `custos_producao.csv`: data, custo_ingredientes, custo_mao_obra, custo_energia, custo_logistica
- `calendario.csv`: data, dia_semana, eh_feriado, eh_fim_semana, mes, ano

### 2. Processador Bronze → Silver

**Responsabilidade:** Limpeza, validação e enriquecimento dos dados
**Interface:**

- Input: Arquivos CSV da camada Bronze
- Output: Dados limpos e enriquecidos na camada Silver

**Transformações:**

- Limpeza de valores nulos e outliers
- Criação de features temporais
- Enriquecimento com dados de feriados brasileiros
- Validação de consistência

### 3. Processador Silver → Gold

**Responsabilidade:** Agregação e preparação para análise
**Interface:**

- Input: Dados da camada Silver
- Output: Datasets agregados na camada Gold

**Agregações:**

- Vendas diárias, semanais e mensais
- Custos agregados por período
- Features para machine learning
- Métricas de performance histórica

### 4. Modelo de Machine Learning

**Responsabilidade:** Previsão de demanda usando XGBoost
**Interface:**

- Input: Features da camada Gold
- Output: Previsões de demanda para 12 meses

**Features:**

- Variáveis temporais (mês, dia_semana, dia_ano)
- Indicadores de feriados e sazonalidade
- Médias móveis de vendas
- Tendências históricas

### 5. Calculadora de Custos

**Responsabilidade:** Estimativa de custos mensais totais
**Interface:**

- Input: Previsões de demanda e custos históricos
- Output: Projeções de custos por categoria

### 6. Dashboard Streamlit

**Responsabilidade:** Visualização interativa dos resultados
**Interface:**

- Input: Dados das camadas Gold e previsões
- Output: Interface web com gráficos e métricas

## Modelos de Dados

### Camada Bronze (Dados Brutos)

```python
# vendas_diarias.csv
{
    "data": "YYYY-MM-DD",
    "tipo_bolo": "string",
    "quantidade_vendida": "int",
    "preco_unitario": "float"
}

# custos_producao.csv
{
    "data": "YYYY-MM-DD",
    "custo_ingredientes": "float",
    "custo_mao_obra": "float",
    "custo_energia": "float",
    "custo_logistica": "float"
}
```

### Camada Silver (Dados Tratados)

```python
# vendas_enriquecidas
{
    "data": "datetime",
    "tipo_bolo": "string",
    "quantidade_vendida": "int",
    "preco_unitario": "float",
    "receita_total": "float",
    "dia_semana": "int",
    "mes": "int",
    "ano": "int",
    "eh_feriado": "bool",
    "eh_fim_semana": "bool",
    "eh_dezembro": "bool"
}
```

### Camada Gold (Dados Agregados)

```python
# dataset_ml
{
    "data": "datetime",
    "demanda_total": "int",
    "receita_total": "float",
    "custo_total": "float",
    "margem": "float",
    "media_movel_7d": "float",
    "media_movel_30d": "float",
    "tendencia": "float",
    "sazonalidade": "float"
}
```

## Propriedades de Correção

_Uma propriedade é uma característica ou comportamento que deve ser verdadeiro em todas as execuções válidas de um sistema - essencialmente, uma declaração formal sobre o que o sistema deve fazer. As propriedades servem como ponte entre especificações legíveis por humanos e garantias de correção verificáveis por máquina._

### Propriedades de Geração de Dados

**Propriedade 1: Completude dos dados de vendas**
_Para qualquer_ execução da geração de dados sintéticos, todos os registros devem conter data, tipo_bolo, quantidade_vendida e preco_unitario com tipos de dados válidos
**Valida: Requisitos 1.1**

**Propriedade 2: Completude dos dados de custos**
_Para qualquer_ registro de custo gerado, deve conter exatamente as quatro categorias: ingredientes, mão de obra, energia e logística
**Valida: Requisitos 1.2**

**Propriedade 3: Marcação temporal correta**
_Para qualquer_ data gerada, se for sábado ou domingo deve ser marcada como fim de semana, e feriados brasileiros conhecidos devem ser identificados corretamente
**Valida: Requisitos 1.3**

**Propriedade 4: Período de dados correto**
_Para qualquer_ execução da geração, o dataset deve cobrir exatamente 5 anos de dados históricos sem lacunas
**Valida: Requisitos 1.4**

### Propriedades de Processamento de Dados

**Propriedade 5: Preservação de dados na Bronze**
_Para qualquer_ dado de entrada, os dados armazenados na camada Bronze devem ser idênticos aos dados originais
**Valida: Requisitos 2.1**

**Propriedade 6: Enriquecimento na Silver**
_Para qualquer_ processamento Bronze→Silver, os dados resultantes devem ter mais features que os originais e valores inválidos removidos
**Valida: Requisitos 2.2**

**Propriedade 7: Agregação correta na Gold**
_Para qualquer_ conjunto de dados agregados, as métricas calculadas (somas, médias) devem corresponder aos cálculos manuais dos dados originais
**Valida: Requisitos 2.3**

**Propriedade 8: Features temporais corretas**
_Para qualquer_ data processada, as features temporais geradas (mês, dia_semana, indicadores de feriado) devem corresponder aos valores reais da data
**Valida: Requisitos 2.4**

**Propriedade 9: Integridade entre camadas**
_Para qualquer_ movimentação de dados entre camadas, não deve haver perda de registros e a qualidade deve ser mantida ou melhorada
**Valida: Requisitos 2.5**

### Propriedades de Machine Learning

**Propriedade 10: Features de ML completas**
_Para qualquer_ dataset de treinamento, deve conter variáveis temporais, sazonais e indicadores de feriados brasileiros
**Valida: Requisitos 3.2**

**Propriedade 11: Métricas de avaliação**
_Para qualquer_ avaliação de modelo, devem ser calculadas e retornadas as métricas RMSE e MAE
**Valida: Requisitos 3.3**

**Propriedade 12: Previsões de 12 meses**
_Para qualquer_ solicitação de previsão, devem ser gerados exatamente 12 valores mensais futuros
**Valida: Requisitos 3.4**

**Propriedade 13: Persistência do modelo**
_Para qualquer_ modelo treinado, deve ser possível salvá-lo e carregá-lo posteriormente mantendo as mesmas previsões
**Valida: Requisitos 3.5**

### Propriedades de Cálculo de Custos

**Propriedade 14: Soma completa de custos**
_Para qualquer_ cálculo de custo total, deve incluir todas as quatro categorias: ingredientes, mão de obra, energia e logística
**Valida: Requisitos 4.1**

**Propriedade 15: Agregação mensal correta**
_Para qualquer_ mês, a soma dos custos diários deve corresponder ao custo mensal agregado
**Valida: Requisitos 4.2**

**Propriedade 16: Correlação demanda-custo**
_Para qualquer_ estimativa futura, deve haver correlação positiva entre demanda prevista e custos estimados
**Valida: Requisitos 4.3**

**Propriedade 17: Detecção de sazonalidade nos custos**
_Para qualquer_ análise sazonal, períodos como dezembro devem ser identificados como diferentes da média anual
**Valida: Requisitos 4.4**

### Propriedades de Visualização

**Propriedade 18: Visualizações de demanda**
_Para qualquer_ carregamento do dashboard, gráficos de demanda histórica devem ser renderizados corretamente
**Valida: Requisitos 5.2**

**Propriedade 19: Previsões com incerteza**
_Para qualquer_ previsão exibida, intervalos de confiança devem ser calculados e mostrados
**Valida: Requisitos 5.3**

**Propriedade 20: Visualização de custos por categoria**
_Para qualquer_ análise de custos, gráficos devem mostrar breakdown por todas as categorias de custo
**Valida: Requisitos 5.4**

### Propriedades de Qualidade de Código

**Propriedade 21: Nomenclatura em português**
_Para qualquer_ código escrito, nomes de variáveis e funções devem estar em português brasileiro
**Valida: Requisitos 6.1**

**Propriedade 22: Estrutura de pastas**
_Para qualquer_ projeto criado, deve conter as pastas: dados, scripts, modelos e app com conteúdo apropriado
**Valida: Requisitos 6.2**

**Propriedade 23: Documentação de funções**
_Para qualquer_ função implementada, deve conter docstring e comentários explicativos
**Valida: Requisitos 6.3**

### Propriedades de Análise de Padrões

**Propriedade 24: Detecção de picos sazonais**
_Para qualquer_ análise sazonal, dezembro deve ser identificado como período de alta demanda
**Valida: Requisitos 7.1**

**Propriedade 25: Impacto de feriados**
_Para qualquer_ feriado brasileiro, deve haver impacto mensurável (positivo ou negativo) na demanda
**Valida: Requisitos 7.2**

**Propriedade 26: Padrões semanais**
_Para qualquer_ análise de padrões, diferenças entre fins de semana e dias úteis devem ser detectadas
**Valida: Requisitos 7.3**

## Tratamento de Erros

### Estratégias de Tratamento

1. **Validação de Dados de Entrada**

   - Verificação de tipos de dados
   - Validação de ranges de valores
   - Detecção de valores ausentes ou inválidos

2. **Tratamento de Falhas de Processamento**

   - Logs detalhados de erros
   - Rollback para estado anterior em caso de falha
   - Notificação de erros críticos

3. **Recuperação de Modelos**

   - Fallback para modelo anterior em caso de falha
   - Validação de integridade do modelo antes do uso
   - Backup automático de modelos funcionais

4. **Tratamento de Erros de Visualização**
   - Mensagens de erro amigáveis no dashboard
   - Dados padrão em caso de falha de carregamento
   - Logs de erros de renderização

## Estratégia de Testes

### Abordagem Dual de Testes

O sistema utilizará tanto testes unitários quanto testes baseados em propriedades para garantir cobertura abrangente:

- **Testes unitários** verificam exemplos específicos, casos extremos e condições de erro
- **Testes baseados em propriedades** verificam propriedades universais que devem ser válidas para todas as entradas
- Juntos, eles fornecem cobertura abrangente: testes unitários capturam bugs concretos, testes de propriedade verificam correção geral

### Testes Unitários

Os testes unitários cobrirão:

- Exemplos específicos que demonstram comportamento correto
- Pontos de integração entre componentes
- Casos extremos como dados vazios ou valores limite
- Condições de erro e tratamento de exceções

### Testes Baseados em Propriedades

**Biblioteca:** Utilizaremos a biblioteca `hypothesis` para Python para implementação de testes baseados em propriedades.

**Configuração:** Cada teste baseado em propriedades executará um mínimo de 100 iterações para garantir cobertura adequada do espaço de entrada.

**Marcação:** Cada teste baseado em propriedades será marcado com comentário referenciando explicitamente a propriedade de correção do documento de design usando o formato: '**Feature: fabrica-bolos-ml, Property {número}: {texto_da_propriedade}**'

**Implementação:** Cada propriedade de correção será implementada por um ÚNICO teste baseado em propriedades.

### Estratégia de Implementação

1. **Geração de Dados de Teste**

   - Geradores inteligentes que restringem o espaço de entrada de forma apropriada
   - Dados sintéticos realistas para testes
   - Casos extremos e cenários de borda

2. **Validação de Modelos**

   - Testes de round-trip para serialização/deserialização
   - Validação de métricas de performance
   - Testes de regressão para previsões

3. **Testes de Integração**

   - Fluxo completo de dados Bronze → Silver → Gold
   - Pipeline de treinamento e previsão
   - Interface do dashboard

4. **Testes de Performance**
   - Tempo de processamento de grandes volumes
   - Uso de memória durante treinamento
   - Responsividade do dashboard
