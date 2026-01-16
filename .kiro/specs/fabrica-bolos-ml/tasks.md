# Plano de Implementação - POC Fábrica de Bolos ML

- [x] 1. Configurar estrutura do projeto e dependências

  - Criar estrutura de pastas (dados/bronze, dados/silver, dados/gold, scripts, modelos, app, utils)
  - Configurar requirements.txt com bibliotecas necessárias (pandas, numpy, xgboost, streamlit, hypothesis)
  - Criar arquivo de configuração para parâmetros do sistema
  - _Requisitos: 6.2_

- [x] 1.1 Escrever teste de propriedade para estrutura de pastas

  - **Feature: fabrica-bolos-ml, Property 22: Estrutura de pastas**
  - **Valida: Requisitos 6.2**

- [ ] 2. Implementar geração de dados sintéticos

  - [x] 2.1 Criar módulo de feriados brasileiros

    - Implementar função para identificar feriados nacionais brasileiros
    - Criar calendário de feriados para período de 5 anos
    - _Requisitos: 1.3, 7.2_

  - [x] 2.2 Escrever teste de propriedade para marcação temporal

    - **Feature: fabrica-bolos-ml, Property 3: Marcação temporal correta**
    - **Valida: Requisitos 1.3**

  - [x] 2.3 Implementar gerador de dados de vendas

    - Criar função para gerar vendas diárias com sazonalidade
    - Implementar variação por tipo de bolo e padrões de fim de semana
    - Adicionar picos de demanda em dezembro e feriados
    - _Requisitos: 1.1, 7.1_

  - [x] 2.4 Escrever teste de propriedade para completude de dados de vendas

    - **Feature: fabrica-bolos-ml, Property 1: Completude dos dados de vendas**
    - **Valida: Requisitos 1.1**

  - [x] 2.5 Implementar gerador de dados de custos

    - Criar função para gerar custos por categoria (ingredientes, mão de obra, energia, logística)
    - Implementar correlação entre custos e volume de produção
    - _Requisitos: 1.2, 4.1_

  - [x] 2.6 Escrever teste de propriedade para completude de dados de custos

    - **Feature: fabrica-bolos-ml, Property 2: Completude dos dados de custos**
    - **Valida: Requisitos 1.2**

  - [x] 2.7 Criar script principal de geração de dados

    - Integrar geradores de vendas e custos
    - Implementar persistência na camada Bronze
    - Garantir período exato de 5 anos de dados
    - _Requisitos: 1.4, 1.5_

  - [x] 2.8 Escrever teste de propriedade para período de dados
    - **Feature: fabrica-bolos-ml, Property 4: Período de dados correto**
    - **Valida: Requisitos 1.4**

- [ ] 3. Implementar processamento Bronze → Silver

  - [x] 3.1 Criar módulo de limpeza de dados

    - Implementar funções para detectar e tratar valores ausentes
    - Criar validação de tipos de dados e ranges válidos
    - Implementar detecção e tratamento de outliers
    - _Requisitos: 2.2_

  - [x] 3.2 Implementar enriquecimento de dados

    - Criar features temporais (mês, dia_semana, dia_ano)
    - Adicionar indicadores de feriados e fins de semana
    - Implementar cálculo de receita total por registro
    - _Requisitos: 2.4_

  - [x] 3.3 Escrever teste de propriedade para features temporais

    - **Feature: fabrica-bolos-ml, Property 8: Features temporais corretas**
    - **Valida: Requisitos 2.4**

  - [x] 3.4 Criar script de processamento Bronze → Silver

    - Integrar limpeza e enriquecimento de dados
    - Implementar validação de qualidade dos dados processados
    - Garantir preservação de integridade dos dados
    - _Requisitos: 2.2, 2.5_

  - [x] 3.5 Escrever teste de propriedade para enriquecimento na Silver
    - **Feature: fabrica-bolos-ml, Property 6: Enriquecimento na Silver**
    - **Valida: Requisitos 2.2**

