# Manual do Usuário Final - POC Fábrica de Bolos ML

## 📋 Bem-vindo à POC Fábrica de Bolos ML

Este manual fornece tudo que você precisa saber para usar efetivamente a Prova de Conceito (POC) de Machine Learning para análise de demanda e custos de uma fábrica de bolos.

### 🎯 O que é este Sistema?

A POC Fábrica de Bolos ML é uma solução completa que:

- **Gera dados sintéticos** realistas de 5 anos de operação
- **Processa dados** em arquitetura medallion (Bronze/Silver/Gold)
- **Treina modelos** XGBoost para previsão de demanda
- **Analisa custos** e estima custos futuros
- **Fornece dashboard** interativo para visualização

### 🏆 Benefícios para seu Negócio

- **📈 Previsões Precisas**: Antecipe demanda com 85%+ de precisão
- **💰 Otimização de Custos**: Identifique oportunidades de redução
- **🎯 Planejamento Estratégico**: Prepare-se para sazonalidade e feriados
- **📊 Decisões Baseadas em Dados**: Substitua intuição por análise
- **⚡ Eficiência Operacional**: Otimize produção e estoque

## 🚀 Início Rápido (5 Minutos)

### Passo 1: Verificar Pré-requisitos

```bash
# Verificar Python
python --version  # Deve ser 3.8+

# Verificar pip
pip --version
```

### Passo 2: Instalar Sistema

```bash
# Clonar repositório
git clone <url-do-repositorio>
cd fabrica-bolos-ml

# Instalar dependências
pip install -r requirements.txt
```

### Passo 3: Executar Pipeline Completo

```bash
# Executar tudo de uma vez (15-20 minutos)
python main.py
```

### Passo 4: Iniciar Dashboard

```bash
# Iniciar dashboard interativo
python scripts/inicializar_dashboard.py
```

### Passo 5: Acessar Dashboard

Abra seu navegador em: http://localhost:8501

**🎉 Pronto! Você já pode explorar os resultados.**

## 📊 Usando o Dashboard

### Primeira Vez no Dashboard

#### 1. Carregue os Dados

- Na barra lateral, clique em **"🔄 Carregar Dados"**
- Aguarde confirmação: **"✅ Dados carregados com sucesso!"**

#### 2. Explore a Visão Geral

- Comece pela seção **"📈 Visão Geral"**
- Observe as métricas principais e alertas
- Verifique se há problemas críticos (alertas vermelhos)

#### 3. Analise a Demanda Histórica

- Vá para **"📊 Demanda Histórica"**
- Use filtros para explorar períodos específicos
- Observe padrões e tendências

#### 4. Examine as Previsões

- Acesse **"🔮 Previsões"**
- Analise projeções para os próximos 12 meses
- Note os intervalos de confiança

#### 5. Revise os Custos

- Entre em **"💰 Análise de Custos"**
- Examine distribuição por categoria
- Identifique oportunidades de otimização

### Navegação Detalhada

#### 📈 Visão Geral - Seu Painel de Controle

**O que você vê:**

- **Métricas Principais**: Demanda total, receita, custos, margem
- **Performance do Modelo**: RMSE, MAE, R², MAPE
- **KPIs de Negócio**: Crescimento, eficiência, volatilidade
- **Alertas**: Problemas que requerem atenção

**Como interpretar:**

- **Verde**: Tudo funcionando bem
- **Amarelo**: Atenção necessária
- **Vermelho**: Ação imediata requerida

**Ações recomendadas:**

1. Sempre comece aqui para ter visão geral
2. Resolva alertas vermelhos primeiro
3. Use métricas para avaliar performance geral

#### 📊 Demanda Histórica - Entenda seus Padrões

**Filtros disponíveis:**

- **Período**: Selecione datas específicas
- **Tipos de Bolo**: Escolha quais analisar
- **Visualizações**: Feriados, fins de semana, médias móveis

**O que procurar:**

- **Tendências**: Crescimento ou declínio ao longo do tempo
- **Sazonalidade**: Picos em dezembro, padrões mensais
- **Anomalias**: Valores muito altos ou baixos
- **Padrões Semanais**: Diferenças entre dias da semana

**Dicas práticas:**

- Use média móvel para ver tendências mais claras
- Destaque feriados para entender impactos
- Compare diferentes tipos de bolo

#### 🔮 Previsões - Planeje o Futuro

