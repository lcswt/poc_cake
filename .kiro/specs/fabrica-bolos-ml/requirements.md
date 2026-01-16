# Documento de Requisitos - POC Fábrica de Bolos ML

## Introdução

Este projeto visa desenvolver uma Prova de Conceito (POC) de Engenharia de Dados e Machine Learning para uma fábrica de bolos, focando em modelagem de custos e previsão de demanda. O sistema utilizará dados sintéticos de 5 anos para prever demanda futura considerando sazonalidade e feriados brasileiros, além de estimar custos mensais totais de produção.

## Glossário

- **Sistema_Fabrica_Bolos**: O sistema completo de análise e previsão para a fábrica de bolos
- **Camada_Bronze**: Camada de dados brutos sintéticos sem processamento
- **Camada_Silver**: Camada de dados tratados, limpos e enriquecidos com features
- **Camada_Gold**: Camada de dados agregados prontos para consumo analítico
- **Modelo_XGBoost**: Algoritmo de machine learning utilizado para previsão de demanda
- **Dashboard_Streamlit**: Interface web para visualização dos resultados
- **Dados_Sinteticos**: Dados artificiais gerados para simular 5 anos de operação
- **Feriados_Brasileiros**: Feriados nacionais do Brasil que impactam a demanda
- **Sazonalidade**: Variações cíclicas na demanda relacionadas a períodos específicos

## Requisitos

### Requisito 1

**História do Usuário:** Como um analista de dados da fábrica, eu quero gerar dados sintéticos realistas de 5 anos, para que eu possa treinar modelos de machine learning com informações históricas consistentes.

#### Critérios de Aceitação

1. QUANDO o sistema gera dados sintéticos ENTÃO o Sistema_Fabrica_Bolos DEVE criar registros diários contendo data, quantidade vendida, tipo de bolo e preço unitário
2. QUANDO os dados são gerados ENTÃO o Sistema_Fabrica_Bolos DEVE incluir custos detalhados de ingredientes, mão de obra, energia e logística
3. QUANDO dados sintéticos são criados ENTÃO o Sistema_Fabrica_Bolos DEVE marcar fins de semana, feriados brasileiros e períodos sazonais
4. QUANDO a geração é executada ENTÃO o Sistema_Fabrica_Bolos DEVE produzir exatamente 5 anos de dados históricos
5. QUANDO dados são persistidos ENTÃO o Sistema_Fabrica_Bolos DEVE armazenar na Camada_Bronze em formato estruturado

### Requisito 2

**História do Usuário:** Como um engenheiro de dados, eu quero implementar uma arquitetura em camadas (Bronze/Silver/Gold), para que os dados sejam processados de forma organizada e escalável.

#### Critérios de Aceitação

1. QUANDO dados brutos são recebidos ENTÃO o Sistema_Fabrica_Bolos DEVE armazenar na Camada_Bronze sem transformações
2. QUANDO processamento é executado ENTÃO o Sistema_Fabrica_Bolos DEVE limpar e enriquecer dados na Camada_Silver
3. QUANDO agregação é necessária ENTÃO o Sistema_Fabrica_Bolos DEVE criar dados prontos para consumo na Camada_Gold
4. QUANDO transformações são aplicadas ENTÃO o Sistema_Fabrica_Bolos DEVE criar features de tempo incluindo mês, dia da semana e indicadores de feriado
5. QUANDO dados são movidos entre camadas ENTÃO o Sistema_Fabrica_Bolos DEVE manter rastreabilidade e qualidade dos dados

### Requisito 3

**História do Usuário:** Como um cientista de dados, eu quero treinar um modelo XGBoost para previsão de demanda, para que eu possa prever vendas futuras com alta precisão.

#### Critérios de Aceitação

1. QUANDO o modelo é treinado ENTÃO o Sistema_Fabrica_Bolos DEVE utilizar o algoritmo Modelo_XGBoost
2. QUANDO features são criadas ENTÃO o Sistema_Fabrica_Bolos DEVE incluir variáveis temporais, sazonais e de Feriados_Brasileiros
3. QUANDO avaliação é executada ENTÃO o Sistema_Fabrica_Bolos DEVE calcular métricas RMSE e MAE
4. QUANDO previsão é solicitada ENTÃO o Sistema_Fabrica_Bolos DEVE gerar previsões para os próximos 12 meses
5. QUANDO modelo é persistido ENTÃO o Sistema_Fabrica_Bolos DEVE salvar o modelo treinado para reutilização

