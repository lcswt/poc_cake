"""
Sistema de Logging - POC Fábrica de Bolos ML

Este módulo implementa um sistema de logging estruturado com:
- Diferentes níveis de log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- Rotação automática de logs
- Limpeza automática de logs antigos
- Formatação consistente
- Configuração centralizada

Requisitos: 6.3
"""

import os
import logging
import logging.handlers
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from pathlib import Path
import glob
import gzip
import shutil


class GerenciadorLogging:
    """
    Gerenciador centralizado do sistema de logging.

    Responsável por:
    - Configurar loggers com formatação consistente
    - Implementar rotação de logs por tamanho
    - Realizar limpeza automática de logs antigos
    - Fornecer diferentes níveis de logging
    - Manter logs estruturados para todas as operações
    """

    def __init__(
        self,
        diretorio_logs: str = "logs",
        nivel_padrao: str = "INFO",
        formato_padrao: Optional[str] = None,
        tamanho_max_mb: int = 10,
        backup_count: int = 5,
        dias_retencao: int = 30,
        compressao_logs: bool = True,
    ):
        """
        Inicializa o gerenciador de logging.

        Args:
            diretorio_logs: Diretório onde os logs serão armazenados
            nivel_padrao: Nível de logging padrão (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            formato_padrao: Formato das mensagens de log (None usa formato padrão)
            tamanho_max_mb: Tamanho máximo de cada arquivo de log em MB
            backup_count: Número de arquivos de backup a manter
            dias_retencao: Dias para manter logs antigos
            compressao_logs: Se deve comprimir logs antigos
        """
        self.diretorio_logs = Path(diretorio_logs)
        self.nivel_padrao = nivel_padrao.upper()
        self.tamanho_max_bytes = tamanho_max_mb * 1024 * 1024
        self.backup_count = backup_count
        self.dias_retencao = dias_retencao
        self.compressao_logs = compressao_logs

        # Formato padrão das mensagens de log
        self.formato_padrao = formato_padrao or (
            "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
        )

        # Dicionário para armazenar loggers configurados
        self._loggers_configurados: Dict[str, logging.Logger] = {}

        # Criar diretório de logs se não existir
        self._criar_diretorio_logs()

        # Configurar logger principal do sistema
        self.logger_sistema = self._configurar_logger_sistema()

        # Registrar inicialização
        self.logger_sistema.info("Sistema de logging inicializado")
        self.logger_sistema.info(f"Diretório de logs: {self.diretorio_logs.absolute()}")
        self.logger_sistema.info(f"Nível de logging: {self.nivel_padrao}")
        self.logger_sistema.info(f"Rotação: {tamanho_max_mb}MB, {backup_count} backups")
        self.logger_sistema.info(f"Retenção: {dias_retencao} dias")

    def _criar_diretorio_logs(self) -> None:
        """Cria o diretório de logs se não existir."""
        try:
            self.diretorio_logs.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            print(f"Erro ao criar diretório de logs {self.diretorio_logs}: {e}")
            raise

    def _configurar_logger_sistema(self) -> logging.Logger:
        """
        Configura o logger principal do sistema de logging.

        Returns:
            Logger configurado para o sistema
        """
        logger = logging.getLogger("sistema_logging")

        # Evitar configuração duplicada
        if logger.handlers:
            return logger

        # Configurar nível
        nivel = getattr(logging, self.nivel_padrao, logging.INFO)
        logger.setLevel(nivel)

        # Configurar handler com rotação
        arquivo_log = self.diretorio_logs / "sistema_logging.log"
        handler = logging.handlers.RotatingFileHandler(
            arquivo_log,
            maxBytes=self.tamanho_max_bytes,
            backupCount=self.backup_count,
            encoding="utf-8",
        )

        # Configurar formatação
        formatter = logging.Formatter(self.formato_padrao)
        handler.setFormatter(formatter)

        # Adicionar handler ao logger
        logger.addHandler(handler)

        # Também adicionar handler para console em modo DEBUG
        if self.nivel_padrao == "DEBUG":
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

        return logger

    def obter_logger(
        self,
        nome: str,
        arquivo_log: Optional[str] = None,
        nivel: Optional[str] = None,
        formato: Optional[str] = None,
        console_output: bool = False,
    ) -> logging.Logger:
        """
        Obtém um logger configurado com rotação e formatação.

        Args:
            nome: Nome do logger (geralmente __name__ do módulo)
            arquivo_log: Nome do arquivo de log (None usa nome baseado no logger)
            nivel: Nível de logging específico (None usa padrão)
            formato: Formato específico (None usa padrão)
            console_output: Se deve também exibir logs no console

        Returns:
            Logger configurado
        """
        # Verificar se logger já foi configurado
        if nome in self._loggers_configurados:
            return self._loggers_configurados[nome]

        # Criar novo logger
        logger = logging.getLogger(nome)

        # Evitar configuração duplicada
        if logger.handlers:
            self._loggers_configurados[nome] = logger
            return logger

        # Configurar nível
        nivel_log = nivel or self.nivel_padrao
        nivel_num = getattr(logging, nivel_log.upper(), logging.INFO)
        logger.setLevel(nivel_num)

        # Determinar arquivo de log
        if arquivo_log is None:
            # Usar nome do módulo como base para o arquivo
            nome_arquivo = nome.replace(".", "_").replace("__", "") + ".log"
            arquivo_log = nome_arquivo

        caminho_arquivo = self.diretorio_logs / arquivo_log

        # Configurar handler com rotação
        handler = logging.handlers.RotatingFileHandler(
            caminho_arquivo,
            maxBytes=self.tamanho_max_bytes,
            backupCount=self.backup_count,
            encoding="utf-8",
        )

        # Configurar formatação
        formato_log = formato or self.formato_padrao
        formatter = logging.Formatter(formato_log)
        handler.setFormatter(formatter)

        # Adicionar handler ao logger
        logger.addHandler(handler)

        # Adicionar handler de console se solicitado
        if console_output or nivel_log.upper() == "DEBUG":
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

        # Armazenar logger configurado
        self._loggers_configurados[nome] = logger

        # Log da criação do logger
        self.logger_sistema.debug(f"Logger configurado: {nome} -> {caminho_arquivo}")

        return logger

    def configurar_logger_modulo(
        self,
        nome_modulo: str,
        nivel: Optional[str] = None,
        console_output: bool = False,
    ) -> logging.Logger:
        """
        Configura um logger específico para um módulo do sistema.

        Args:
            nome_modulo: Nome do módulo (ex: "gerador_dados", "treinamento_modelo")
            nivel: Nível de logging específico
            console_output: Se deve exibir logs no console

        Returns:
            Logger configurado para o módulo
        """
        arquivo_log = f"{nome_modulo}.log"
        return self.obter_logger(
            nome_modulo,
            arquivo_log=arquivo_log,
            nivel=nivel,
            console_output=console_output,
        )

    def listar_arquivos_log(self) -> List[Dict[str, Any]]:
        """
        Lista todos os arquivos de log no diretório.

        Returns:
            Lista com informações dos arquivos de log
        """
        arquivos_log = []

        try:
            for arquivo in self.diretorio_logs.glob("*.log*"):
                if arquivo.is_file():
                    stat = arquivo.stat()
                    arquivos_log.append(
                        {
                            "nome": arquivo.name,
                            "caminho": str(arquivo),
                            "tamanho_mb": round(stat.st_size / (1024 * 1024), 2),
                            "modificado": datetime.fromtimestamp(stat.st_mtime),
                            "eh_backup": ".log." in arquivo.name
                            or arquivo.name.endswith(".gz"),
                        }
                    )

            # Ordenar por data de modificação (mais recente primeiro)
            arquivos_log.sort(key=lambda x: x["modificado"], reverse=True)

        except Exception as e:
            self.logger_sistema.error(f"Erro ao listar arquivos de log: {e}")

        return arquivos_log

    def limpar_logs_antigos(self, dias_retencao: Optional[int] = None) -> int:
        """
        Remove logs antigos baseado no período de retenção.

        Args:
            dias_retencao: Dias para manter logs (None usa configuração padrão)

        Returns:
            Número de arquivos removidos
        """
        dias = dias_retencao or self.dias_retencao
        data_limite = datetime.now() - timedelta(days=dias)
        arquivos_removidos = 0

        try:
            # Buscar todos os arquivos de log (incluindo backups e comprimidos)
            padroes = ["*.log.*", "*.log.gz", "*.log.bz2"]

            for padrao in padroes:
                for arquivo in self.diretorio_logs.glob(padrao):
                    if arquivo.is_file():
                        stat = arquivo.stat()
                        data_modificacao = datetime.fromtimestamp(stat.st_mtime)

                        if data_modificacao < data_limite:
                            try:
                                arquivo.unlink()
                                arquivos_removidos += 1
                                self.logger_sistema.info(
                                    f"Log antigo removido: {arquivo.name} "
                                    f"(modificado em {data_modificacao.strftime('%Y-%m-%d %H:%M:%S')})"
                                )
                            except Exception as e:
                                self.logger_sistema.error(
                                    f"Erro ao remover log {arquivo.name}: {e}"
                                )

            if arquivos_removidos > 0:
                self.logger_sistema.info(
                    f"Limpeza concluída: {arquivos_removidos} arquivos removidos "
                    f"(mais antigos que {dias} dias)"
                )
            else:
                self.logger_sistema.debug(
                    f"Nenhum log antigo encontrado para remoção (limite: {dias} dias)"
                )

        except Exception as e:
            self.logger_sistema.error(f"Erro durante limpeza de logs: {e}")

        return arquivos_removidos

    def comprimir_logs_antigos(self, dias_compressao: int = 7) -> int:
        """
        Comprime logs antigos para economizar espaço.

        Args:
            dias_compressao: Logs mais antigos que este número de dias serão comprimidos

        Returns:
            Número de arquivos comprimidos
        """
        if not self.compressao_logs:
            return 0

        data_limite = datetime.now() - timedelta(days=dias_compressao)
        arquivos_comprimidos = 0

        try:
            # Buscar arquivos de log não comprimidos (exceto logs ativos)
            for arquivo in self.diretorio_logs.glob("*.log.*"):
                if arquivo.is_file() and not arquivo.name.endswith((".gz", ".bz2")):
                    stat = arquivo.stat()
                    data_modificacao = datetime.fromtimestamp(stat.st_mtime)

                    if data_modificacao < data_limite:
                        try:
                            # Comprimir arquivo
                            arquivo_comprimido = arquivo.with_suffix(
                                arquivo.suffix + ".gz"
                            )

                            with open(arquivo, "rb") as f_in:
                                with gzip.open(arquivo_comprimido, "wb") as f_out:
                                    shutil.copyfileobj(f_in, f_out)

                            # Remover arquivo original
                            arquivo.unlink()
                            arquivos_comprimidos += 1

                            self.logger_sistema.info(
                                f"Log comprimido: {arquivo.name} -> {arquivo_comprimido.name}"
                            )

                        except Exception as e:
                            self.logger_sistema.error(
                                f"Erro ao comprimir log {arquivo.name}: {e}"
                            )

            if arquivos_comprimidos > 0:
                self.logger_sistema.info(
                    f"Compressão concluída: {arquivos_comprimidos} arquivos comprimidos"
                )

        except Exception as e:
            self.logger_sistema.error(f"Erro durante compressão de logs: {e}")

        return arquivos_comprimidos

    def executar_manutencao_logs(self) -> Dict[str, int]:
        """
        Executa manutenção completa dos logs (limpeza e compressão).

        Returns:
            Dicionário com estatísticas da manutenção
        """
        self.logger_sistema.info("Iniciando manutenção de logs")

        # Comprimir logs antigos primeiro
        comprimidos = self.comprimir_logs_antigos()

        # Depois limpar logs muito antigos
        removidos = self.limpar_logs_antigos()

        estatisticas = {
            "arquivos_comprimidos": comprimidos,
            "arquivos_removidos": removidos,
        }

        self.logger_sistema.info(
            f"Manutenção de logs concluída: {comprimidos} comprimidos, {removidos} removidos"
        )

        return estatisticas

    def obter_estatisticas_logs(self) -> Dict[str, Any]:
        """
        Obtém estatísticas dos logs do sistema.

        Returns:
            Dicionário com estatísticas dos logs
        """
        arquivos = self.listar_arquivos_log()

        total_arquivos = len(arquivos)
        total_tamanho_mb = sum(arquivo["tamanho_mb"] for arquivo in arquivos)

        arquivos_ativos = [a for a in arquivos if not a["eh_backup"]]
        arquivos_backup = [a for a in arquivos if a["eh_backup"]]

        estatisticas = {
            "total_arquivos": total_arquivos,
            "total_tamanho_mb": round(total_tamanho_mb, 2),
            "arquivos_ativos": len(arquivos_ativos),
            "arquivos_backup": len(arquivos_backup),
            "diretorio_logs": str(self.diretorio_logs.absolute()),
            "configuracao": {
                "nivel_padrao": self.nivel_padrao,
                "tamanho_max_mb": self.tamanho_max_bytes // (1024 * 1024),
                "backup_count": self.backup_count,
                "dias_retencao": self.dias_retencao,
                "compressao_ativa": self.compressao_logs,
            },
        }

        if arquivos:
            estatisticas["log_mais_recente"] = max(
                arquivo["modificado"] for arquivo in arquivos
            ).strftime("%Y-%m-%d %H:%M:%S")

            estatisticas["log_mais_antigo"] = min(
                arquivo["modificado"] for arquivo in arquivos
            ).strftime("%Y-%m-%d %H:%M:%S")

        return estatisticas

    def configurar_logging_global(self) -> None:
        """
        Configura logging global para capturar logs de bibliotecas externas.
        """
        # Configurar nível para bibliotecas específicas
        logging.getLogger("urllib3").setLevel(logging.WARNING)
        logging.getLogger("requests").setLevel(logging.WARNING)
        logging.getLogger("matplotlib").setLevel(logging.WARNING)
        logging.getLogger("PIL").setLevel(logging.WARNING)

        # Configurar handler global se necessário
        root_logger = logging.getLogger()
        if not root_logger.handlers:
            handler = logging.handlers.RotatingFileHandler(
                self.diretorio_logs / "global.log",
                maxBytes=self.tamanho_max_bytes,
                backupCount=self.backup_count,
                encoding="utf-8",
            )
            formatter = logging.Formatter(self.formato_padrao)
            handler.setFormatter(formatter)
            root_logger.addHandler(handler)
            root_logger.setLevel(logging.WARNING)  # Apenas warnings e erros globais

        self.logger_sistema.debug("Logging global configurado")


