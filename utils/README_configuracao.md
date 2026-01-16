# Módulo de Configuração - POC Fábrica de Bolos ML

## Visão Geral

O módulo de configuração (`utils/configuracao.py`) gerencia todas as configurações do sistema POC Fábrica de Bolos ML, fornecendo:

- **Carregamento de parâmetros**: Configurações padrão e personalizadas
- **Validação de configurações**: Verificação automática de valores válidos
- **Documentação de parâmetros**: Documentação completa de todas as opções
- **Flexibilidade**: Suporte a configurações personalizadas via arquivo JSON

## Uso Básico

### Importação e Uso Simples

```python
from utils.configuracao import obter_configuracao

# Obter configuração completa
config = obter_configuracao()

# Obter seção específica
config_dados = obter_configuracao("dados")
config_modelo = obter_configuracao("modelo")
```

### Uso Avançado com Gerenciador

```python
from utils.configuracao import GerenciadorConfiguracao

# Criar gerenciador com configurações padrão
gerenciador = GerenciadorConfiguracao()

# Criar gerenciador com configuração personalizada
gerenciador = GerenciadorConfiguracao("minha_config.json")

# Acessar configurações
config_dados = gerenciador.obter_configuracao("dados")
config_completa = gerenciador.obter_configuracao()
```

## Seções de Configuração

### 1. Dados (`dados`)

Configurações para geração e processamento de dados sintéticos:

- `data_inicio`: Data de início do período (datetime)
- `data_fim`: Data de fim do período (datetime)
- `tipos_bolo`: Lista de tipos de bolos disponíveis
- `precos_unitarios`: Faixas de preços por tipo de bolo
- `quantidade_min/max`: Faixa de quantidades vendidas por dia
- `multiplicador_dezembro/feriado/fim_semana`: Multiplicadores sazonais

### 2. Custos (`custos`)

Configurações para cálculo de custos de produção:

- `custo_ingredientes/mao_obra/energia/logistica`: Faixas de custos diários
- `correlacao_volume`: Correlação entre custos e volume de produção

### 3. Modelo (`modelo`)

Configurações do modelo de Machine Learning:

- `parametros_xgboost`: Parâmetros do algoritmo XGBoost
- `tamanho_teste/validacao`: Proporções para divisão dos dados
- `features_temporais/lag`: Features a serem criadas
- `meses_previsao`: Número de meses para previsão futura

### 4. Dashboard (`dashboard`)

Configurações da interface Streamlit:

- `titulo`: Título da aplicação
- `porta`: Porta para execução
- `tema`: Tema visual (light/dark)
- `cores_tipos_bolo`: Cores para gráficos
- `altura/largura_grafico`: Dimensões dos gráficos

### 5. Caminhos (`caminhos`)

Configurações de diretórios:

- `dados_bronze/silver/gold`: Caminhos das camadas de dados
- `modelos`: Diretório para modelos treinados
- `logs`: Diretório para arquivos de log

### 6. Logging (`logging`)

Configurações do sistema de logs:

- `nivel`: Nível de logging (DEBUG, INFO, WARNING, ERROR)
- `formato`: Formato das mensagens
- `arquivo_log`: Caminho do arquivo de log
- `rotacao_logs`: Se deve fazer rotação de logs

### 7. Testes (`testes`)

Configurações para testes baseados em propriedades:

- `max_examples`: Número máximo de exemplos para testes Hypothesis
- `deadline`: Tempo limite para cada teste
- `tolerancia_float/percentual`: Tolerâncias para validações numéricas

## Configuração Personalizada

### Criando Arquivo de Configuração

Crie um arquivo JSON com as configurações que deseja alterar:

```json
{
  "dados": {
    "quantidade_min": 40,
    "quantidade_max": 600,
    "multiplicador_dezembro": 3.0
  },
  "modelo": {
    "meses_previsao": 18,
    "parametros_xgboost": {
      "n_estimators": 150,
      "max_depth": 8
    }
  },
  "dashboard": {
    "porta": 8502,
    "tema": "dark"
  }
}
```

