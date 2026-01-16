# POC Fábrica de Bolos - Machine Learning

Prova de Conceito de Engenharia de Dados e Machine Learning para previsão de demanda e modelagem de custos de uma fábrica de bolos.

## 🚀 Início Rápido

### Para Usuários Finais

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Executar pipeline completo (15-20 min)
python main.py

# 3. Iniciar dashboard
python scripts/inicializar_dashboard.py

# 4. Acessar: http://localhost:8501
```

**📖 Leia o `MANUAL_USUARIO_FINAL.md` para guia completo!**

### Para Desenvolvedores

```bash
# Executar testes
python -m pytest

# Validar sistema
python scripts/validacao_completa_sistema.py

# Ver documentação técnica
cat DOCUMENTACAO_CODIGO.md
```

## 📋 Visão Geral

Este projeto implementa uma solução completa de análise de dados e machine learning para uma fábrica de bolos, incluindo:

- **Geração de dados sintéticos** realistas de 5 anos de operação
- **Pipeline de processamento** seguindo arquitetura medallion (Bronze/Silver/Gold)
- **Modelo XGBoost** para previsão de demanda considerando sazonalidade e feriados brasileiros
- **Análise de custos** com estimativas futuras baseadas na demanda prevista
- **Dashboard interativo** em Streamlit para visualização dos resultados
- **Sistema de logging** completo para monitoramento e debugging

## 🏗️ Estrutura do Projeto

```
fabrica-bolos-ml/
├── dados/                     # Dados organizados em camadas medallion
│   ├── bronze/               # Dados brutos sintéticos (CSV)
│   ├── silver/               # Dados tratados e enriquecidos
│   └── gold/                 # Dados agregados prontos para análise
├── scripts/                   # Scripts de processamento e análise
│   ├── gerador_dados_principal.py      # Geração completa de dados sintéticos
│   ├── gerador_dados_vendas.py         # Gerador específico de vendas e custos
│   ├── processamento_bronze_silver.py  # ETL Bronze → Silver
│   ├── processamento_silver_gold.py    # ETL Silver → Gold
│   ├── treinamento_modelo.py           # Treinamento do modelo XGBoost
│   ├── gerador_previsoes.py            # Geração de previsões futuras
│   ├── calculo_custos.py               # Cálculo e estimativa de custos
│   ├── analise_sazonal.py              # Análise de padrões sazonais
│   ├── analise_impacto_feriados.py     # Análise do impacto de feriados
│   ├── analise_padroes_semanais.py     # Análise de padrões semanais
│   └── ...                             # Outros scripts especializados
├── modelos/                   # Modelos treinados e metadados
│   ├── versoes/              # Versionamento de modelos
│   ├── metadados/            # Metadados dos modelos
│   └── checksums/            # Checksums para validação
├── app/                       # Aplicação web (Dashboard Streamlit)
│   └── dashboard_streamlit.py # Dashboard principal
├── utils/                     # Utilitários e funções auxiliares
│   ├── feriados_brasileiros.py        # Gestão de feriados brasileiros
│   ├── sistema_logging.py             # Sistema de logging centralizado
│   ├── configuracao.py                # Gestão de configurações
│   └── logging_utils.py               # Utilitários de logging
├── logs/                      # Arquivos de log do sistema
├── config.py                  # Configurações principais do sistema
├── requirements.txt           # Dependências Python
└── README.md                 # Esta documentação
```

## 🚀 Instalação e Configuração

### Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

### Instalação

1. **Clone o repositório:**

   ```bash
   git clone <url-do-repositorio>
   cd fabrica-bolos-ml
   ```

2. **Crie um ambiente virtual (recomendado):**

   ```bash
   python -m venv venv

   # No Windows:
   venv\Scripts\activate

   # No Linux/Mac:
   source venv/bin/activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

### Configuração

O arquivo `config.py` contém todas as configurações do sistema:

- **Configurações de dados sintéticos:** Período, tipos de bolo, ranges de preços
- **Parâmetros do modelo XGBoost:** Hiperparâmetros, métricas de avaliação
- **Configurações do dashboard:** Layout, cores, filtros
- **Caminhos de arquivos:** Estrutura de pastas, nomes de arquivos
- **Configurações de logging:** Níveis, formatos, rotação de logs

## 📊 Como Usar

### 1. Execução Completa (Recomendado)

Para executar todo o pipeline de uma vez:

