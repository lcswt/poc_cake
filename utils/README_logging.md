# Sistema de Logging - POC Fábrica de Bolos ML

Este documento descreve o sistema de logging estruturado implementado para o projeto POC Fábrica de Bolos ML.

## Visão Geral

O sistema de logging fornece:

- **Logs estruturados** para todas as operações
- **Diferentes níveis** de log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- **Rotação automática** de logs por tamanho
- **Limpeza automática** de logs antigos
- **Compressão** de logs para economizar espaço
- **Configuração centralizada** e consistente

## Arquivos do Sistema

### Módulos Principais

- `utils/sistema_logging.py` - Sistema principal de logging com rotação e limpeza
- `utils/logging_utils.py` - Utilitários e funções convenientes para logging
- `scripts/manutencao_logs.py` - Script para manutenção automática de logs
- `scripts/exemplo_uso_logging.py` - Exemplos de uso do sistema

### Configuração

O sistema é configurado através da classe `ConfiguracaoLogging` em `utils/configuracao.py`:

```python
@dataclass
class ConfiguracaoLogging:
    nivel: str = "INFO"                    # Nível de logging
    formato: str = "..."                   # Formato das mensagens
    arquivo_log: str = "logs/fabrica_bolos.log"  # Arquivo principal
    rotacao_logs: bool = True              # Ativar rotação
    tamanho_max_mb: int = 10              # Tamanho máximo por arquivo
    backup_count: int = 5                  # Número de backups
    dias_retencao: int = 30               # Dias para manter logs
    compressao_logs: bool = True          # Comprimir logs antigos
    console_output: bool = False          # Exibir no console
```

## Como Usar

### 1. Configuração Básica em Scripts

```python
from utils.logging_utils import configurar_logger_script

# Para scripts executáveis (com output no console)
logger = configurar_logger_script(__name__)

logger.info("Script iniciado")
```

### 2. Configuração em Módulos

```python
from utils.logging_utils import configurar_logger_modulo

# Para módulos/bibliotecas (apenas arquivo)
logger = configurar_logger_modulo(__name__)

logger.debug("Módulo carregado")
```

### 3. Logging Estruturado de Operações

```python
from utils.logging_utils import log_inicio_operacao, log_fim_operacao

# Início de operação
log_inicio_operacao(
    logger, "processamento_dados",
    arquivo="dados.csv",
    registros=1000
)

# ... executar operação ...

# Fim de operação
log_fim_operacao(
    logger, "processamento_dados",
    sucesso=True,
    registros_processados=1000,
    tempo_execucao=1.23
)
```

### 4. Logging de Erros com Contexto

```python
from utils.logging_utils import log_erro_com_contexto

try:
    # ... código que pode falhar ...
    pass
except Exception as e:
    log_erro_com_contexto(
        logger, e, "processamento_arquivo",
        arquivo="dados.csv",
        linha=42
    )
```

### 5. Logging de Performance

```python
from utils.logging_utils import log_metricas_performance

log_metricas_performance(
    logger, "treinamento_modelo",
    tempo_execucao=120.5,
    acuracia=0.95,
    memoria_mb=256
)
```

### 6. Decorator Automático

```python
from utils.logging_utils import log_funcao

@log_funcao(logger, "INFO")
def minha_funcao(param1, param2):
    return param1 + param2
```

## Estrutura de Arquivos de Log

```
logs/
├── fabrica_bolos.log              # Log principal do sistema
├── sistema_logging.log            # Log do sistema de logging
├── gerador_dados.log              # Log do gerador de dados
├── treinamento_modelo.log         # Log do treinamento
├── processamento_bronze_silver.log # Log do processamento
├── dashboard_streamlit.log        # Log do dashboard
├── manutencao_logs.log           # Log da manutenção
└── relatorio_manutencao_logs_*.txt # Relatórios de manutenção
```

### Rotação de Logs

Quando um arquivo atinge o tamanho máximo (padrão: 10MB), o sistema automaticamente:

1. Renomeia o arquivo atual para `.log.1`
2. Cria um novo arquivo de log
3. Mantém até 5 backups (configurável)
4. Remove backups mais antigos automaticamente

Exemplo:

```
gerador_dados.log      # Arquivo atual
gerador_dados.log.1    # Backup mais recente
gerador_dados.log.2    # Backup anterior
...
gerador_dados.log.5    # Backup mais antigo
```

## Níveis de Logging

| Nível    | Uso                                | Exemplo                           |
| -------- | ---------------------------------- | --------------------------------- |
| DEBUG    | Informações técnicas detalhadas    | Valores de variáveis, fluxo       |
| INFO     | Operações normais do sistema       | Início/fim de operações           |
| WARNING  | Situações que requerem atenção     | Dados faltantes, configurações    |
| ERROR    | Erros que não impedem a execução   | Falha ao processar um registro    |
| CRITICAL | Erros críticos que param o sistema | Falha de conexão, arquivo ausente |

## Manutenção Automática

### Script de Manutenção

