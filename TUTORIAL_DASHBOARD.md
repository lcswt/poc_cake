# Tutorial Completo do Dashboard - POC Fábrica de Bolos ML

## 📋 Introdução

Este tutorial fornece um guia passo a passo para usar o dashboard interativo da POC Fábrica de Bolos ML. O dashboard foi desenvolvido em Streamlit e oferece visualizações avançadas para análise de demanda, custos e previsões.

## 🚀 Iniciando o Dashboard

### Método 1: Inicialização Automática (Recomendado)

```bash
# Usar o script de inicialização que verifica integridade
python scripts/inicializar_dashboard.py
```

### Método 2: Inicialização Direta

```bash
# Iniciar diretamente o Streamlit
streamlit run app/dashboard_streamlit.py
```

### Método 3: Script de Conveniência

```bash
# Usar o wrapper simplificado
python iniciar_dashboard.py
```

**Acesso:** Após a inicialização, acesse http://localhost:8501 no seu navegador.

## 🧭 Navegação do Dashboard

### Barra Lateral (Sidebar)

A barra lateral contém:

#### 📊 Status dos Dados

- **Botão "Carregar Dados"**: Carrega automaticamente todos os dados da camada Gold
- **Indicadores de Status**: Mostra quais dados foram carregados com sucesso
- **Botão "Recarregar"**: Atualiza os dados sem reiniciar o dashboard

#### 🧭 Menu de Navegação

- **📈 Visão Geral**: Métricas principais e KPIs
- **📊 Demanda Histórica**: Análise temporal da demanda
- **🔮 Previsões**: Projeções futuras com intervalos de confiança
- **💰 Análise de Custos**: Breakdown de custos por categoria
- **🎯 Impacto de Feriados**: Análise específica de feriados brasileiros
- **📅 Padrões Semanais**: Diferenças entre fins de semana e dias úteis
- **🌊 Sazonalidade**: Padrões mensais e trimestrais
- **⚙️ Configurações**: Parâmetros do sistema

#### ℹ️ Informações do Sistema

- **Período dos dados**: Data de início e fim dos dados carregados
- **Total de registros**: Quantidade de registros disponíveis
- **Status de integridade**: Indicadores de qualidade dos dados

## 📈 Seção: Visão Geral

### Funcionalidades Principais

#### 🚨 Alertas de Qualidade

- **Alertas Críticos**: Problemas que requerem atenção imediata
- **Avisos de Qualidade**: Questões menores de qualidade dos dados
- **Recomendações**: Sugestões para melhorar a qualidade

#### 📊 Métricas Principais

- **🧁 Demanda Total**: Total de bolos vendidos no período
- **💰 Receita Total**: Receita total gerada
- **💸 Custo Total**: Custos totais de produção
- **📊 Margem Total**: Lucro bruto e percentual de margem

#### 🤖 Performance do Modelo

- **📈 RMSE**: Root Mean Square Error (menor é melhor)
- **📊 MAE**: Mean Absolute Error (menor é melhor)
- **🎯 R²**: Coeficiente de determinação (próximo de 1.0 é melhor)
- **📉 MAPE**: Mean Absolute Percentage Error (menor é melhor)

#### 📊 KPIs de Negócio

- **📈 Crescimento Demanda**: Comparação dos últimos 30 dias
- **⚡ Eficiência Produção**: Receita por real investido
- **📊 Volatilidade Demanda**: Estabilidade da demanda
- **🎯 Dias Acima da Média**: Frequência de picos de demanda

#### 🚨 Painel de Monitoramento

- **Status do Sistema**: Integridade geral dos dados
- **Performance do Modelo**: Qualidade das previsões
- **Qualidade dos Dados**: Atualização e completude
- **Alertas Críticos**: Problemas que requerem ação

### Como Interpretar

#### Cores dos Indicadores

- **🟢 Verde**: Status normal, sem problemas
- **🟡 Amarelo**: Atenção necessária, mas não crítico
- **🔴 Vermelho**: Problema crítico que requer ação imediata

#### Métricas de Performance