# Instância global do gerenciador de logging
_gerenciador_logging: Optional[GerenciadorLogging] = None


def inicializar_logging(
    diretorio_logs: str = "logs",
    nivel: str = "INFO",
    tamanho_max_mb: int = 10,
    backup_count: int = 5,
    dias_retencao: int = 30,
) -> GerenciadorLogging:
    """
    Inicializa o sistema de logging global.

    Args:
        diretorio_logs: Diretório para armazenar logs
        nivel: Nível de logging padrão
        tamanho_max_mb: Tamanho máximo de cada arquivo de log
        backup_count: Número de backups a manter
        dias_retencao: Dias para manter logs antigos

    Returns:
        Instância do gerenciador de logging
    """
    global _gerenciador_logging

    if _gerenciador_logging is None:
        _gerenciador_logging = GerenciadorLogging(
            diretorio_logs=diretorio_logs,
            nivel_padrao=nivel,
            tamanho_max_mb=tamanho_max_mb,
            backup_count=backup_count,
            dias_retencao=dias_retencao,
        )
        _gerenciador_logging.configurar_logging_global()

    return _gerenciador_logging


def obter_logger(
    nome: str,
    arquivo_log: Optional[str] = None,
    nivel: Optional[str] = None,
    console_output: bool = False,
) -> logging.Logger:
    """
    Função utilitária para obter um logger configurado.

    Args:
        nome: Nome do logger
        arquivo_log: Arquivo de log específico
        nivel: Nível de logging
        console_output: Se deve exibir no console

    Returns:
        Logger configurado
    """
    global _gerenciador_logging

    if _gerenciador_logging is None:
        _gerenciador_logging = inicializar_logging()

    return _gerenciador_logging.obter_logger(
        nome=nome, arquivo_log=arquivo_log, nivel=nivel, console_output=console_output
    )