Execute periodicamente para manter os logs organizados:

```bash
# Manutenção básica
python scripts/manutencao_logs.py

# Com parâmetros personalizados
python scripts/manutencao_logs.py --dias-retencao 15 --salvar-relatorio

# Ajuda
python scripts/manutencao_logs.py --help
```

### Operações de Manutenção

1. **Compressão**: Logs mais antigos que 7 dias são comprimidos (.gz)
2. **Limpeza**: Logs mais antigos que 30 dias são removidos
3. **Relatório**: Estatísticas antes/depois da manutenção

### Agendamento Automático

#### Linux/macOS (cron)

```bash
# Executar manutenção diariamente às 2:00
0 2 * * * /usr/bin/python3 /caminho/para/scripts/manutencao_logs.py
```

#### Windows (Task Scheduler)

1. Abrir Task Scheduler
2. Criar tarefa básica
3. Configurar para executar diariamente
4. Ação: `python scripts/manutencao_logs.py`

## Configuração Avançada

### Inicialização Personalizada

```python
from utils.sistema_logging import inicializar_logging

# Configuração personalizada
gerenciador = inicializar_logging(
    diretorio_logs="meus_logs",
    nivel="DEBUG",
    tamanho_max_mb=5,
    backup_count=10,
    dias_retencao=60
)
```

### Configuração de Bibliotecas Externas

```python
from utils.logging_utils import configurar_logging_bibliotecas_externas

# Reduzir ruído de bibliotecas externas
configurar_logging_bibliotecas_externas("WARNING")
```

### Estatísticas dos Logs

```python
from utils.sistema_logging import obter_estatisticas_logs

stats = obter_estatisticas_logs()
print(f"Total de arquivos: {stats['total_arquivos']}")
print(f"Tamanho total: {stats['total_tamanho_mb']} MB")
```

## Boas Práticas

### 1. Nomenclatura Consistente

```python
# ✅ Bom
logger.info("Processamento iniciado")
logger.info("Dados carregados com sucesso")

# ❌ Evitar
logger.info("starting processing")
logger.info("data loaded OK")
```

### 2. Informações Contextuais

```python
# ✅ Bom - com contexto
logger.info(f"Processando arquivo {nome_arquivo} com {num_registros} registros")

# ❌ Evitar - sem contexto
logger.info("Processando arquivo")
```

### 3. Níveis Apropriados

```python
# ✅ Bom
logger.debug(f"Valor da variável x: {x}")           # Detalhes técnicos
logger.info("Modelo treinado com sucesso")          # Operação normal
logger.warning("Dados faltantes encontrados")       # Atenção necessária
logger.error("Falha ao salvar arquivo")             # Erro recuperável
logger.critical("Banco de dados inacessível")       # Erro crítico
```

### 4. Tratamento de Erros

```python
# ✅ Bom - com contexto e stack trace
try:
    resultado = processar_dados(arquivo)
except Exception as e:
    log_erro_com_contexto(
        logger, e, "processamento_dados",
        arquivo=arquivo,
        linha_atual=linha
    )
    raise  # Re-propagar se necessário
```

### 5. Performance

```python
# ✅ Bom - log de performance
import time

inicio = time.time()
resultado = operacao_custosa()
tempo_execucao = time.time() - inicio

log_metricas_performance(
    logger, "operacao_custosa",
    tempo_execucao=tempo_execucao,
    registros_processados=len(resultado)
)
```

## Solução de Problemas

### Problema: Logs não aparecem

**Causa**: Nível de logging muito alto
**Solução**:

```python
# Verificar nível atual
logger.setLevel(logging.DEBUG)

# Ou configurar globalmente
inicializar_logging(nivel="DEBUG")
```

### Problema: Arquivos de log muito grandes

**Causa**: Rotação não configurada
**Solução**:

```python
# Configurar rotação menor
inicializar_logging(tamanho_max_mb=5, backup_count=3)

# Executar manutenção
python scripts/manutencao_logs.py
```

### Problema: Logs duplicados

**Causa**: Múltiplas configurações do mesmo logger
**Solução**:

```python
# Verificar se logger já foi configurado
logger = logging.getLogger(__name__)
if not logger.handlers:
    # Configurar apenas se necessário
    logger = configurar_logger_modulo(__name__)
```

### Problema: Permissões de arquivo

**Causa**: Diretório de logs sem permissão de escrita
**Solução**:

```bash
# Linux/macOS
chmod 755 logs/
chmod 644 logs/*.log

# Windows: Verificar permissões da pasta
```

## Exemplos Completos

Veja `scripts/exemplo_uso_logging.py` para exemplos completos de uso do sistema de logging.

## Integração com Outros Módulos

O sistema de logging está integrado com:

- **Configuração**: `utils/configuracao.py`
- **Todos os scripts**: Uso via `logging_utils`
- **Dashboard**: Logs de operações do Streamlit
- **Testes**: Logs de execução de testes

Para mais informações, consulte a documentação específica de cada módulo.