- **RMSE/MAE**: Valores menores indicam previsões mais precisas
- **R²**: Valores próximos de 1.0 indicam melhor ajuste do modelo
- **MAPE**: Valores abaixo de 15% são considerados excelentes

## 📊 Seção: Demanda Histórica

### Filtros Disponíveis

#### 🔍 Filtros de Período

- **Data Início/Fim**: Selecione o período específico para análise
- **Período Pré-definido**: Últimos 30, 90, 365 dias

#### 🧁 Filtros por Tipo de Bolo

- **Seleção Múltipla**: Escolha quais tipos de bolo analisar
- **Todos os Tipos**: Visualização agregada de todos os tipos

#### ⚙️ Opções de Visualização

- **🎯 Destacar Feriados**: Marca feriados brasileiros no gráfico
- **📅 Destacar Fins de Semana**: Destaca sábados e domingos
- **📈 Média Móvel**: Linha de tendência de 7 dias

### Visualizações Disponíveis

#### 📈 Gráfico Principal de Demanda

- **Linha Temporal**: Demanda diária ao longo do tempo
- **Marcadores Especiais**: Feriados e fins de semana destacados
- **Média Móvel**: Tendência suavizada para identificar padrões

#### 📊 Gráfico por Tipo de Bolo

- **Séries Múltiplas**: Uma linha para cada tipo de bolo
- **Cores Distintas**: Cada tipo tem sua cor específica
- **Interatividade**: Clique na legenda para mostrar/ocultar tipos

#### 📅 Análise Semanal

- **Padrão por Dia da Semana**: Média de demanda por dia
- **Comparação Fins de Semana**: Diferenças entre dias úteis e fins de semana

### Como Usar

1. **Selecione o Período**: Use os filtros de data na barra lateral
2. **Escolha os Tipos**: Selecione quais tipos de bolo analisar
3. **Configure Visualização**: Ative/desative destacamentos conforme necessário
4. **Analise Padrões**: Observe tendências, sazonalidade e anomalias
5. **Explore Detalhes**: Use o zoom e hover para ver valores específicos

### Interpretação dos Resultados

#### Padrões Normais

- **Crescimento Gradual**: Tendência de aumento ao longo do tempo
- **Sazonalidade**: Picos regulares em dezembro e feriados
- **Padrão Semanal**: Maior demanda nos fins de semana

#### Anomalias a Observar

- **Quedas Bruscas**: Reduções súbitas de mais de 50%
- **Picos Inexplicados**: Aumentos não relacionados a feriados
- **Lacunas nos Dados**: Períodos sem registros

## 🔮 Seção: Previsões

### Funcionalidades

#### 📈 Gráfico de Previsões

- **Dados Históricos**: Linha azul com dados reais
- **Previsões Futuras**: Linha vermelha com projeções
- **Intervalos de Confiança**: Áreas sombreadas (80% e 95%)
- **Ponto de Transição**: Marca clara entre histórico e previsão

#### 📊 Métricas de Confiança

- **Intervalo 95%**: Faixa com 95% de probabilidade
- **Intervalo 80%**: Faixa com 80% de probabilidade (mais estreita)
- **Previsão Pontual**: Valor mais provável

#### 📋 Tabela de Previsões

- **Valores Mensais**: Previsões para os próximos 12 meses
- **Limites Superior/Inferior**: Intervalos de confiança
- **Crescimento**: Variação percentual mês a mês

### Interpretação das Previsões

#### Qualidade das Previsões

- **Intervalos Estreitos**: Maior confiança nas previsões
- **Intervalos Largos**: Maior incerteza, requer atenção
- **Tendência Consistente**: Padrão coerente com histórico

#### Fatores que Afetam a Precisão

- **Sazonalidade**: Padrões regulares são mais previsíveis
- **Feriados**: Impactos conhecidos melhoram a precisão
- **Volatilidade**: Dados mais estáveis geram previsões melhores

### Como Usar as Previsões

1. **Planejamento de Produção**: Use valores pontuais para planejamento base
2. **Gestão de Estoque**: Considere limites superiores para segurança
3. **Análise de Cenários**: Use intervalos para planejamento de contingência
4. **Monitoramento**: Compare realizações com previsões regularmente