**Elementos principais:**

- **Linha Azul**: Dados históricos reais
- **Linha Vermelha**: Previsões futuras
- **Áreas Sombreadas**: Intervalos de confiança (80% e 95%)
- **Tabela**: Valores numéricos das previsões

**Como usar para planejamento:**

- **Valor Central**: Use para planejamento base
- **Limite Superior (IC 95%)**: Para dimensionar capacidade máxima
- **Limite Inferior (IC 95%)**: Para planejamento conservador

**Exemplo prático:**

```
Previsão Janeiro: 500 bolos
IC 95%: [420, 580]
Planejamento:
- Base: 500 bolos
- Capacidade: 580 bolos
- Mínimo: 420 bolos
```

#### 💰 Análise de Custos - Otimize seus Gastos

**Visualizações principais:**

- **Gráfico de Barras**: Custos mensais por categoria
- **Gráfico de Pizza**: Distribuição percentual
- **Correlação**: Relação entre demanda e custos

**Categorias de custo:**

- **Ingredientes**: Matérias-primas (40-50% ideal)
- **Mão de Obra**: Pessoal (25-35% ideal)
- **Energia**: Eletricidade, gás (10-15% ideal)
- **Logística**: Transporte, distribuição (10-20% ideal)

**Oportunidades de otimização:**

- Categoria com maior crescimento = prioridade
- Custos fixos altos = oportunidade de diluição
- Variabilidade excessiva = necessidade de controle

#### 🎯 Impacto de Feriados - Maximize Oportunidades

**Ranking de feriados:**

- **Alto Impacto**: Natal, Dia das Mães, Páscoa
- **Médio Impacto**: Dia dos Namorados, Festa Junina
- **Baixo Impacto**: Feriados cívicos

**Estratégias por impacto:**

- **Alto**: Aumentar produção 50-100%, campanhas especiais
- **Médio**: Aumentar produção 20-50%, promoções direcionadas
- **Baixo**: Manter operação normal

## 📈 Interpretando os Resultados

### Métricas de Qualidade do Modelo

#### RMSE (Root Mean Square Error)

- **O que é**: Erro médio das previsões em unidades (bolos)
- **Como ler**: Menor é melhor
- **Bom**: < 100 bolos
- **Ruim**: > 200 bolos

#### MAE (Mean Absolute Error)

- **O que é**: Erro médio absoluto das previsões
- **Como ler**: Menor é melhor
- **Bom**: < 60 bolos
- **Ruim**: > 120 bolos

#### R² (Coeficiente de Determinação)

- **O que é**: Percentual da variação explicada pelo modelo
- **Como ler**: Próximo de 1.0 é melhor
- **Excelente**: > 0.90 (explica >90%)
- **Ruim**: < 0.50 (explica <50%)

#### MAPE (Mean Absolute Percentage Error)

- **O que é**: Erro percentual médio
- **Como ler**: Menor é melhor
- **Excelente**: < 10%
- **Ruim**: > 30%

### Intervalos de Confiança

#### IC 95% (Intervalo de 95% de Confiança)

- **Significado**: 95% de chance do valor real estar neste intervalo
- **Uso**: Planejamento conservador, dimensionamento de capacidade
- **Exemplo**: Se previsão é 500 ± 80, há 95% de chance de estar entre 420-580

#### IC 80% (Intervalo de 80% de Confiança)

- **Significado**: 80% de chance do valor real estar neste intervalo
- **Uso**: Planejamento otimista, operação eficiente
- **Exemplo**: Intervalo mais estreito, menor margem de segurança

### Análise de Custos

#### Margem Bruta

```
Margem = (Receita - Custos) / Receita × 100
Exemplo: (R$ 80.000 - R$ 50.000) / R$ 80.000 = 37,5%
```

#### Eficiência de Produção

```
Eficiência = Receita / Custos
Exemplo: R$ 80.000 / R$ 50.000 = 1,6x
Cada R$ 1 investido gera R$ 1,60 de receita
```

#### Custo por Unidade

```
Custo/Bolo = Custo Total / Quantidade Produzida
Exemplo: R$ 50.000 / 10.000 = R$ 5,00 por bolo
```

## 🎯 Casos de Uso Práticos

### Caso 1: Planejamento de Produção para Dezembro

**Situação**: Preparar produção para o Natal

**Passos:**