- [ ] 4. Implementar processamento Silver → Gold

  - [x] 4.1 Criar módulo de agregação de dados

    - Implementar agregações diárias, semanais e mensais
    - Criar cálculo de médias móveis (7 dias, 30 dias)
    - Implementar cálculo de tendências e sazonalidade
    - _Requisitos: 2.3_

  - [x] 4.2 Escrever teste de propriedade para agregação correta

    - **Feature: fabrica-bolos-ml, Property 7: Agregação correta na Gold**
    - **Valida: Requisitos 2.3**

  - [x] 4.3 Implementar criação de features para ML

    - Criar dataset com features temporais e sazonais
    - Adicionar indicadores de feriados brasileiros
    - Implementar features de lag e médias móveis
    - _Requisitos: 3.2_

  - [x] 4.4 Escrever teste de propriedade para features de ML

    - **Feature: fabrica-bolos-ml, Property 10: Features de ML completas**
    - **Valida: Requisitos 3.2**

  - [x] 4.5 Criar script de processamento Silver → Gold
    - Integrar agregação e criação de features
    - Implementar validação de dados agregados
    - _Requisitos: 2.3_

- [x] 5. Checkpoint - Garantir que todos os testes passem

  - Garantir que todos os testes passem, perguntar ao usuário se surgirem questões.

- [ ] 6. Implementar modelo de Machine Learning

  - [x] 6.1 Criar módulo de treinamento XGBoost

    - Implementar carregamento de dados da camada Gold
    - Configurar hiperparâmetros do XGBoost
    - Implementar divisão treino/validação/teste
    - _Requisitos: 3.1_

  - [x] 6.2 Implementar avaliação do modelo

    - Criar funções para cálculo de RMSE e MAE
    - Implementar validação cruzada
    - Criar relatório de performance do modelo
    - _Requisitos: 3.3_

  - [x] 6.3 Escrever teste de propriedade para métricas de avaliação

    - **Feature: fabrica-bolos-ml, Property 11: Métricas de avaliação**
    - **Valida: Requisitos 3.3**

  - [x] 6.4 Implementar geração de previsões

    - Criar função para previsões de 12 meses futuros
    - Implementar cálculo de intervalos de confiança
    - Adicionar validação de previsões geradas
    - _Requisitos: 3.4_

  - [x] 6.5 Escrever teste de propriedade para previsões de 12 meses

    - **Feature: fabrica-bolos-ml, Property 12: Previsões de 12 meses**
    - **Valida: Requisitos 3.4**

  - [x] 6.6 Implementar persistência do modelo

    - Criar funções para salvar e carregar modelo treinado
    - Implementar versionamento de modelos
    - Adicionar validação de integridade do modelo
    - _Requisitos: 3.5_

  - [x] 6.7 Escrever teste de propriedade para persistência do modelo
    - **Feature: fabrica-bolos-ml, Property 13: Persistência do modelo**
    - **Valida: Requisitos 3.5**

- [ ] 7. Implementar cálculo de custos

  - [x] 7.1 Criar módulo de cálculo de custos totais

    - Implementar soma de todas as categorias de custo
    - Criar validação de completude das categorias
    - Implementar cálculo de margem de lucro
    - _Requisitos: 4.1_

  - [x] 7.2 Escrever teste de propriedade para soma completa de custos

    - **Feature: fabrica-bolos-ml, Property 14: Soma completa de custos**
    - **Valida: Requisitos 4.1**

  - [x] 7.3 Implementar agregação mensal de custos

    - Criar função para agrupar custos por mês
    - Implementar validação de agregação temporal
    - Adicionar cálculo de custos médios mensais
    - _Requisitos: 4.2_

  - [x] 7.4 Escrever teste de propriedade para agregação mensal

    - **Feature: fabrica-bolos-ml, Property 15: Agregação mensal correta**
    - **Valida: Requisitos 4.2**

  - [x] 7.5 Implementar estimativa de custos futuros

    - Criar correlação entre demanda prevista e custos
    - Implementar projeção de custos baseada em previsões
    - Adicionar análise de sensibilidade de custos
    - _Requisitos: 4.3_

  - [x] 7.6 Escrever teste de propriedade para correlação demanda-custo

    - **Feature: fabrica-bolos-ml, Property 16: Correlação demanda-custo**
    - **Valida: Requisitos 4.3**

  - [x] 7.7 Implementar análise de sazonalidade nos custos

    - Criar detecção de padrões sazonais em custos
    - Implementar identificação de períodos de alto custo
    - Adicionar comparação com médias históricas
    - _Requisitos: 4.4_

  - [x] 7.8 Escrever teste de propriedade para detecção de sazonalidade nos custos
    - **Feature: fabrica-bolos-ml, Property 17: Detecção de sazonalidade nos custos**
    - **Valida: Requisitos 4.4**