## 💰 Seção: Análise de Custos

### Visualizações de Custos

#### 📊 Custos Mensais por Categoria

- **Gráfico de Barras Empilhadas**: Mostra composição dos custos
- **4 Categorias**: Ingredientes, Mão de Obra, Energia, Logística
- **Tendência Temporal**: Evolução dos custos ao longo do tempo

#### 🥧 Distribuição de Custos

- **Gráfico de Pizza**: Participação percentual de cada categoria
- **Valores Absolutos**: Montantes em reais por categoria
- **Comparação Períodos**: Mudanças na composição ao longo do tempo

#### 📈 Correlação Demanda vs Custos

- **Gráfico de Dispersão**: Relação entre volume e custos
- **Linha de Tendência**: Correlação estatística
- **Coeficiente R²**: Força da correlação

### Métricas de Custos

#### 💰 Custos Totais

- **Valor Absoluto**: Total em reais no período
- **Custo por Unidade**: Custo médio por bolo produzido
- **Variação Percentual**: Mudança em relação ao período anterior

#### 📊 Eficiência Operacional

- **Margem Bruta**: Receita menos custos totais
- **Margem Percentual**: Percentual de lucro sobre receita
- **Custo/Receita**: Proporção de custos na receita

### Análise de Tendências

#### 📈 Crescimento de Custos

- **Taxa Mensal**: Crescimento médio mensal dos custos
- **Sazonalidade**: Variações sazonais nos custos
- **Projeções**: Estimativas de custos futuros

#### ⚡ Oportunidades de Otimização

- **Categorias Críticas**: Custos com maior crescimento
- **Eficiência por Categoria**: Custos que mais impactam a margem
- **Benchmarks**: Comparação com médias históricas

## 🎯 Seção: Impacto de Feriados

### Análise de Feriados Brasileiros

#### 📊 Ranking de Feriados

- **Impacto na Demanda**: Ordenação por maior impacto
- **Variação Percentual**: Aumento/diminuição da demanda
- **Significância Estatística**: Confiabilidade do impacto medido

#### 📈 Gráfico de Impacto

- **Barras Horizontais**: Impacto percentual por feriado
- **Cores Indicativas**: Verde (positivo), Vermelho (negativo)
- **Valores Numéricos**: Percentuais exatos de variação

#### 📅 Calendário de Feriados

- **Feriados Fixos**: Datas que não mudam (ex: Natal)
- **Feriados Móveis**: Datas variáveis (ex: Páscoa, Carnaval)
- **Impacto Histórico**: Média de impacto de cada feriado

### Feriados Analisados

#### 🎄 Feriados de Alto Impacto

- **Natal (25/12)**: Tradicionalmente o maior pico
- **Dia das Mães**: Segundo maior impacto
- **Páscoa**: Variação significativa na demanda

#### 🎊 Feriados de Médio Impacto

- **Ano Novo**: Impacto moderado
- **Dia dos Namorados**: Aumento na demanda
- **Festa Junina**: Sazonalidade regional

#### 📊 Feriados de Baixo Impacto

- **Feriados Cívicos**: Impacto mínimo na demanda
- **Feriados Regionais**: Variação local

### Interpretação dos Resultados

#### Planejamento Estratégico

- **Produção Extra**: Aumente produção antes de feriados de alto impacto
- **Gestão de Estoque**: Prepare estoque adequado
- **Campanhas Marketing**: Foque em feriados com maior retorno

#### Análise de Oportunidades

- **Feriados Subutilizados**: Potencial para campanhas específicas
- **Padrões Regionais**: Adaptação para mercados locais
- **Novos Produtos**: Desenvolvimento para ocasiões específicas

## 📊 Interpretação Avançada dos Resultados

### Métricas Estatísticas

#### 📈 Métricas de Precisão do Modelo

- **RMSE (Root Mean Square Error)**

  - **Definição**: Raiz quadrada da média dos erros ao quadrado
  - **Interpretação**: Menor valor = melhor precisão
  - **Bom**: < 100 unidades
  - **Aceitável**: 100-200 unidades
  - **Ruim**: > 200 unidades