1. **Analise histórico**: Vá para "Demanda Histórica", filtre dezembro dos anos anteriores
2. **Verifique sazonalidade**: Observe aumento típico em dezembro
3. **Consulte previsões**: Veja projeção para dezembro atual
4. **Use intervalos**: Planeje para limite superior do IC 95%
5. **Considere custos**: Verifique impacto no custo por categoria

**Exemplo de resultado:**

```
Dezembro histórico: +60% vs média anual
Previsão dezembro: 800 bolos (IC 95%: 720-880)
Planejamento: Produzir 880 bolos
Custo adicional estimado: +45% (ingredientes +50%, mão obra +40%)
```

### Caso 2: Otimização de Custos

**Situação**: Reduzir custos sem impactar qualidade

**Passos:**

1. **Analise composição**: Vá para "Análise de Custos"
2. **Identifique categoria crítica**: Maior crescimento ou participação
3. **Examine correlação**: Veja relação com demanda
4. **Compare com benchmarks**: Use médias históricas
5. **Defina metas**: Estabeleça targets de redução

**Exemplo de resultado:**

```
Ingredientes: 55% dos custos (ideal: 45%)
Crescimento: +15% nos últimos 6 meses
Oportunidade: Renegociar fornecedores, otimizar receitas
Meta: Reduzir para 50% em 3 meses
Impacto: Economia de R$ 5.000/mês
```

### Caso 3: Lançamento de Novo Produto

**Situação**: Avaliar viabilidade de novo tipo de bolo

**Passos:**

1. **Analise demanda por tipo**: Use filtros em "Demanda Histórica"
2. **Identifique padrões**: Veja quais tipos têm melhor performance
3. **Avalie sazonalidade**: Entenda quando cada tipo vende mais
4. **Estime custos**: Use estrutura de custos existente
5. **Projete cenários**: Use previsões para estimar potencial

**Exemplo de resultado:**

```
Bolo de chocolate: Melhor performance (30% da demanda)
Sazonalidade: Picos em junho (Festa Junina) e dezembro
Custo estimado: R$ 6,00 por unidade
Demanda projetada: 200 bolos/mês
ROI estimado: 25% de margem
```

## 🚨 Solução de Problemas

### Problemas Comuns e Soluções

#### Dashboard não carrega

**Sintomas**: Página em branco, erro de conexão
**Soluções**:

```bash
# Verificar instalação
pip install streamlit

# Tentar porta diferente
streamlit run app/dashboard_streamlit.py --server.port 8502

# Verificar logs
tail -f logs/dashboard_streamlit.log
```

#### Dados não aparecem

**Sintomas**: Gráficos vazios, mensagens de erro
**Soluções**:

1. Verificar se pipeline foi executado: `ls dados/gold/`
2. Executar pipeline completo: `python main.py`
3. Recarregar dados no dashboard

#### Previsões muito imprecisas

**Sintomas**: MAPE > 30%, R² < 0.5
**Possíveis causas**:

- Dados insuficientes ou de baixa qualidade
- Padrões muito complexos para o modelo
- Fatores externos não capturados

**Soluções**:

1. Verificar qualidade dos dados
2. Aumentar período de treinamento
3. Incluir mais variáveis explicativas
4. Ajustar parâmetros do modelo

#### Alertas de qualidade constantes

**Sintomas**: Muitos alertas vermelhos/amarelos
**Ações**:

1. Ler detalhes dos alertas
2. Verificar dados na camada Bronze
3. Executar validação completa: `python scripts/validacao_completa_sistema.py`
4. Regenerar dados se necessário

### Quando Buscar Ajuda

#### Consulte os Logs

```bash
# Log geral
tail -f logs/global.log

# Log específico do dashboard
tail -f logs/dashboard_streamlit.log

# Log do treinamento
tail -f logs/treinamento_modelo.log
```

#### Execute Validações

```bash
# Validação completa do sistema
python scripts/validacao_completa_sistema.py

# Validação de integridade
python scripts/validacao_integridade_sistema.py
```

#### Documentação Adicional

- `DOCUMENTACAO_CODIGO.md`: Documentação técnica
- `utils/README_*.md`: Guias específicos
- Docstrings no código: Documentação das funções

## 🎓 Melhores Práticas

### Para Gestores

#### Tomada de Decisão