def executar_manutencao_logs() -> Dict[str, int]:
    """
    Executa manutenção dos logs (limpeza e compressão).

    Returns:
        Estatísticas da manutenção
    """
    global _gerenciador_logging

    if _gerenciador_logging is None:
        _gerenciador_logging = inicializar_logging()

    return _gerenciador_logging.executar_manutencao_logs()


def obter_estatisticas_logs() -> Dict[str, Any]:
    """
    Obtém estatísticas dos logs do sistema.

    Returns:
        Estatísticas dos logs
    """
    global _gerenciador_logging

    if _gerenciador_logging is None:
        _gerenciador_logging = inicializar_logging()

    return _gerenciador_logging.obter_estatisticas_logs()


if __name__ == "__main__":
    # Exemplo de uso do sistema de logging
    print("=== Sistema de Logging - POC Fábrica de Bolos ML ===")

    # Inicializar sistema de logging
    gerenciador = inicializar_logging(nivel="DEBUG")

    # Obter logger para teste
    logger_teste = obter_logger("teste_logging", console_output=True)

    # Testar diferentes níveis de log
    logger_teste.debug("Mensagem de debug - detalhes técnicos")
    logger_teste.info("Mensagem informativa - operação normal")
    logger_teste.warning("Mensagem de aviso - situação que requer atenção")
    logger_teste.error("Mensagem de erro - falha na operação")

    # Testar logger específico para módulo
    logger_modulo = gerenciador.configurar_logger_modulo("teste_modulo", nivel="INFO")
    logger_modulo.info("Logger de módulo configurado com sucesso")

    # Exibir estatísticas
    print("\nEstatísticas dos logs:")
    stats = obter_estatisticas_logs()
    for chave, valor in stats.items():
        if isinstance(valor, dict):
            print(f"{chave}:")
            for sub_chave, sub_valor in valor.items():
                print(f"  {sub_chave}: {sub_valor}")
        else:
            print(f"{chave}: {valor}")

    # Listar arquivos de log
    print("\nArquivos de log:")
    arquivos = gerenciador.listar_arquivos_log()
    for arquivo in arquivos[:5]:  # Mostrar apenas os 5 mais recentes
        print(
            f"  {arquivo['nome']} - {arquivo['tamanho_mb']}MB - {arquivo['modificado']}"
        )

    print("\n=== Sistema de logging configurado com sucesso ===")
