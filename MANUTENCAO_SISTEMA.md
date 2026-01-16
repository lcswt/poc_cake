# Scripts de Manutenção do Sistema - POC Fábrica de Bolos ML

Este documento descreve os scripts de manutenção automática do sistema, implementados para garantir a saúde, performance e integridade do ambiente de produção.

## Scripts Disponíveis

### 1. Limpeza de Dados Temporários (`limpeza_dados_temporarios.py`)

Remove arquivos temporários e antigos do sistema para liberar espaço em disco.

**Funcionalidades:**

- Remove análises com timestamp antigos
- Limpa visualizações temporárias (PNG, JPG, PDF)
- Remove previsões antigas mantendo as mais recentes
- Limpa arquivos de cache e temporários
- Mantém quantidade configurável dos arquivos mais recentes

**Uso:**

```bash
# Execução normal
python scripts/limpeza_dados_temporarios.py

# Simulação (não remove arquivos)
python scripts/limpeza_dados_temporarios.py --dry-run

# Configurar retenção
python scripts/limpeza_dados_temporarios.py --dias-retencao 14 --manter-recentes 5
```

### 2. Backup Automático de Modelos (`backup_automatico_modelos.py`)

Cria backups automáticos dos modelos de machine learning com verificação de integridade.

**Funcionalidades:**

- Backup comprimido de modelos (.pkl, .joblib, .h5, etc.)
- Cálculo de checksums SHA256 para verificação
- Versionamento automático com timestamp
- Limpeza de backups antigos
- Verificação de integridade pós-backup

**Uso:**

```bash
# Backup padrão
python scripts/backup_automatico_modelos.py

# Backup sem compressão
python scripts/backup_automatico_modelos.py --sem-compressao

# Configurar destino
python scripts/backup_automatico_modelos.py --destino /caminho/backup
```

### 3. Validação de Integridade do Sistema (`validacao_integridade_sistema.py`)

Executa verificações completas da saúde e integridade do sistema.

**Funcionalidades:**

- Valida estrutura de pastas obrigatórias
- Verifica presença de arquivos essenciais
- Testa importação de módulos principais
- Valida integridade de dados nas camadas Bronze/Silver/Gold
- Verifica modelos de ML
- Testa configurações do sistema

**Uso:**

```bash
# Validação completa
python scripts/validacao_integridade_sistema.py

# Validação rápida
python scripts/validacao_integridade_sistema.py --rapida

# Testar módulos específicos
python scripts/validacao_integridade_sistema.py --modulos utils.logging_utils config
```

### 4. Manutenção Completa do Sistema (`manutencao_completa_sistema.py`)

Script integrado que executa todas as operações de manutenção em sequência.

**Funcionalidades:**

- Executa todas as operações de manutenção
- Gera relatório consolidado
- Suporte a execução agendada
- Configuração flexível de operações

**Uso:**

```bash
# Manutenção completa
python scripts/manutencao_completa_sistema.py

# Operações específicas
python scripts/manutencao_completa_sistema.py --operacoes limpeza_dados backup_modelos

# Modo agendado (menos verbose)
python scripts/manutencao_completa_sistema.py --agendado
```

## Configuração

O arquivo `config_manutencao.json` contém as configurações padrão para todos os scripts:

```json
{
  "configuracao_manutencao": {
    "limpeza_dados": {
      "dias_retencao": 7,
      "manter_recentes": 3
    },
    "backup_modelos": {
      "usar_compressao": true,
      "dias_retencao": 30,
      "manter_minimo": 5
    }
  }
}
```

## Agendamento Recomendado

### Execução Diária

```bash
# Limpeza leve e validação rápida
python scripts/manutencao_completa_sistema.py --operacoes limpeza_dados validacao_integridade --agendado
```

### Execução Semanal

```bash
# Backup de modelos e manutenção de logs
python scripts/manutencao_completa_sistema.py --operacoes backup_modelos manutencao_logs
```

### Execução Mensal

```bash
# Manutenção completa com relatório detalhado
python scripts/manutencao_completa_sistema.py --relatorio-completo --salvar-relatorio
```

## Monitoramento

Todos os scripts geram logs detalhados em `logs/` e podem salvar relatórios para análise posterior.

### Códigos de Saída

- `0`: Sucesso completo
- `1`: Sucesso parcial (alguns avisos)
- `2`: Falha (erros críticos)

### Logs

- Logs detalhados em `logs/`
- Relatórios opcionais em `logs/relatorio_*`
- Configuração de níveis de log via parâmetros

## Requisitos

- Python 3.8+
- Bibliotecas: pandas, numpy, pathlib, zipfile, hashlib
- Estrutura de pastas do projeto configurada
- Permissões de escrita nos diretórios de dados e logs

## Troubleshooting

### Problemas Comuns

1. **Erro de permissão**: Verificar permissões de escrita
2. **Módulos não encontrados**: Verificar PYTHONPATH e estrutura do projeto
3. **Espaço em disco**: Executar limpeza de dados temporários
4. **Modelos corrompidos**: Verificar logs de backup e integridade

### Logs de Debug

Para debug detalhado, usar:

```bash
python scripts/script_name.py --nivel-log DEBUG
```

## Integração com Sistemas de Agendamento

### Windows Task Scheduler

```cmd
schtasks /create /tn "Manutencao_Diaria" /tr "python C:\caminho\scripts\manutencao_completa_sistema.py --agendado" /sc daily /st 02:00
```

### Linux Cron

```bash
# Adicionar ao crontab
0 2 * * * cd /caminho/projeto && python scripts/manutencao_completa_sistema.py --agendado
```

## Segurança

- Scripts validam integridade antes de operações destrutivas
- Modo `--dry-run` disponível para simulação
- Backups automáticos antes de limpezas
- Logs auditáveis de todas as operações