- **MAE (Mean Absolute Error)**

  - **Definição**: Média dos valores absolutos dos erros
  - **Interpretação**: Erro médio em unidades
  - **Bom**: < 50 unidades
  - **Aceitável**: 50-100 unidades
  - **Ruim**: > 100 unidades

- **R² (Coeficiente de Determinação)**

  - **Definição**: Proporção da variância explicada pelo modelo
  - **Interpretação**: Qualidade do ajuste (0 a 1)
  - **Excelente**: > 0.9
  - **Bom**: 0.7-0.9
  - **Aceitável**: 0.5-0.7
  - **Ruim**: < 0.5

- **MAPE (Mean Absolute Percentage Error)**
  - **Definição**: Erro percentual médio absoluto
  - **Interpretação**: Erro como percentual da demanda real
  - **Excelente**: < 10%
  - **Bom**: 10-20%
  - **Aceitável**: 20-30%
  - **Ruim**: > 30%

#### 📊 Intervalos de Confiança

- **IC 95%**: 95% de probabilidade do valor real estar neste intervalo
- **IC 80%**: 80% de probabilidade (intervalo mais estreito)
- **Uso Prático**:
  - IC 95% para planejamento conservador
  - IC 80% para planejamento otimista
  - Valor pontual para planejamento base

### Análise de Tendências

#### 📈 Identificação de Padrões

- **Tendência Linear**: Crescimento/declínio constante
- **Sazonalidade**: Padrões que se repetem anualmente
- **Ciclicidade**: Padrões de longo prazo (2-3 anos)
- **Irregularidades**: Eventos únicos ou anomalias

#### 🔍 Detecção de Anomalias

- **Outliers Estatísticos**: Valores fora do padrão normal
- **Mudanças Estruturais**: Alterações permanentes no padrão
- **Eventos Especiais**: Impactos de fatores externos
- **Erros de Dados**: Problemas na coleta ou processamento

### Análise de Custos Avançada

#### 💰 Estrutura de Custos

- **Custos Fixos vs Variáveis**: Identificação da natureza dos custos
- **Elasticidade**: Como custos respondem a mudanças na demanda
- **Economias de Escala**: Redução de custo unitário com volume
- **Pontos de Inflexão**: Volumes onde custos mudam de comportamento

#### 📊 Análise de Margem

- **Margem Bruta**: (Receita - Custos) / Receita
- **Margem Operacional**: Considerando custos operacionais
- **Ponto de Equilíbrio**: Volume mínimo para cobrir custos
- **Alavancagem Operacional**: Sensibilidade da margem ao volume

## 🚨 Solução de Problemas

### Problemas Comuns no Dashboard

#### 🔄 Dashboard Não Carrega

**Sintomas**: Página em branco ou erro de conexão
**Soluções**:

```bash
# Verificar se o Streamlit está instalado
pip install streamlit

# Tentar porta diferente
streamlit run app/dashboard_streamlit.py --server.port 8502

# Verificar logs
tail -f logs/dashboard_streamlit.log
```

#### 📊 Dados Não Aparecem

**Sintomas**: Gráficos vazios ou mensagens de erro
**Soluções**:

1. **Verificar se dados existem**:
   ```bash
   ls dados/gold/
   ```
2. **Executar pipeline completo**:
   ```bash
   python main.py
   ```
3. **Recarregar dados no dashboard**: Clique em "Recarregar Dados"

#### 🐌 Dashboard Lento

**Sintomas**: Carregamento demorado, interface travando
**Soluções**:

1. **Limpar cache do Streamlit**: Pressione 'C' no dashboard
2. **Reduzir período de análise**: Use filtros de data
3. **Verificar memória disponível**: Feche outros programas

#### 📈 Gráficos Não Renderizam

**Sintomas**: Espaços vazios onde deveriam aparecer gráficos
**Soluções**:

```bash
# Verificar dependências de visualização
pip install plotly matplotlib seaborn

# Atualizar navegador
# Desabilitar bloqueadores de anúncio
# Tentar navegador diferente
```