- [ ] 8. Implementar análise de padrões

  - [x] 8.1 Criar módulo de análise sazonal

    - Implementar detecção de picos de demanda em dezembro
    - Criar identificação de padrões mensais e trimestrais
    - Adicionar comparação com médias históricas
    - _Requisitos: 7.1, 7.4_

  - [x] 8.2 Escrever teste de propriedade para detecção de picos sazonais

    - **Feature: fabrica-bolos-ml, Property 24: Detecção de picos sazonais**
    - **Valida: Requisitos 7.1**

  - [x] 8.3 Implementar análise de impacto de feriados

    - Criar quantificação do impacto de feriados brasileiros
    - Implementar comparação de demanda em feriados vs dias normais
    - Adicionar ranking de feriados por impacto na demanda
    - _Requisitos: 7.2_

  - [x] 8.4 Escrever teste de propriedade para impacto de feriados

    - **Feature: fabrica-bolos-ml, Property 25: Impacto de feriados**
    - **Valida: Requisitos 7.2**

  - [x] 8.5 Implementar análise de padrões semanais

    - Criar detecção de diferenças entre fins de semana e dias úteis
    - Implementar análise de padrões por dia da semana
    - Adicionar visualização de padrões semanais
    - _Requisitos: 7.3_

  - [x] 8.6 Escrever teste de propriedade para padrões semanais
    - **Feature: fabrica-bolos-ml, Property 26: Padrões semanais**
    - **Valida: Requisitos 7.3**

- [x] 9. Checkpoint - Garantir que todos os testes passem

  - Garantir que todos os testes passem, perguntar ao usuário se surgirem questões.

- [ ] 10. Implementar dashboard Streamlit

  - [x] 10.1 Criar estrutura básica do dashboard

    - Implementar layout principal com sidebar e área de conteúdo
    - Criar navegação entre diferentes seções
    - Adicionar carregamento de dados das camadas Gold
    - _Requisitos: 5.1_

  - [x] 10.2 Implementar visualizações de demanda histórica

    - Criar gráficos de linha para demanda ao longo do tempo
    - Implementar filtros por período e tipo de bolo
    - Adicionar destacamento de feriados e fins de semana
    - _Requisitos: 5.2_

  - [x] 10.3 Escrever teste de propriedade para visualizações de demanda

    - **Feature: fabrica-bolos-ml, Property 18: Visualizações de demanda**
    - **Valida: Requisitos 5.2**

  - [x] 10.4 Implementar visualizações de previsões

    - Criar gráficos de previsões futuras com intervalos de confiança
    - Implementar comparação entre dados históricos e previsões
    - Adicionar métricas de confiança das previsões
    - _Requisitos: 5.3_

  - [x] 10.5 Escrever teste de propriedade para previsões com incerteza
    - **Feature: fabrica-bolos-ml, Property 19: Previsões com incerteza**
    - **Valida: Requisitos 5.3**
  - [x] 10.6 Implementar visualizações de custos

    - Criar gráficos de custos mensais por categoria
    - Implementar breakdown de custos em gráficos de pizza/barras
    - Adicionar comparação de custos históricos vs projetados
    - _Requisitos: 5.4_

  - [x] 10.7 Escrever teste de propriedade para visualização de custos por categoria

    - **Feature: fabrica-bolos-ml, Property 20: Visualização de custos por categoria**
    - **Valida: Requisitos 5.4**

  - [x] 10.8 Implementar análise de impacto de feriados no dashboard

    - Criar visualizações destacando variações em feriados brasileiros
    - Implementar comparação de demanda em feriados vs períodos normais
    - Adicionar ranking de feriados por impacto
    - _Requisitos: 5.5_

  - [x] 10.9 Adicionar métricas e KPIs principais
    - Implementar cards com métricas principais (demanda média, custos totais, margem)
    - Criar indicadores de performance do modelo (RMSE, MAE)
    - Adicionar alertas para anomalias detectadas
    - _Requisitos: 5.1, 5.2, 5.3, 5.4_

