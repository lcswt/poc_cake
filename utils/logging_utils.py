"""
Utilitários de Logging - POC Fábrica de Bolos ML

Módulo utilitário que fornece funções convenientes para configurar
logging em todos os módulos do sistema de forma consistente.

Requisitos: 6.3
"""

import logging
from typing import Optional
from pathlib import Path


def configurar_logger_modulo(
    nome_modulo: str,
    nivel: str = "INFO",
    console_output: bool = False,
    arquivo_personalizado: Optional[str] = None,
) -> logging.Logger:
    """
    Configura um logger para um módulo específico do sistema.

    Esta função deve ser usada no início de cada script/módulo para
    configurar logging de forma consistente.

    Args:
        nome_modulo: Nome do módulo (geralmente __name__)
        nivel: Nível de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        console_output: Se deve também exibir logs no console
        arquivo_personalizado: Nome personalizado para o arquivo de log

    Returns:
        Logger configurado para o módulo

    Exemplo:
        ```python
        from utils.logging_utils import configurar_logger_modulo

        logger = configurar_logger_modulo(__name__)
        logger.info("Módulo inicializado")
        ```
    """
    try:
        # Tentar usar o sistema de logging avançado
        from .sistema_logging import obter_logger

        return obter_logger(
            nome=nome_modulo,
            arquivo_log=arquivo_personalizado,
            nivel=nivel,
            console_output=console_output,
        )

    except ImportError:
        # Fallback para configuração básica
        return _configurar_logger_basico(
            nome_modulo, nivel, console_output, arquivo_personalizado
        )