### Problemas de Dados

#### 📊 Métricas Inconsistentes

**Sintomas**: Valores que não fazem sentido
**Verificações**:

1. **Período dos dados**: Confirme se está analisando o período correto
2. **Filtros ativos**: Verifique se há filtros aplicados
3. **Qualidade dos dados**: Consulte alertas de qualidade
4. **Unidades**: Confirme se está interpretando as unidades corretamente

#### 🚨 Alertas de Qualidade

**Sintomas**: Muitos alertas vermelhos ou amarelos
**Ações**:

1. **Ler detalhes**: Clique nos alertas para ver detalhes
2. **Verificar dados fonte**: Examine arquivos na camada Bronze
3. **Executar validação**: Use scripts de validação
4. **Regenerar dados**: Execute pipeline completo se necessário

### Problemas de Performance

#### 🔧 Otimização de Performance

**Para datasets grandes**:

1. **Use filtros de período**: Analise períodos menores
2. **Limite tipos de bolo**: Selecione apenas tipos relevantes
3. **Desative visualizações pesadas**: Remova médias móveis se desnecessário
4. **Aumente memória**: Configure mais RAM se possível

#### 📱 Responsividade

**Para diferentes dispositivos**:

- **Desktop**: Melhor experiência, todas as funcionalidades
- **Tablet**: Boa experiência, alguns gráficos podem ser menores
- **Mobile**: Funcional, mas recomenda-se usar desktop para análises detalhadas

## 🎯 Melhores Práticas

### Uso Eficiente do Dashboard

#### 📊 Análise Sistemática

1. **Comece pela Visão Geral**: Entenda o status geral do sistema
2. **Verifique Alertas**: Resolva problemas críticos primeiro
3. **Analise Tendências**: Use seção de Demanda Histórica
4. **Avalie Previsões**: Verifique qualidade e intervalos de confiança
5. **Otimize Custos**: Use análise de custos para identificar oportunidades

#### 🔍 Investigação de Anomalias

1. **Identifique o Padrão**: Use visualizações para localizar anomalias
2. **Contextualize**: Verifique se coincide com feriados ou eventos
3. **Quantifique o Impacto**: Meça o tamanho da anomalia
4. **Documente**: Registre descobertas para referência futura

#### 📈 Planejamento Baseado em Dados

1. **Use Múltiplas Métricas**: Não se baseie em uma única métrica
2. **Considere Incertezas**: Use intervalos de confiança para planejamento
3. **Monitore Regularmente**: Atualize análises periodicamente
4. **Valide Previsões**: Compare previsões com realizações

### Interpretação Contextual

#### 🎯 Fatores Externos

- **Economia**: Situação econômica pode afetar demanda
- **Concorrência**: Ações de concorrentes podem impactar vendas
- **Clima**: Condições climáticas podem influenciar consumo
- **Eventos Locais**: Festivais e eventos podem criar picos

#### 📊 Limitações dos Dados

- **Dados Sintéticos**: Lembre-se que são dados simulados
- **Período Limitado**: 5 anos podem não capturar todos os padrões
- **Simplificações**: Modelo pode não capturar todas as complexidades reais

## 📚 Recursos Adicionais

### Documentação Técnica

- `DOCUMENTACAO_CODIGO.md`: Documentação técnica detalhada
- `utils/README_*.md`: Guias específicos de componentes
- Docstrings no código: Documentação inline das funções

### Scripts Úteis

- `scripts/validacao_completa_sistema.py`: Validação completa
- `scripts/manutencao_logs.py`: Limpeza de logs
- `scripts/backup_automatico_modelos.py`: Backup de modelos

### Suporte

- **Logs**: Consulte `logs/` para diagnóstico
- **Testes**: Execute testes para validar funcionamento
- **Configuração**: Ajuste `config.py` conforme necessário

---

**💡 Dica**: Mantenha este tutorial como referência e consulte-o sempre que tiver dúvidas sobre o uso do dashboard. Para problemas não cobertos aqui, consulte os logs do sistema e a documentação técnica.
