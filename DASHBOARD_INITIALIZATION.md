# Guia de Inicialização do Dashboard - POC Fábrica de Bolos ML

## Visão Geral

Este documento descreve como inicializar o dashboard Streamlit da POC Fábrica de Bolos ML, incluindo verificação de integridade, carregamento automático de dados e configurações personalizadas.

## Scripts Disponíveis

### 1. Script Principal de Inicialização

**Arquivo:** `scripts/inicializar_dashboard.py`

Script completo com todas as funcionalidades de inicialização, verificação de integridade e configuração.

### 2. Script de Conveniência

**Arquivo:** `iniciar_dashboard.py`

Wrapper simples para facilitar a inicialização do dashboard.

## Uso Básico

### Inicialização Padrão

```bash
# Usando o script de conveniência
python iniciar_dashboard.py

# Ou usando o script completo
python scripts/inicializar_dashboard.py
```

### Verificar Integridade do Sistema

```bash
python scripts/inicializar_dashboard.py --verificar
```

### Gerar Relatório de Integridade

```bash
python scripts/inicializar_dashboard.py --relatorio
```

## Opções Avançadas

### Especificar Porta Personalizada

```bash
python scripts/inicializar_dashboard.py --porta 8502
```

### Usar Configuração Personalizada

```bash
python scripts/inicializar_dashboard.py --config exemplo_configuracao_dashboard.json
```

### Modo Debug

```bash
python scripts/inicializar_dashboard.py --debug
```

### Saída Detalhada

```bash
python scripts/inicializar_dashboard.py --verbose
```

## Configuração Personalizada

### Arquivo de Configuração

O sistema suporta configurações personalizadas através de arquivos JSON. Um exemplo está disponível em `exemplo_configuracao_dashboard.json`.

#### Estrutura da Configuração

```json
{
  "titulo": "Título personalizado do dashboard",
  "icone_pagina": "🧁",
  "layout": "wide",
  "porta": 8502,
  "tema": "light",
  "cores": {
    "primaria": "#FF6B6B",
    "secundaria": "#4ECDC4",
    "sucesso": "#45B7D1",
    "aviso": "#FFA07A",
    "erro": "#FF6B6B"
  },
  "altura_grafico": 450,
  "template_plotly": "plotly_white",
  "filtros_padrao": {
    "periodo_historico": 730,
    "tipos_bolo_padrao": "Todos"
  },
  "cache_ttl": 600,
  "cache_max_entries": 200,
  "opcoes_avancadas": {
    "mostrar_alertas_detalhados": true,
    "habilitar_download_dados": true,
    "mostrar_metricas_tecnicas": true,
    "auto_refresh_segundos": 300
  },
  "personalizacao": {
    "logo_empresa": "",
    "rodape_personalizado": "© 2024 Fábrica de Bolos ML",
    "contato_suporte": "suporte@fabricabolos.com"
  }
}
```

### Aplicar Configuração Personalizada

```bash
python scripts/inicializar_dashboard.py --config minha_configuracao.json
```

## Verificação de Integridade

O script de inicialização verifica automaticamente:

### Componentes Verificados

1. **Estrutura de Diretórios**

   - Verifica se todos os diretórios necessários existem
   - Cria diretórios faltantes quando possível

2. **Dados Disponíveis**

   - Verifica arquivos nas camadas Bronze, Silver e Gold
   - Testa se arquivos podem ser lidos
   - Identifica dados vazios ou corrompidos
   - Verifica disponibilidade de previsões

3. **Modelos Treinados**

   - Procura modelos XGBoost disponíveis
   - Verifica metadados de performance
   - Identifica modelo mais recente

4. **Dependências Python**

   - Verifica se todas as bibliotecas necessárias estão instaladas
   - Obtém versões das dependências

5. **Configurações**
   - Valida configurações do dashboard
   - Verifica disponibilidade de portas

### Interpretação dos Resultados

#### Status OK (✅)

- Sistema pronto para uso
- Todos os componentes críticos funcionando
- Dashboard pode ser inicializado

#### Status com Problemas (❌)

- Componentes críticos com falhas
- Recomendações de correção fornecidas
- Inicialização pode falhar

#### Componentes Críticos

- Estrutura de diretórios
- Dados essenciais (diário, mensal, ML features)
- Dependências Python

#### Componentes Opcionais

- Modelos treinados (podem ser treinados posteriormente)
- Previsões (podem ser geradas posteriormente)
- Configurações personalizadas

## Carregamento Automático de Dados

### Dados Carregados Automaticamente

1. **Dados Diários Agregados**

   - Arquivo: `dados/gold/diario_agregado.csv`
   - Contém: Demanda diária, receita, custos

2. **Dados Mensais Agregados**

   - Arquivo: `dados/gold/mensal_agregado.csv`
   - Contém: Agregações mensais para análise