def _configurar_logger_basico(
    nome_modulo: str,
    nivel: str = "INFO",
    console_output: bool = False,
    arquivo_personalizado: Optional[str] = None,
) -> logging.Logger:
    """
    Configuração básica de logging como fallback.

    Args:
        nome_modulo: Nome do módulo
        nivel: Nível de logging
        console_output: Se deve exibir no console
        arquivo_personalizado: Arquivo de log personalizado

    Returns:
        Logger configurado
    """
    logger = logging.getLogger(nome_modulo)

    # Evitar configuração duplicada
    if logger.handlers:
        return logger

    # Configurar nível
    nivel_num = getattr(logging, nivel.upper(), logging.INFO)
    logger.setLevel(nivel_num)

    # Formato padrão
    formato = (
        "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
    )
    formatter = logging.Formatter(formato)

    # Configurar arquivo de log
    if arquivo_personalizado:
        nome_arquivo = arquivo_personalizado
    else:
        # Gerar nome baseado no módulo
        nome_limpo = nome_modulo.replace(".", "_").replace("__", "")
        nome_arquivo = f"{nome_limpo}.log"

    # Criar diretório de logs
    diretorio_logs = Path("logs")
    diretorio_logs.mkdir(exist_ok=True)

    # Handler de arquivo
    arquivo_log = diretorio_logs / nome_arquivo
    file_handler = logging.FileHandler(arquivo_log, encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.setLevel(nivel_num)
    logger.addHandler(file_handler)

    # Handler de console se solicitado
    if console_output or nivel.upper() == "DEBUG":
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        console_handler.setLevel(nivel_num)
        logger.addHandler(console_handler)

    return logger


def configurar_logging_script(
    nome_script: str, nivel: str = "INFO", console_output: bool = True
) -> logging.Logger:
    """
    Configuração específica para scripts executáveis.

    Scripts geralmente precisam de output no console além do arquivo.

    Args:
        nome_script: Nome do script
        nivel: Nível de logging
        console_output: Se deve exibir no console (padrão True para scripts)

    Returns:
        Logger configurado
    """
    return configurar_logger_modulo(
        nome_modulo=nome_script, nivel=nivel, console_output=console_output
    )


def log_inicio_operacao(logger: logging.Logger, operacao: str, **kwargs) -> None:
    """
    Log padronizado para início de operações.

    Args:
        logger: Logger a ser usado
        operacao: Nome da operação
        **kwargs: Parâmetros adicionais da operação
    """
    parametros = ", ".join(f"{k}={v}" for k, v in kwargs.items())
    if parametros:
        logger.info(f"Iniciando {operacao} com parâmetros: {parametros}")
    else:
        logger.info(f"Iniciando {operacao}")


def log_fim_operacao(
    logger: logging.Logger,
    operacao: str,
    sucesso: bool = True,
    detalhes: Optional[str] = None,
    **kwargs,
) -> None:
    """
    Log padronizado para fim de operações.

    Args:
        logger: Logger a ser usado
        operacao: Nome da operação
        sucesso: Se a operação foi bem-sucedida
        detalhes: Detalhes adicionais sobre o resultado
        **kwargs: Métricas ou informações adicionais
    """
    status = "concluída com sucesso" if sucesso else "falhou"
    mensagem = f"Operação {operacao} {status}"

    if detalhes:
        mensagem += f" - {detalhes}"

    if kwargs:
        metricas = ", ".join(f"{k}={v}" for k, v in kwargs.items())
        mensagem += f" ({metricas})"

    if sucesso:
        logger.info(mensagem)
    else:
        logger.error(mensagem)


def log_erro_com_contexto(
    logger: logging.Logger, erro: Exception, contexto: str, **kwargs
) -> None:
    """
    Log padronizado para erros com contexto.

    Args:
        logger: Logger a ser usado
        erro: Exceção capturada
        contexto: Contexto onde o erro ocorreu
        **kwargs: Informações adicionais de contexto
    """
    contexto_info = ", ".join(f"{k}={v}" for k, v in kwargs.items())
    if contexto_info:
        logger.error(
            f"Erro em {contexto}: {type(erro).__name__}: {erro} (contexto: {contexto_info})",
            exc_info=True,
        )
    else:
        logger.error(
            f"Erro em {contexto}: {type(erro).__name__}: {erro}", exc_info=True
        )


def log_metricas_performance(
    logger: logging.Logger, operacao: str, tempo_execucao: float, **metricas
) -> None:
    """
    Log padronizado para métricas de performance.

    Args:
        logger: Logger a ser usado
        operacao: Nome da operação
        tempo_execucao: Tempo de execução em segundos
        **metricas: Métricas adicionais
    """
    metricas_str = ", ".join(f"{k}={v}" for k, v in metricas.items())
    if metricas_str:
        logger.info(f"Performance {operacao}: {tempo_execucao:.2f}s ({metricas_str})")
    else:
        logger.info(f"Performance {operacao}: {tempo_execucao:.2f}s")


def configurar_logging_bibliotecas_externas(nivel: str = "WARNING") -> None:
    """
    Configura logging para bibliotecas externas para reduzir ruído.

    Args:
        nivel: Nível de logging para bibliotecas externas
    """
    bibliotecas_externas = [
        "urllib3",
        "requests",
        "matplotlib",
        "PIL",
        "pandas",
        "numpy",
        "sklearn",
        "xgboost",
        "streamlit",
    ]

    nivel_num = getattr(logging, nivel.upper(), logging.WARNING)

    for biblioteca in bibliotecas_externas:
        logging.getLogger(biblioteca).setLevel(nivel_num)


# Decorator para logging automático de funções
def log_funcao(logger: Optional[logging.Logger] = None, nivel: str = "DEBUG"):
    """
    Decorator para adicionar logging automático a funções.

    Args:
        logger: Logger a ser usado (None usa logger do módulo)
        nivel: Nível de logging para entrada/saída da função

    Exemplo:
        ```python
        @log_funcao(logger, "INFO")
        def minha_funcao(param1, param2):
            return param1 + param2
        ```
    """

    def decorator(func):
        """
        Decorador interno que aplica o logging à função.

        Args:
            func: Função a ser decorada

        Returns:
            Função decorada com logging
        """

        def wrapper(*args, **kwargs):
            """
            Wrapper que executa a função com logging automático.

            Args:
                *args: Argumentos posicionais da função
                **kwargs: Argumentos nomeados da função

            Returns:
                Resultado da função original
            """
            func_logger = logger or logging.getLogger(func.__module__)
            nivel_num = getattr(logging, nivel.upper(), logging.DEBUG)

            # Log de entrada
            args_str = ", ".join(str(arg) for arg in args)
            kwargs_str = ", ".join(f"{k}={v}" for k, v in kwargs.items())
            params = ", ".join(filter(None, [args_str, kwargs_str]))

            func_logger.log(nivel_num, f"Entrando em {func.__name__}({params})")

            try:
                resultado = func(*args, **kwargs)
                func_logger.log(nivel_num, f"Saindo de {func.__name__} com sucesso")
                return resultado
            except Exception as e:
                func_logger.error(f"Erro em {func.__name__}: {e}", exc_info=True)
                raise

        return wrapper

    return decorator


if __name__ == "__main__":
    # Exemplo de uso dos utilitários de logging
    print("=== Utilitários de Logging - POC Fábrica de Bolos ML ===")

    # Configurar logger para teste
    logger = configurar_logger_modulo("teste_utils", nivel="DEBUG", console_output=True)

    # Testar funções utilitárias
    log_inicio_operacao(logger, "teste_operacao", param1="valor1", param2=42)

    logger.info("Executando operação de teste...")

    log_fim_operacao(
        logger,
        "teste_operacao",
        sucesso=True,
        detalhes="Operação completada",
        registros_processados=100,
    )

    # Testar log de erro
    try:
        raise ValueError("Erro de teste")
    except Exception as e:
        log_erro_com_contexto(logger, e, "teste_erro", arquivo="teste.csv", linha=42)

    # Testar métricas de performance
    log_metricas_performance(
        logger, "processamento_dados", 1.23, registros=1000, memoria_mb=45.6
    )

    # Configurar bibliotecas externas
    configurar_logging_bibliotecas_externas()

    print("\n=== Utilitários de logging testados com sucesso ===")