```bash
python scripts/gerador_dados_principal.py
python scripts/processamento_bronze_silver.py
python scripts/processamento_silver_gold.py
python scripts/treinamento_modelo.py
python scripts/gerador_previsoes.py
python scripts/calculo_custos.py
```

### 2. Execução por Etapas

#### Etapa 1: Geração de Dados Sintéticos

```bash
python scripts/gerador_dados_principal.py
```

- Gera 5 anos de dados sintéticos de vendas e custos
- Salva na camada Bronze (dados/bronze/)
- Inclui sazonalidade, feriados brasileiros e padrões realistas

#### Etapa 2: Processamento Bronze → Silver

```bash
python scripts/processamento_bronze_silver.py
```

- Limpa e valida os dados brutos
- Adiciona features temporais (mês, dia da semana, etc.)
- Enriquece com informações de feriados e sazonalidade
- Salva na camada Silver (dados/silver/)

#### Etapa 3: Processamento Silver → Gold

```bash
python scripts/processamento_silver_gold.py
```

- Agrega dados em diferentes granularidades (diário, semanal, mensal)
- Cria features para machine learning
- Calcula métricas e indicadores
- Salva na camada Gold (dados/gold/)

#### Etapa 4: Treinamento do Modelo

```bash
python scripts/treinamento_modelo.py
```

- Treina modelo XGBoost com dados da camada Gold
- Avalia performance com métricas RMSE e MAE
- Salva modelo treinado em modelos/

#### Etapa 5: Geração de Previsões

```bash
python scripts/gerador_previsoes.py
```

- Gera previsões para os próximos 12 meses
- Calcula intervalos de confiança
- Salva previsões na camada Gold

#### Etapa 6: Análise de Custos

```bash
python scripts/calculo_custos.py
```

- Calcula custos totais por categoria
- Estima custos futuros baseados na demanda prevista
- Gera relatórios de análise de custos

### 3. Dashboard Interativo

Para visualizar os resultados no dashboard:

```bash
streamlit run app/dashboard_streamlit.py
```

O dashboard inclui:

- **Visão Geral:** Métricas principais e KPIs
- **Demanda Histórica:** Gráficos temporais com filtros
- **Previsões:** Projeções futuras com intervalos de confiança
- **Análise de Custos:** Breakdown por categoria e tendências
- **Impacto de Feriados:** Análise específica de feriados brasileiros

## 🏛️ Arquitetura

### Arquitetura Medallion

O sistema segue a arquitetura medallion com três camadas:

1. **Bronze (Dados Brutos):**

   - Dados sintéticos sem processamento
   - Formato CSV original
   - Preserva dados históricos completos

2. **Silver (Dados Tratados):**

   - Dados limpos e validados
   - Features temporais adicionadas
   - Enriquecimento com feriados e sazonalidade

3. **Gold (Dados Agregados):**
   - Dados prontos para análise e ML
   - Agregações em diferentes granularidades
   - Features otimizadas para o modelo

### Fluxo de Dados

```mermaid
graph TB
    A[Geração Sintética] --> B[Camada Bronze]
    B --> C[Limpeza e Validação]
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

## 🔧 Funcionalidades Principais

### Geração de Dados Sintéticos

- **5 anos de dados** com padrões realistas
- **Sazonalidade** incluindo picos em dezembro
- **Feriados brasileiros** com impacto na demanda
- **6 tipos de bolo** com características distintas
- **Correlação** entre vendas e custos de produção

### Machine Learning

- **Modelo XGBoost** otimizado para séries temporais
- **Features temporais** (mês, dia da semana, feriados)
- **Validação cruzada** temporal
- **Métricas de avaliação** (RMSE, MAE, R²)
- **Previsões de 12 meses** com intervalos de confiança

### Análise de Custos

- **4 categorias de custo:** ingredientes, mão de obra, energia, logística
- **Estimativas futuras** baseadas na demanda prevista
- **Análise de sazonalidade** nos custos
- **Correlação** entre demanda e custos

### Análises Especializadas

- **Impacto de feriados brasileiros** na demanda
- **Padrões semanais** (fins de semana vs dias úteis)
- **Sazonalidade mensal** e trimestral
- **Detecção de anomalias** nos dados

## 📈 Interpretação dos Resultados

### Métricas do Modelo

- **RMSE (Root Mean Square Error):** Erro médio quadrático das previsões
- **MAE (Mean Absolute Error):** Erro médio absoluto das previsões
- **R² (Coeficiente de Determinação):** Qualidade do ajuste do modelo

### Intervalos de Confiança

- **IC 95%:** Intervalo com 95% de confiança para as previsões
- **IC 80%:** Intervalo com 80% de confiança (mais estreito)

### Análise de Custos

- **Custo Total:** Soma de todas as categorias de custo
- **Margem Bruta:** Receita - Custos Totais
- **Participação por Categoria:** Percentual de cada categoria no custo total

## 🔍 Monitoramento e Logs

O sistema inclui logging completo para monitoramento:

- **Logs de execução** em logs/
- **Diferentes níveis:** DEBUG, INFO, WARNING, ERROR
- **Rotação automática** de logs
- **Rastreamento de performance** e erros

Para visualizar logs em tempo real:

```bash
tail -f logs/global.log
```

## 🧪 Testes

O projeto inclui testes baseados em propriedades usando Hypothesis:

```bash
# Executar todos os testes
python -m pytest