### Requisito 4

**História do Usuário:** Como um gestor da fábrica, eu quero estimar custos mensais totais de produção, para que eu possa planejar orçamentos e identificar oportunidades de otimização.

#### Critérios de Aceitação

1. QUANDO cálculo de custos é executado ENTÃO o Sistema_Fabrica_Bolos DEVE somar todos os custos de ingredientes, mão de obra, energia e logística
2. QUANDO agregação mensal é solicitada ENTÃO o Sistema_Fabrica_Bolos DEVE agrupar custos por mês
3. QUANDO estimativa futura é necessária ENTÃO o Sistema_Fabrica_Bolos DEVE projetar custos baseados na demanda prevista
4. QUANDO análise é executada ENTÃO o Sistema_Fabrica_Bolos DEVE identificar variações sazonais nos custos
5. QUANDO relatório é gerado ENTÃO o Sistema_Fabrica_Bolos DEVE apresentar custos totais e por categoria

### Requisito 5

**História do Usuário:** Como um usuário final, eu quero visualizar dados e previsões através de um dashboard interativo, para que eu possa tomar decisões baseadas em dados de forma intuitiva.

#### Critérios de Aceitação

1. QUANDO dashboard é acessado ENTÃO o Dashboard_Streamlit DEVE exibir interface web responsiva
2. QUANDO visualizações são carregadas ENTÃO o Dashboard_Streamlit DEVE mostrar demanda histórica em gráficos temporais
3. QUANDO previsões são solicitadas ENTÃO o Dashboard_Streamlit DEVE apresentar previsões futuras com intervalos de confiança
4. QUANDO análise de custos é acessada ENTÃO o Dashboard_Streamlit DEVE exibir custos mensais da fábrica por categoria
5. QUANDO impacto de feriados é analisado ENTÃO o Dashboard_Streamlit DEVE destacar variações de demanda em Feriados_Brasileiros

### Requisito 6

**História do Usuário:** Como um desenvolvedor, eu quero que o código siga boas práticas de engenharia de dados, para que o sistema seja maintível, escalável e de fácil compreensão.

#### Critérios de Aceitação

1. QUANDO código é escrito ENTÃO o Sistema_Fabrica_Bolos DEVE usar nomes de variáveis e funções em português brasileiro
2. QUANDO projeto é estruturado ENTÃO o Sistema_Fabrica_Bolos DEVE organizar arquivos em pastas separadas para dados, scripts, modelos e aplicação
3. QUANDO funções são implementadas ENTÃO o Sistema_Fabrica_Bolos DEVE incluir comentários explicativos e documentação
4. QUANDO scripts são criados ENTÃO o Sistema_Fabrica_Bolos DEVE separar responsabilidades em módulos distintos
5. QUANDO código é modularizado ENTÃO o Sistema_Fabrica_Bolos DEVE permitir reutilização e manutenção independente de componentes

### Requisito 7

**História do Usuário:** Como um analista de negócios, eu quero identificar padrões sazonais e impacto de feriados na demanda, para que eu possa otimizar estratégias de produção e marketing.

#### Critérios de Aceitação

1. QUANDO análise sazonal é executada ENTÃO o Sistema_Fabrica_Bolos DEVE identificar picos de demanda em dezembro e outros períodos
2. QUANDO feriados são analisados ENTÃO o Sistema_Fabrica_Bolos DEVE quantificar o impacto de Feriados_Brasileiros na demanda
3. QUANDO padrões são detectados ENTÃO o Sistema_Fabrica_Bolos DEVE destacar variações de fim de semana versus dias úteis
4. QUANDO relatório é gerado ENTÃO o Sistema_Fabrica_Bolos DEVE apresentar insights acionáveis sobre Sazonalidade
5. QUANDO previsões são criadas ENTÃO o Sistema_Fabrica_Bolos DEVE incorporar padrões sazonais identificados
    