### Carregando Configuração Personalizada

```python
from utils.configuracao import GerenciadorConfiguracao

# Carregar configuração personalizada
gerenciador = GerenciadorConfiguracao("minha_config.json")

# Verificar se foi carregada corretamente
print(f"Porta do dashboard: {gerenciador.config.dashboard.porta}")
```

## Validação de Configurações

O módulo valida automaticamente todas as configurações:

```python
from utils.configuracao import validar_configuracao_sistema

try:
    if validar_configuracao_sistema():
        print("✅ Todas as configurações são válidas!")
except ValueError as e:
    print(f"❌ Erro de configuração: {e}")
```

### Regras de Validação

- **Datas**: Data de fim deve ser posterior à data de início
- **Quantidades**: Valores devem ser positivos e mínimo < máximo
- **Multiplicadores**: Devem ser valores positivos
- **Custos**: Faixas devem ter valores positivos e mínimo < máximo
- **Modelo**: Tamanhos de divisão devem somar menos que 1
- **Dashboard**: Porta deve estar entre 1024-65535
- **Caminhos**: Diretórios são criados automaticamente se não existirem

## Utilitários

### Listar Configurações

```python
from utils.configuracao import listar_configuracoes_sistema

resumo = listar_configuracoes_sistema()
for secao, valores in resumo.items():
    print(f"{secao}: {valores}")
```

### Salvar Configuração Atual

```python
gerenciador = GerenciadorConfiguracao()
gerenciador.salvar_configuracao_atual("backup_config.json")
```

## Exemplos de Uso

### Exemplo 1: Configuração Básica

```python
from utils.configuracao import obter_configuracao

# Obter configuração de dados
config_dados = obter_configuracao("dados")

# Usar nas funções de geração de dados
tipos_bolo = config_dados.tipos_bolo
periodo = (config_dados.data_inicio, config_dados.data_fim)
```

### Exemplo 2: Configuração do Modelo

```python
from utils.configuracao import obter_configuracao

# Obter configuração do modelo
config_modelo = obter_configuracao("modelo")

# Usar no treinamento XGBoost
import xgboost as xgb
modelo = xgb.XGBRegressor(**config_modelo.parametros_xgboost)
```

### Exemplo 3: Configuração Personalizada para Desenvolvimento

```python
# Criar configuração para desenvolvimento
config_dev = {
    "dados": {
        "quantidade_min": 10,
        "quantidade_max": 100
    },
    "modelo": {
        "parametros_xgboost": {
            "n_estimators": 10  # Treinamento mais rápido
        }
    },
    "testes": {
        "max_examples": 20  # Testes mais rápidos
    }
}

# Salvar e usar
import json
with open("config_dev.json", "w") as f:
    json.dump(config_dev, f, indent=2)

gerenciador = GerenciadorConfiguracao("config_dev.json")
```

## Tratamento de Erros

O módulo fornece tratamento robusto de erros:

- **Arquivo não encontrado**: Usa configurações padrão com aviso
- **JSON inválido**: Levanta JSONDecodeError com detalhes
- **Configurações inválidas**: Levanta ValueError com descrição específica
- **Seções desconhecidas**: Emite avisos mas continua execução

## Logging

Todas as operações são registradas no sistema de logs:

```python
# Os logs incluem:
# - Carregamento de configurações personalizadas
# - Validações realizadas
# - Erros e avisos
# - Criação de diretórios
```

## Requisitos Atendidos

Este módulo atende aos seguintes requisitos do projeto:

- **Requisito 6.3**: Documentação completa de funções e parâmetros
- **Requisito 6.4**: Separação de responsabilidades em módulos distintos
- **Boas práticas**: Validação, tratamento de erros, logging estruturado

## Arquivo de Exemplo

Veja o arquivo `exemplo_configuracao_personalizada.json` na raiz do projeto para um exemplo completo de configuração personalizada.
