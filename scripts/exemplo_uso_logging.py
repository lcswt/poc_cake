#!/usr/bin/env python3
"""
Exemplo de Uso do Sistema de Logging - POC Fábrica de Bolos ML

Este script demonstra como usar o novo sistema de logging estruturado
em diferentes cenários e módulos do sistema.

Requisitos: 6.3
"""

import sys
import os
import time
from datetime import datetime

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logging_utils import (
    configurar_logging_script,
    configurar_logger_modulo,
    log_inicio_operacao,
    log_fim_operacao,
    log_erro_com_contexto,
    log_metricas_performance,
    log_funcao,
    configurar_logging_bibliotecas_externas,
)
from utils.sistema_logging import (
    inicializar_logging,
    executar_manutencao_logs,
    obter_estatisticas_logs,
)


def exemplo_logging_basico():
    """Demonstra uso básico do sistema de logging."""
    print("\n=== Exemplo 1: Logging Básico ===")

    # Configurar logger para este módulo
    logger = configurar_logger_modulo(__name__, nivel="DEBUG", console_output=True)

    # Diferentes níveis de log
    logger.debug("Mensagem de debug - informações técnicas detalhadas")
    logger.info("Mensagem informativa - operação normal do sistema")
    logger.warning("Mensagem de aviso - situação que requer atenção")
    logger.error("Mensagem de erro - falha na operação")

    print("✓ Logs básicos registrados")


def exemplo_logging_operacoes():
    """Demonstra logging estruturado para operações."""
    print("\n=== Exemplo 2: Logging de Operações ===")

    logger = configurar_logging_script("exemplo_operacoes")

    # Log de início de operação
    log_inicio_operacao(
        logger,
        "processamento_dados",
        arquivo_entrada="dados/bronze/vendas_diarias.csv",
        registros_esperados=1000,
        modo="completo",
    )

    # Simular processamento
    time.sleep(0.1)

    # Log de fim de operação
    log_fim_operacao(
        logger,
        "processamento_dados",
        sucesso=True,
        detalhes="Dados processados com sucesso",
        registros_processados=1000,
        tempo_execucao=0.1,
    )

    print("✓ Logging de operações demonstrado")


def exemplo_logging_erros():
    """Demonstra logging de erros com contexto."""
    print("\n=== Exemplo 3: Logging de Erros ===")

    logger = configurar_logger_modulo("exemplo_erros", console_output=True)

    try:
        # Simular erro
        resultado = 10 / 0
    except Exception as e:
        log_erro_com_contexto(
            logger,
            e,
            "cálculo_divisão",
            numerador=10,
            denominador=0,
            arquivo="exemplo.py",
            linha=42,
        )

    print("✓ Logging de erros demonstrado")


def exemplo_logging_performance():
    """Demonstra logging de métricas de performance."""
    print("\n=== Exemplo 4: Logging de Performance ===")

    logger = configurar_logger_modulo("exemplo_performance", console_output=True)

    # Simular operação com métricas
    inicio = time.time()
    time.sleep(0.05)  # Simular processamento
    fim = time.time()

    tempo_execucao = fim - inicio

    log_metricas_performance(
        logger,
        "treinamento_modelo",
        tempo_execucao=tempo_execucao,
        registros_treinamento=5000,
        acuracia=0.95,
        memoria_mb=128.5,
        iteracoes=100,
    )

    print("✓ Logging de performance demonstrado")


@log_funcao(nivel="INFO")
def exemplo_funcao_com_logging(param1: str, param2: int = 42):
    """Função de exemplo com logging automático via decorator."""
    time.sleep(0.02)  # Simular processamento
    return f"Resultado: {param1} + {param2}"


def exemplo_decorator_logging():
    """Demonstra uso do decorator de logging."""
    print("\n=== Exemplo 5: Decorator de Logging ===")

    # A função será automaticamente logada
    resultado = exemplo_funcao_com_logging("teste", 123)
    print(f"Resultado da função: {resultado}")

    print("✓ Decorator de logging demonstrado")


def exemplo_configuracao_avancada():
    """Demonstra configuração avançada do sistema de logging."""
    print("\n=== Exemplo 6: Configuração Avançada ===")

    # Inicializar sistema com configurações específicas
    gerenciador = inicializar_logging(
        diretorio_logs="logs",
        nivel="DEBUG",
        tamanho_max_mb=5,
        backup_count=3,
        dias_retencao=15,
    )

    # Configurar logging para bibliotecas externas
    configurar_logging_bibliotecas_externas("WARNING")

    # Obter estatísticas dos logs
    stats = obter_estatisticas_logs()

    logger = configurar_logger_modulo("exemplo_avancado", console_output=True)
    logger.info(
        f"Sistema de logging configurado com {stats['total_arquivos']} arquivos"
    )
    logger.info(f"Tamanho total dos logs: {stats['total_tamanho_mb']} MB")

    print("✓ Configuração avançada demonstrada")


def exemplo_manutencao_logs():
    """Demonstra manutenção automática de logs."""
    print("\n=== Exemplo 7: Manutenção de Logs ===")

    logger = configurar_logger_modulo("exemplo_manutencao", console_output=True)

    # Executar manutenção
    logger.info("Executando manutenção de logs...")
    stats_manutencao = executar_manutencao_logs()

    logger.info(f"Manutenção concluída:")
    logger.info(
        f"  Arquivos comprimidos: {stats_manutencao.get('arquivos_comprimidos', 0)}"
    )
    logger.info(
        f"  Arquivos removidos: {stats_manutencao.get('arquivos_removidos', 0)}"
    )

    print("✓ Manutenção de logs demonstrada")


def exemplo_logging_modulos_diferentes():
    """Demonstra logging em diferentes módulos."""
    print("\n=== Exemplo 8: Logging em Diferentes Módulos ===")

    # Simular diferentes módulos do sistema
    modulos = [
        "gerador_dados",
        "treinamento_modelo",
        "calculo_custos",
        "dashboard_streamlit",
    ]

    for modulo in modulos:
        logger = configurar_logger_modulo(modulo, console_output=True)
        logger.info(f"Módulo {modulo} inicializado com sucesso")

        # Simular alguma operação
        log_inicio_operacao(logger, f"operacao_{modulo}")
        time.sleep(0.01)
        log_fim_operacao(logger, f"operacao_{modulo}", sucesso=True)

    print("✓ Logging em diferentes módulos demonstrado")


def main():
    """Função principal que executa todos os exemplos."""
    print("=== Sistema de Logging - POC Fábrica de Bolos ML ===")
    print("Demonstrando funcionalidades do sistema de logging estruturado")

    try:
        # Executar todos os exemplos
        exemplo_logging_basico()
        exemplo_logging_operacoes()
        exemplo_logging_erros()
        exemplo_logging_performance()
        exemplo_decorator_logging()
        exemplo_configuracao_avancada()
        exemplo_manutencao_logs()
        exemplo_logging_modulos_diferentes()

        print("\n=== Todos os exemplos executados com sucesso! ===")
        print("\nVerifique os arquivos de log em 'logs/' para ver os resultados.")
        print("Cada módulo/operação terá seu próprio arquivo de log.")

    except Exception as e:
        print(f"\nErro durante execução dos exemplos: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