- [ ] 11. Implementar funcionalidades auxiliares

  - [x] 11.1 Criar módulo de configuração

    - Implementar carregamento de parâmetros de configuração
    - Criar validação de configurações
    - Adicionar documentação de parâmetros
    - _Requisitos: 6.3, 6.4_

  - [x] 11.2 Implementar sistema de logging

    - Criar logs estruturados para todas as operações
    - Implementar diferentes níveis de log (DEBUG, INFO, WARNING, ERROR)
    - Adicionar rotação de logs e limpeza automática
    - _Requisitos: 6.3_

  - [x] 11.3 Criar documentação do código

    - Adicionar docstrings para todas as funções e classes
    - Implementar comentários explicativos no código
    - Criar README com instruções de uso
    - _Requisitos: 6.3_

  - [x] 11.4 Escrever teste de propriedade para documentação de funções

    - **Feature: fabrica-bolos-ml, Property 23: Documentação de funções**
    - **Valida: Requisitos 6.3**

  - [x] 11.5 Implementar validação de nomenclatura

    - Criar verificação de nomes em português brasileiro
    - Implementar padrões de nomenclatura consistentes
    - Adicionar validação automática de convenções
    - _Requisitos: 6.1_

  - [x] 11.6 Escrever teste de propriedade para nomenclatura em português
    - **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
    - **Valida: Requisitos 6.1**

- [ ] 12. Integração e scripts principais

  - [x] 12.1 Criar script principal de execução completa

    - Implementar pipeline completo: geração → processamento → treinamento → previsão
    - Adicionar opções de execução parcial (apenas uma etapa)
    - Implementar validação de dependências entre etapas
    - _Requisitos: 6.4, 6.5_

  - [x] 12.2 Criar script de inicialização do dashboard

    - Implementar carregamento automático de dados e modelos
    - Adicionar verificação de integridade antes da inicialização
    - Criar opções de configuração para o dashboard
    - _Requisitos: 5.1_

  - [x] 12.3 Implementar scripts de manutenção
    - Criar script para limpeza de dados temporários
    - Implementar backup automático de modelos
    - Adicionar script de validação de integridade do sistema
    - _Requisitos: 6.4, 6.5_

- [x] 13. Checkpoint final - Garantir que todos os testes passem

  - Garantir que todos os testes passem, perguntar ao usuário se surgirem questões.

- [ ] 14. Validação e otimização final

  - [x] 14.1 Executar validação completa do sistema

    - Testar pipeline completo com dados sintéticos
    - Validar todas as visualizações do dashboard
    - Verificar performance e uso de memória
    - _Requisitos: Todos_

  - [ ] 14.2 Otimizar performance

    - Implementar cache para operações custosas
    - Otimizar consultas e agregações de dados
    - Melhorar responsividade do dashboard
    - _Requisitos: 5.1, 5.2, 5.3, 5.4_

  - [x] 14.3 Criar documentação final do usuário
    - Escrever guia de instalação e configuração
    - Criar tutorial de uso do dashboard
    - Documentar interpretação dos resultados
    - _Requisitos: 6.3_