# Executar testes específicos
python test_gerador_previsoes.py
python test_calculo_custos.py
```

## 🛠️ Personalização

### Modificar Configurações

Edite o arquivo `config.py` para ajustar:

- Período dos dados sintéticos
- Tipos de bolo disponíveis
- Parâmetros do modelo XGBoost
- Configurações do dashboard

### Adicionar Novos Feriados

Edite `utils/feriados_brasileiros.py` para incluir feriados regionais ou corporativos.

### Customizar Dashboard

Modifique `app/dashboard_streamlit.py` para adicionar novas visualizações ou métricas.

## 📚 Documentação Completa

### 📖 Guias do Usuário

- **`MANUAL_USUARIO_FINAL.md`** - Manual completo para usuários finais
- **`TUTORIAL_DASHBOARD.md`** - Tutorial passo a passo do dashboard
- **`GUIA_INTERPRETACAO_RESULTADOS.md`** - Como interpretar métricas e resultados
- **`GUIA_INSTALACAO_USO.md`** - Guia detalhado de instalação e uso

### 🔧 Documentação Técnica

- **`DOCUMENTACAO_CODIGO.md`** - Documentação técnica detalhada
- **`PIPELINE_USAGE.md`** - Como usar o pipeline principal
- **`DASHBOARD_INITIALIZATION.md`** - Inicialização e configuração do dashboard
- **`MANUTENCAO_SISTEMA.md`** - Guia de manutenção do sistema

### 📋 Guias Específicos

- `utils/README_configuracao.md` - Configurações avançadas
- `utils/README_logging.md` - Sistema de logging
- `utils/README_nomenclatura.md` - Padrões de nomenclatura
- Docstrings em todas as funções e classes

## 🤝 Contribuição

Para contribuir com o projeto:

1. Faça um fork do repositório
2. Crie uma branch para sua feature (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -am 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

## 📄 Licença

Este projeto é uma Prova de Conceito (POC) para fins educacionais e de demonstração.

## 📞 Suporte e Recursos

### 📚 Documentação Disponível

1. **`MANUAL_USUARIO_FINAL.md`** - **COMECE AQUI!** Manual completo para usuários
2. **`TUTORIAL_DASHBOARD.md`** - Tutorial detalhado do dashboard interativo
3. **`GUIA_INTERPRETACAO_RESULTADOS.md`** - Como interpretar métricas e análises
4. **`GUIA_INSTALACAO_USO.md`** - Guia técnico de instalação e configuração

### 🔧 Solução de Problemas

1. **Verifique os logs** em `logs/` para diagnóstico
2. **Execute validação** com `python scripts/validacao_completa_sistema.py`
3. **Consulte documentação** técnica em `DOCUMENTACAO_CODIGO.md`
4. **Use scripts de exemplo** em `scripts/exemplo_*`

### 🚨 Problemas Comuns

- **Dashboard não carrega**: Verifique porta e dependências
- **Dados não aparecem**: Execute `python main.py` primeiro
- **Erros de dependência**: Reinstale com `pip install -r requirements.txt`
- **Performance lenta**: Use filtros de período no dashboard

### 📈 Próximos Passos

1. **Explore o dashboard** - Use todas as seções disponíveis
2. **Personalize configurações** - Edite `config.py` conforme necessário
3. **Integre com dados reais** - Substitua dados sintéticos
4. **Expanda funcionalidades** - Adicione novos tipos de análise
