# Referência Rápida - POC Fábrica de Bolos ML

## 🚀 Comandos Essenciais

### Instalação e Configuração

```bash
# Instalar dependências
pip install -r requirements.txt

# Verificar instalação
python -c "import pandas, numpy, xgboost, streamlit; print('✅ OK')"
```

### Execução do Sistema

```bash
# Pipeline completo (15-20 min)
python main.py

# Apenas uma etapa
python main.py --etapa geracao
python main.py --etapa bronze-silver
python main.py --etapa silver-gold
python main.py --etapa treinamento
python main.py --etapa previsao

# Dashboard
python scripts/inicializar_dashboard.py
# Acesso: http://localhost:8501
```

### Validação e Manutenção

```bash
# Validação completa
python scripts/validacao_completa_sistema.py

# Verificar integridade
python scripts/validacao_integridade_sistema.py

# Limpeza de logs
python scripts/manutencao_logs.py

# Backup de modelos
python scripts/backup_automatico_modelos.py
```

## 📊 Navegação do Dashboard

### Seções Principais

- **📈 Visão Geral**: Métricas principais e alertas
- **📊 Demanda Histórica**: Análise temporal com filtros
- **🔮 Previsões**: Projeções futuras (12 meses)
- **💰 Análise de Custos**: Breakdown por categoria
- **🎯 Impacto de Feriados**: Análise de feriados brasileiros

### Filtros Úteis

- **Período**: Selecione datas específicas
- **Tipos de Bolo**: Filtre por tipo
- **Destacar Feriados**: Marque feriados nos gráficos
- **Média Móvel**: Suavize tendências

## 📈 Interpretação Rápida

### Métricas do Modelo

| Métrica  | Excelente | Bom       | Aceitável | Ruim   |
| -------- | --------- | --------- | --------- | ------ |
| **RMSE** | < 50      | 50-100    | 100-200   | > 200  |
| **MAE**  | < 30      | 30-60     | 60-120    | > 120  |
| **R²**   | > 0.90    | 0.70-0.90 | 0.50-0.70 | < 0.50 |
| **MAPE** | < 10%     | 10-20%    | 20-30%    | > 30%  |

### Intervalos de Confiança

- **IC 95%**: Planejamento conservador (95% de chance)
- **IC 80%**: Planejamento otimista (80% de chance)
- **Valor Central**: Planejamento base

### Custos por Categoria (% Ideal)

- **Ingredientes**: 40-50%
- **Mão de Obra**: 25-35%
- **Energia**: 10-15%
- **Logística**: 10-20%

## 🎯 Feriados por Impacto

### Alto Impacto (>50% aumento)

- 🎄 **Natal** (25/12)
- 👩 **Dia das Mães** (2º domingo maio)
- 🐰 **Páscoa** (data móvel)

### Médio Impacto (20-50% aumento)

- 💕 **Dia dos Namorados** (12/06)
- 🌽 **Festa Junina** (junho)
- 🎂 **Dia das Crianças** (12/10)

### Baixo Impacto (<20% variação)

- 🇧🇷 **Independência** (07/09)
- 🏛️ **Proclamação da República** (15/11)
- 🎊 **Confraternização** (01/01)

## 🚨 Alertas e Códigos de Cor

### Status do Sistema

- **🟢 Verde**: Funcionamento normal
- **🟡 Amarelo**: Atenção necessária
- **🔴 Vermelho**: Ação imediata requerida

### Tipos de Alerta

- **Crítico**: Problemas que impedem funcionamento
- **Atenção**: Questões que podem afetar qualidade
- **Info**: Informações para conhecimento

## 🔧 Solução Rápida de Problemas

### Dashboard não carrega

```bash
# Tentar porta diferente
streamlit run app/dashboard_streamlit.py --server.port 8502

# Verificar dependências
pip install streamlit plotly
```

### Dados não aparecem

```bash
# Verificar se dados existem
ls dados/gold/

# Executar pipeline se necessário
python main.py

# Recarregar no dashboard (botão na sidebar)
```

### Modelo com performance ruim

```bash
# Verificar qualidade dos dados
python scripts/validacao_completa_sistema.py

# Retreinar modelo
python main.py --etapa treinamento

# Gerar novas previsões
python main.py --etapa previsao
```

### Logs para diagnóstico

```bash
# Log geral
tail -f logs/global.log

# Log do dashboard
tail -f logs/dashboard_streamlit.log

# Log do treinamento
tail -f logs/treinamento_modelo.log
```

## 📁 Estrutura de Arquivos Importantes

### Dados

```
dados/
├── bronze/          # Dados brutos
├── silver/          # Dados tratados
└── gold/           # Dados agregados
```

### Modelos

```
modelos/
├── xgboost_demanda_*.pkl    # Modelos treinados
├── relatorio_performance_*  # Métricas
└── versoes/                 # Versionamento
```

### Logs

```
logs/
├── global.log              # Log geral
├── dashboard_streamlit.log # Dashboard
└── treinamento_modelo.log  # Treinamento
```

## 🎯 Casos de Uso Rápidos

### Planejamento Mensal

1. Abra **"🔮 Previsões"**
2. Veja projeção do próximo mês
3. Use limite superior IC 95% para capacidade
4. Consulte **"💰 Análise de Custos"** para orçamento

### Preparação para Feriado

1. Vá para **"🎯 Impacto de Feriados"**
2. Encontre o feriado na lista
3. Veja percentual de aumento histórico
4. Ajuste produção conforme impacto

### Otimização de Custos

1. Acesse **"💰 Análise de Custos"**
2. Identifique categoria com maior crescimento
3. Compare com percentuais ideais
4. Foque na categoria mais desbalanceada

### Análise de Tendência

1. Entre em **"📊 Demanda Histórica"**
2. Ative **"Média Móvel (7 dias)"**
3. Observe direção da tendência
4. Use para planejamento de longo prazo

## 📚 Documentação por Perfil

### 👤 Usuário Final

- **`MANUAL_USUARIO_FINAL.md`** - Manual completo
- **`TUTORIAL_DASHBOARD.md`** - Como usar dashboard

### 📊 Analista

- **`GUIA_INTERPRETACAO_RESULTADOS.md`** - Interpretar métricas
- **`DOCUMENTACAO_CODIGO.md`** - Detalhes técnicos

### 🔧 Administrador

- **`GUIA_INSTALACAO_USO.md`** - Instalação e configuração
- **`MANUTENCAO_SISTEMA.md`** - Manutenção do sistema

## ⚡ Atalhos do Teclado (Dashboard)

- **R**: Recarregar página
- **C**: Limpar cache
- **Ctrl + Shift + R**: Recarregar forçado
- **F11**: Tela cheia
- **Ctrl + F**: Buscar na página

## 📞 Quando Buscar Ajuda

### 1º - Consulte Logs

```bash
tail -f logs/global.log
```

### 2º - Execute Validação

```bash
python scripts/validacao_completa_sistema.py
```

### 3º - Consulte Documentação

- Problema de uso: `MANUAL_USUARIO_FINAL.md`
- Problema técnico: `DOCUMENTACAO_CODIGO.md`
- Problema de instalação: `GUIA_INSTALACAO_USO.md`

### 4º - Verifique Configurações

- Arquivo: `config.py`
- Documentação: `utils/README_configuracao.md`

---

**💡 Dica**: Salve esta página nos favoritos para acesso rápido às informações essenciais!