1. **Múltiplas Métricas**: Não se baseie em uma única métrica
2. **Contexto**: Considere fatores externos (economia, concorrência)
3. **Validação**: Compare previsões com realizações regularmente
4. **Documentação**: Registre decisões e suas bases

#### Planejamento

1. **Cenários**: Use intervalos de confiança para diferentes cenários
2. **Flexibilidade**: Mantenha capacidade de ajuste
3. **Monitoramento**: Acompanhe KPIs regularmente
4. **Revisão**: Atualize análises mensalmente

### Para Operações

#### Uso Diário

1. **Rotina**: Verifique dashboard diariamente
2. **Alertas**: Responda a alertas críticos imediatamente
3. **Tendências**: Monitore mudanças nos padrões
4. **Feedback**: Reporte anomalias observadas

#### Manutenção

1. **Dados**: Mantenha dados atualizados
2. **Backup**: Faça backup regular
3. **Validação**: Execute validações semanalmente
4. **Treinamento**: Mantenha equipe treinada

### Para Analistas

#### Análise

1. **Validação Cruzada**: Use múltiplos métodos
2. **Robustez**: Teste estabilidade dos resultados
3. **Sensibilidade**: Teste diferentes parâmetros
4. **Limitações**: Sempre mencione limitações

#### Comunicação

1. **Clareza**: Use linguagem acessível
2. **Visualizações**: Escolha gráficos apropriados
3. **Contexto**: Forneça contexto de negócio
4. **Ações**: Sugira ações práticas

## 📚 Recursos de Aprendizado

### Tutoriais Específicos

- `TUTORIAL_DASHBOARD.md`: Guia completo do dashboard
- `GUIA_INTERPRETACAO_RESULTADOS.md`: Como interpretar métricas
- `GUIA_INSTALACAO_USO.md`: Instalação e configuração

### Documentação Técnica

- `DOCUMENTACAO_CODIGO.md`: Documentação do código
- `PIPELINE_USAGE.md`: Como usar o pipeline principal
- `DASHBOARD_INITIALIZATION.md`: Inicialização do dashboard

### Scripts Úteis

- `scripts/validacao_completa_sistema.py`: Validação completa
- `scripts/manutencao_logs.py`: Limpeza de logs
- `scripts/backup_automatico_modelos.py`: Backup de modelos

## 🔄 Ciclo de Uso Recomendado

### Diário (5 minutos)

1. Abrir dashboard
2. Verificar alertas críticos
3. Observar métricas principais
4. Responder a anomalias

### Semanal (30 minutos)

1. Análise detalhada de tendências
2. Comparação previsões vs realizações
3. Revisão de custos
4. Planejamento da semana seguinte

### Mensal (2 horas)

1. Análise completa de performance
2. Atualização de previsões
3. Revisão de estratégias
4. Planejamento do mês seguinte
5. Retreinamento do modelo se necessário

### Trimestral (4 horas)

1. Análise de sazonalidade
2. Revisão de impacto de feriados
3. Otimização de custos
4. Planejamento estratégico
5. Avaliação de ROI do sistema

## 🎯 Próximos Passos

### Após Dominar o Básico

1. **Personalize**: Ajuste configurações em `config.py`
2. **Expanda**: Adicione novos tipos de análise
3. **Integre**: Conecte com sistemas existentes
4. **Automatize**: Configure execução automática

### Evolução do Sistema

1. **Dados Reais**: Substitua dados sintéticos por reais
2. **Mais Variáveis**: Inclua fatores externos (clima, economia)
3. **Modelos Avançados**: Teste outros algoritmos
4. **Tempo Real**: Implemente atualizações automáticas

### Expansão de Uso

1. **Outros Produtos**: Adapte para diferentes produtos
2. **Múltiplas Lojas**: Expanda para rede de lojas
3. **Fornecedores**: Inclua análise de fornecedores
4. **Clientes**: Adicione segmentação de clientes

---

**🎉 Parabéns!** Você agora tem todas as ferramentas necessárias para usar efetivamente a POC Fábrica de Bolos ML. Lembre-se: a prática leva à perfeição. Quanto mais você usar o sistema, melhor será sua capacidade de extrair insights valiosos para seu negócio.

**💡 Dica Final**: Mantenha este manual como referência e não hesite em explorar todas as funcionalidades. O sistema foi projetado para ser intuitivo, mas também poderoso - há sempre algo novo para descobrir!