3. **Custos Mensais**

   - Arquivo: `dados/gold/custos_mensais_agregados.csv`
   - Contém: Custos por categoria e mês

4. **Previsões (Opcional)**
   - Arquivos: `dados/gold/previsoes_demanda_*.csv`
   - Contém: Previsões futuras com intervalos de confiança

### Validação de Dados

- Verifica se arquivos existem e podem ser lidos
- Testa se dados não estão vazios
- Valida estrutura básica dos dados
- Identifica período de cobertura dos dados

## Solução de Problemas

### Problemas Comuns

#### 1. Dependências Faltando

```
❌ Componente crítico com problemas: dependencias
💡 Instale dependências faltando: pip install scikit-learn
```

**Solução:**

```bash
pip install -r requirements.txt
```

#### 2. Dados Não Encontrados

```
❌ Componente crítico com problemas: dados
💡 Execute o pipeline completo: python main.py
```

**Solução:**

```bash
python main.py
```

#### 3. Modelo Não Disponível

```
⚠️ Modelo não disponível
💡 Treine o modelo: python main.py --etapa treinamento
```

**Solução:**

```bash
python main.py --etapa treinamento
```

#### 4. Porta em Uso

```
❌ Erro ao inicializar dashboard: porta 8501 em uso
```

**Solução:**

```bash
python scripts/inicializar_dashboard.py --porta 8502
```

### Logs e Diagnóstico

#### Localização dos Logs

- Diretório: `logs/`
- Arquivo principal: `dashboard_streamlit.log`
- Relatórios de integridade: `relatorio_integridade_dashboard_*.txt`

#### Modo Verbose

```bash
python scripts/inicializar_dashboard.py --verbose
```

#### Modo Debug

```bash
python scripts/inicializar_dashboard.py --debug
```

## Fluxo de Inicialização

### 1. Verificação de Integridade

- Verifica todos os componentes do sistema
- Identifica problemas críticos
- Gera recomendações de correção

### 2. Carregamento de Dados

- Carrega automaticamente dados necessários
- Valida integridade dos dados
- Prepara dados para visualização

### 3. Configuração do Dashboard

- Aplica configurações (padrão ou personalizada)
- Configura tema e layout
- Define parâmetros de cache

### 4. Inicialização do Streamlit

- Inicia servidor na porta especificada
- Configura parâmetros de segurança
- Disponibiliza dashboard para acesso

## Exemplos de Uso

### Inicialização Completa com Verificação

```bash
# Verificar integridade primeiro
python scripts/inicializar_dashboard.py --verificar

# Se OK, inicializar dashboard
python scripts/inicializar_dashboard.py
```

### Configuração Personalizada para Produção

```bash
# Criar configuração personalizada
cp exemplo_configuracao_dashboard.json producao_config.json

# Editar configuração conforme necessário
# Inicializar com configuração personalizada
python scripts/inicializar_dashboard.py --config producao_config.json --porta 8080
```

### Desenvolvimento e Debug

```bash
# Modo debug com saída detalhada
python scripts/inicializar_dashboard.py --debug --verbose
```

### Monitoramento e Relatórios

```bash
# Gerar relatório de integridade
python scripts/inicializar_dashboard.py --relatorio

# Verificar status sem inicializar
python scripts/inicializar_dashboard.py --verificar
```

## Integração com Pipeline

O script de inicialização integra-se com o pipeline principal:

### Dependências do Pipeline

- Dados gerados: `python main.py --etapa geracao`
- Processamento: `python main.py --etapa bronze-silver --etapa silver-gold`
- Modelo treinado: `python main.py --etapa treinamento`
- Previsões: `python main.py --etapa previsao`

### Execução Sequencial

```bash
# 1. Executar pipeline completo
python main.py

# 2. Inicializar dashboard
python scripts/inicializar_dashboard.py
```

## Considerações de Segurança

### Configurações de Rede

- Dashboard configurado para acesso local por padrão
- CORS desabilitado para desenvolvimento
- XSRF protection desabilitado para desenvolvimento

### Configurações de Produção

Para uso em produção, considere:

- Habilitar autenticação
- Configurar HTTPS
- Restringir acesso por IP
- Habilitar proteções de segurança

## Suporte e Manutenção

### Logs de Sistema

- Monitore logs em `logs/dashboard_streamlit.log`
- Relatórios de integridade salvos automaticamente
- Use modo verbose para diagnóstico detalhado

### Atualizações de Configuração

- Configurações podem ser atualizadas sem reiniciar
- Use `--config` para aplicar novas configurações
- Teste configurações com `--verificar` primeiro

### Backup e Recuperação

- Faça backup de configurações personalizadas
- Mantenha logs de integridade para histórico
- Use relatórios para documentar estado do sistema
