"""
Módulo de Configuração - POC Fábrica de Bolos ML

Este módulo gerencia todas as configurações do sistema, incluindo:
- Carregamento de parâmetros de configuração
- Validação de configurações
- Documentação de parâmetros
- Valores padrão e validações de tipo

Requisitos: 6.3, 6.4
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Tuple, Optional, Union
from dataclasses import dataclass, field
import warnings


@dataclass
class ConfiguracaoDados:
    """
    Configurações relacionadas à geração e processamento de dados.

    Atributos:
        data_inicio: Data de início do período de dados sintéticos
        data_fim: Data de fim do período de dados sintéticos
        tipos_bolo: Lista de tipos de bolos disponíveis
        precos_unitarios: Dicionário com faixas de preços por tipo de bolo
        quantidade_min: Quantidade mínima vendida por dia
        quantidade_max: Quantidade máxima vendida por dia
        multiplicador_dezembro: Multiplicador de demanda para dezembro
        multiplicador_feriado: Multiplicador de demanda para feriados
        multiplicador_fim_semana: Multiplicador de demanda para fins de semana
    """

    data_inicio: datetime = datetime(2019, 1, 1)
    data_fim: datetime = datetime(2023, 12, 31)
    tipos_bolo: List[str] = field(
        default_factory=lambda: [
            "chocolate",
            "baunilha",
            "morango",
            "cenoura",
            "coco",
            "limao",
        ]
    )
    precos_unitarios: Dict[str, Tuple[float, float]] = field(
        default_factory=lambda: {
            "chocolate": (15.0, 25.0),
            "baunilha": (12.0, 20.0),
            "morango": (18.0, 28.0),
            "cenoura": (10.0, 18.0),
            "coco": (14.0, 22.0),
            "limao": (13.0, 21.0),
        }
    )
    quantidade_min: int = 50
    quantidade_max: int = 500
    multiplicador_dezembro: float = 2.5
    multiplicador_feriado: float = 1.8
    multiplicador_fim_semana: float = 1.3


@dataclass
class ConfiguracaoCustos:
    """
    Configurações relacionadas ao cálculo de custos de produção.

    Atributos:
        custo_ingredientes: Faixa de custos diários de ingredientes (min, max)
        custo_mao_obra: Faixa de custos diários de mão de obra (min, max)
        custo_energia: Faixa de custos diários de energia (min, max)
        custo_logistica: Faixa de custos diários de logística (min, max)
        correlacao_volume: Correlação entre custos e volume de produção (0-1)
    """

    custo_ingredientes: Tuple[float, float] = (800, 2000)
    custo_mao_obra: Tuple[float, float] = (500, 1200)
    custo_energia: Tuple[float, float] = (200, 600)
    custo_logistica: Tuple[float, float] = (150, 400)
    correlacao_volume: float = 0.7


@dataclass
class ConfiguracaoModelo:
    """
    Configurações do modelo de Machine Learning XGBoost.

    Atributos:
        parametros_xgboost: Parâmetros do algoritmo XGBoost
        tamanho_teste: Proporção dos dados para teste (0-1)
        tamanho_validacao: Proporção dos dados para validação (0-1)
        features_temporais: Lista de features temporais a serem criadas
        features_lag: Lista de features de lag e médias móveis
        meses_previsao: Número de meses para previsão futura
    """

    parametros_xgboost: Dict[str, Any] = field(
        default_factory=lambda: {
            "n_estimators": 100,
            "max_depth": 6,
            "learning_rate": 0.1,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "random_state": 42,
        }
    )
    tamanho_teste: float = 0.2
    tamanho_validacao: float = 0.2
    features_temporais: List[str] = field(
        default_factory=lambda: [
            "mes",
            "dia_semana",
            "dia_ano",
            "eh_feriado",
            "eh_fim_semana",
            "eh_dezembro",
        ]
    )
    features_lag: List[str] = field(
        default_factory=lambda: ["media_movel_7d", "media_movel_30d", "tendencia"]
    )
    meses_previsao: int = 12


@dataclass
class ConfiguracaoDashboard:
    """
    Configurações do dashboard Streamlit.

    Atributos:
        titulo: Título da aplicação
        porta: Porta para execução do Streamlit
        tema: Tema visual (light/dark)
        cores_tipos_bolo: Cores para cada tipo de bolo nos gráficos
        altura_grafico: Altura padrão dos gráficos em pixels
        largura_grafico: Largura padrão dos gráficos em pixels
    """

    titulo: str = "POC Fábrica de Bolos - Análise de Demanda e Custos"
    porta: int = 8501
    tema: str = "light"
    cores_tipos_bolo: Dict[str, str] = field(
        default_factory=lambda: {
            "chocolate": "#8B4513",
            "baunilha": "#F5DEB3",
            "morango": "#FFB6C1",
            "cenoura": "#FFA500",
            "coco": "#FFFFFF",
            "limao": "#FFFF00",
        }
    )
    altura_grafico: int = 400
    largura_grafico: int = 800


@dataclass
class ConfiguracaoCaminhos:
    """
    Configurações de caminhos de arquivos e diretórios.

    Atributos:
        dados_bronze: Caminho para dados da camada Bronze
        dados_silver: Caminho para dados da camada Silver
        dados_gold: Caminho para dados da camada Gold
        modelos: Caminho para armazenamento de modelos
        logs: Caminho para arquivos de log
        config_arquivo: Caminho para arquivo de configuração personalizada
    """

    dados_bronze: str = "dados/bronze"
    dados_silver: str = "dados/silver"
    dados_gold: str = "dados/gold"
    modelos: str = "modelos"
    logs: str = "logs"
    config_arquivo: str = "config_personalizada.json"


@dataclass
class ConfiguracaoLogging:
    """
    Configurações do sistema de logging.

    Atributos:
        nivel: Nível de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        formato: Formato das mensagens de log
        arquivo_log: Caminho do arquivo de log principal
        rotacao_logs: Se deve fazer rotação de logs
        tamanho_max_mb: Tamanho máximo do arquivo de log em MB
        backup_count: Número de arquivos de backup a manter
        dias_retencao: Dias para manter logs antigos
        compressao_logs: Se deve comprimir logs antigos
        console_output: Se deve exibir logs no console (modo DEBUG)
    """

    nivel: str = "INFO"
    formato: str = (
        "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
    )
    arquivo_log: str = "logs/fabrica_bolos.log"
    rotacao_logs: bool = True
    tamanho_max_mb: int = 10
    backup_count: int = 5
    dias_retencao: int = 30
    compressao_logs: bool = True
    console_output: bool = False


@dataclass
class ConfiguracaoTestes:
    """
    Configurações para testes baseados em propriedades e validações.

    Atributos:
        max_examples: Número máximo de exemplos para testes Hypothesis
        deadline: Tempo limite em milissegundos para cada teste
        tolerancia_float: Tolerância para comparações de números float
        tolerancia_percentual: Tolerância percentual para validações
        seed_aleatoria: Seed para reprodutibilidade dos testes
    """

    max_examples: int = 100
    deadline: int = 10000
    tolerancia_float: float = 1e-6
    tolerancia_percentual: float = 0.01
    seed_aleatoria: int = 42


@dataclass
class ConfiguracaoCompleta:
    """
    Configuração completa do sistema POC Fábrica de Bolos ML.

    Agrupa todas as configurações específicas em uma única classe.
    """

    dados: ConfiguracaoDados = field(default_factory=ConfiguracaoDados)
    custos: ConfiguracaoCustos = field(default_factory=ConfiguracaoCustos)
    modelo: ConfiguracaoModelo = field(default_factory=ConfiguracaoModelo)
    dashboard: ConfiguracaoDashboard = field(default_factory=ConfiguracaoDashboard)
    caminhos: ConfiguracaoCaminhos = field(default_factory=ConfiguracaoCaminhos)
    logging: ConfiguracaoLogging = field(default_factory=ConfiguracaoLogging)
    testes: ConfiguracaoTestes = field(default_factory=ConfiguracaoTestes)


class GerenciadorConfiguracao:
    """
    Gerenciador principal de configurações do sistema.

    Responsável por:
    - Carregar configurações padrão
    - Validar parâmetros de configuração
    - Carregar configurações personalizadas de arquivo
    - Fornecer acesso centralizado às configurações
    """

    def __init__(self, arquivo_config: Optional[str] = None):
        """
        Inicializa o gerenciador de configuração.

        Args:
            arquivo_config: Caminho opcional para arquivo de configuração personalizada
        """
        self.config = ConfiguracaoCompleta()
        self.logger = self._configurar_logger()

        if arquivo_config:
            self.carregar_configuracao_personalizada(arquivo_config)

        self.validar_configuracao()

    def _configurar_logger(self) -> logging.Logger:
        """
        Configura o sistema de logging baseado nas configurações.

        Returns:
            Logger configurado
        """
        # Importar sistema de logging aqui para evitar dependência circular
        try:
            from .sistema_logging import inicializar_logging, obter_logger

            # Inicializar sistema de logging com configurações
            inicializar_logging(
                diretorio_logs=os.path.dirname(self.config.logging.arquivo_log),
                nivel=self.config.logging.nivel,
                tamanho_max_mb=self.config.logging.tamanho_max_mb,
                backup_count=5,
                dias_retencao=30,
            )

            # Obter logger configurado
            logger = obter_logger(__name__, arquivo_log="configuracao.log")

        except ImportError:
            # Fallback para configuração básica se sistema_logging não estiver disponível
            logger = logging.getLogger(__name__)

            # Criar diretório de logs se não existir
            os.makedirs(os.path.dirname(self.config.logging.arquivo_log), exist_ok=True)

            # Configurar handler de arquivo
            handler = logging.FileHandler(self.config.logging.arquivo_log)
            formatter = logging.Formatter(self.config.logging.formato)
            handler.setFormatter(formatter)

            # Configurar nível de logging
            nivel = getattr(logging, self.config.logging.nivel.upper(), logging.INFO)
            logger.setLevel(nivel)
            handler.setLevel(nivel)

            logger.addHandler(handler)

        return logger

    def carregar_configuracao_personalizada(self, arquivo_config: str) -> None:
        """
        Carrega configurações personalizadas de um arquivo JSON.

        Args:
            arquivo_config: Caminho para o arquivo de configuração JSON

        Raises:
            FileNotFoundError: Se o arquivo não for encontrado
            json.JSONDecodeError: Se o arquivo não for um JSON válido
        """
        try:
            if os.path.exists(arquivo_config):
                with open(arquivo_config, "r", encoding="utf-8") as f:
                    config_personalizada = json.load(f)

                self._aplicar_configuracao_personalizada(config_personalizada)
                self.logger.info(
                    f"Configuração personalizada carregada de {arquivo_config}"
                )
            else:
                self.logger.warning(
                    f"Arquivo de configuração {arquivo_config} não encontrado. Usando configurações padrão."
                )

        except json.JSONDecodeError as e:
            self.logger.error(
                f"Erro ao decodificar JSON do arquivo {arquivo_config}: {e}"
            )
            raise
        except Exception as e:
            self.logger.error(f"Erro inesperado ao carregar configuração: {e}")
            raise

    def _aplicar_configuracao_personalizada(self, config_dict: Dict[str, Any]) -> None:
        """
        Aplica configurações personalizadas sobre as configurações padrão.

        Args:
            config_dict: Dicionário com configurações personalizadas
        """
        for secao, valores in config_dict.items():
            if hasattr(self.config, secao):
                secao_config = getattr(self.config, secao)
                for chave, valor in valores.items():
                    if hasattr(secao_config, chave):
                        setattr(secao_config, chave, valor)
                        self.logger.debug(
                            f"Configuração atualizada: {secao}.{chave} = {valor}"
                        )
                    else:
                        self.logger.warning(
                            f"Configuração desconhecida ignorada: {secao}.{chave}"
                        )
            else:
                self.logger.warning(
                    f"Seção de configuração desconhecida ignorada: {secao}"
                )

    def validar_configuracao(self) -> None:
        """
        Valida todas as configurações carregadas.

        Raises:
            ValueError: Se alguma configuração for inválida
        """
        self._validar_configuracao_dados()
        self._validar_configuracao_custos()
        self._validar_configuracao_modelo()
        self._validar_configuracao_dashboard()
        self._validar_configuracao_caminhos()
        self._validar_configuracao_testes()

        self.logger.info("Todas as configurações foram validadas com sucesso")

    def _validar_configuracao_dados(self) -> None:
        """Valida configurações de dados."""
        dados = self.config.dados

        # Validar período de dados
        if dados.data_fim <= dados.data_inicio:
            raise ValueError("Data de fim deve ser posterior à data de início")

        periodo_anos = (dados.data_fim - dados.data_inicio).days / 365.25
        if periodo_anos < 4.5 or periodo_anos > 5.5:
            warnings.warn(
                f"Período de dados ({periodo_anos:.1f} anos) não está próximo de 5 anos"
            )

        # Validar tipos de bolo
        if not dados.tipos_bolo:
            raise ValueError("Lista de tipos de bolo não pode estar vazia")

        # Validar preços unitários
        for tipo_bolo in dados.tipos_bolo:
            if tipo_bolo not in dados.precos_unitarios:
                raise ValueError(f"Preço não definido para tipo de bolo: {tipo_bolo}")

            preco_min, preco_max = dados.precos_unitarios[tipo_bolo]
            if preco_min <= 0 or preco_max <= 0 or preco_min >= preco_max:
                raise ValueError(
                    f"Faixa de preços inválida para {tipo_bolo}: ({preco_min}, {preco_max})"
                )

        # Validar quantidades
        if dados.quantidade_min <= 0 or dados.quantidade_max <= 0:
            raise ValueError("Quantidades mínima e máxima devem ser positivas")

        if dados.quantidade_min >= dados.quantidade_max:
            raise ValueError("Quantidade mínima deve ser menor que a máxima")

        # Validar multiplicadores
        multiplicadores = [
            dados.multiplicador_dezembro,
            dados.multiplicador_feriado,
            dados.multiplicador_fim_semana,
        ]

        for mult in multiplicadores:
            if mult <= 0:
                raise ValueError("Multiplicadores devem ser positivos")

    def _validar_configuracao_custos(self) -> None:
        """Valida configurações de custos."""
        custos = self.config.custos

        # Validar faixas de custos
        faixas_custos = [
            ("ingredientes", custos.custo_ingredientes),
            ("mao_obra", custos.custo_mao_obra),
            ("energia", custos.custo_energia),
            ("logistica", custos.custo_logistica),
        ]

        for nome, (custo_min, custo_max) in faixas_custos:
            if custo_min <= 0 or custo_max <= 0:
                raise ValueError(f"Custos de {nome} devem ser positivos")

            if custo_min >= custo_max:
                raise ValueError(f"Custo mínimo de {nome} deve ser menor que o máximo")

        # Validar correlação
        if not (0 <= custos.correlacao_volume <= 1):
            raise ValueError("Correlação de volume deve estar entre 0 e 1")

    def _validar_configuracao_modelo(self) -> None:
        """Valida configurações do modelo."""
        modelo = self.config.modelo

        # Validar tamanhos de divisão
        if not (0 < modelo.tamanho_teste < 1):
            raise ValueError("Tamanho de teste deve estar entre 0 e 1")

        if not (0 < modelo.tamanho_validacao < 1):
            raise ValueError("Tamanho de validação deve estar entre 0 e 1")

        if modelo.tamanho_teste + modelo.tamanho_validacao >= 1:
            raise ValueError(
                "Soma dos tamanhos de teste e validação deve ser menor que 1"
            )

        # Validar parâmetros XGBoost
        params = modelo.parametros_xgboost
        if params.get("n_estimators", 0) <= 0:
            raise ValueError("n_estimators deve ser positivo")

        learning_rate = params.get(
            "learning_rate", 0.1
        )  # Default value from ConfiguracaoModelo
        if not (0 < learning_rate <= 1):
            raise ValueError("learning_rate deve estar entre 0 e 1")

        # Validar features
        if not modelo.features_temporais:
            raise ValueError("Lista de features temporais não pode estar vazia")

        # Validar meses de previsão
        if modelo.meses_previsao <= 0:
            raise ValueError("Número de meses para previsão deve ser positivo")

    def _validar_configuracao_dashboard(self) -> None:
        """Valida configurações do dashboard."""
        dashboard = self.config.dashboard

        # Validar porta
        if not (1024 <= dashboard.porta <= 65535):
            raise ValueError("Porta deve estar entre 1024 e 65535")

        # Validar tema
        if dashboard.tema not in ["light", "dark"]:
            raise ValueError("Tema deve ser 'light' ou 'dark'")

        # Validar dimensões de gráficos
        if dashboard.altura_grafico <= 0 or dashboard.largura_grafico <= 0:
            raise ValueError("Dimensões de gráficos devem ser positivas")

        # Validar cores para tipos de bolo
        tipos_bolo = self.config.dados.tipos_bolo
        for tipo_bolo in tipos_bolo:
            if tipo_bolo not in dashboard.cores_tipos_bolo:
                warnings.warn(f"Cor não definida para tipo de bolo: {tipo_bolo}")

    def _validar_configuracao_caminhos(self) -> None:
        """Valida configurações de caminhos."""
        caminhos = self.config.caminhos

        # Criar diretórios se não existirem
        diretorios = [
            caminhos.dados_bronze,
            caminhos.dados_silver,
            caminhos.dados_gold,
            caminhos.modelos,
            caminhos.logs,
        ]

        for diretorio in diretorios:
            try:
                os.makedirs(diretorio, exist_ok=True)
                self.logger.debug(f"Diretório verificado/criado: {diretorio}")
            except Exception as e:
                raise ValueError(f"Erro ao criar diretório {diretorio}: {e}")

    def _validar_configuracao_testes(self) -> None:
        """Valida configurações de testes."""
        testes = self.config.testes

        # Validar parâmetros Hypothesis
        if testes.max_examples <= 0:
            raise ValueError("max_examples deve ser positivo")

        if testes.deadline <= 0:
            raise ValueError("deadline deve ser positivo")

        # Validar tolerâncias
        if testes.tolerancia_float <= 0:
            raise ValueError("tolerancia_float deve ser positiva")

        if not (0 < testes.tolerancia_percentual < 1):
            raise ValueError("tolerancia_percentual deve estar entre 0 e 1")

    def salvar_configuracao_atual(self, arquivo_saida: str) -> None:
        """
        Salva a configuração atual em um arquivo JSON.

        Args:
            arquivo_saida: Caminho para salvar a configuração
        """
        try:
            config_dict = {
                "dados": {
                    "data_inicio": self.config.dados.data_inicio.isoformat(),
                    "data_fim": self.config.dados.data_fim.isoformat(),
                    "tipos_bolo": self.config.dados.tipos_bolo,
                    "precos_unitarios": self.config.dados.precos_unitarios,
                    "quantidade_min": self.config.dados.quantidade_min,
                    "quantidade_max": self.config.dados.quantidade_max,
                    "multiplicador_dezembro": self.config.dados.multiplicador_dezembro,
                    "multiplicador_feriado": self.config.dados.multiplicador_feriado,
                    "multiplicador_fim_semana": self.config.dados.multiplicador_fim_semana,
                },
                "custos": {
                    "custo_ingredientes": self.config.custos.custo_ingredientes,
                    "custo_mao_obra": self.config.custos.custo_mao_obra,
                    "custo_energia": self.config.custos.custo_energia,
                    "custo_logistica": self.config.custos.custo_logistica,
                    "correlacao_volume": self.config.custos.correlacao_volume,
                },
                "modelo": {
                    "parametros_xgboost": self.config.modelo.parametros_xgboost,
                    "tamanho_teste": self.config.modelo.tamanho_teste,
                    "tamanho_validacao": self.config.modelo.tamanho_validacao,
                    "features_temporais": self.config.modelo.features_temporais,
                    "features_lag": self.config.modelo.features_lag,
                    "meses_previsao": self.config.modelo.meses_previsao,
                },
                "dashboard": {
                    "titulo": self.config.dashboard.titulo,
                    "porta": self.config.dashboard.porta,
                    "tema": self.config.dashboard.tema,
                    "cores_tipos_bolo": self.config.dashboard.cores_tipos_bolo,
                    "altura_grafico": self.config.dashboard.altura_grafico,
                    "largura_grafico": self.config.dashboard.largura_grafico,
                },
                "caminhos": {
                    "dados_bronze": self.config.caminhos.dados_bronze,
                    "dados_silver": self.config.caminhos.dados_silver,
                    "dados_gold": self.config.caminhos.dados_gold,
                    "modelos": self.config.caminhos.modelos,
                    "logs": self.config.caminhos.logs,
                    "config_arquivo": self.config.caminhos.config_arquivo,
                },
                "logging": {
                    "nivel": self.config.logging.nivel,
                    "formato": self.config.logging.formato,
                    "arquivo_log": self.config.logging.arquivo_log,
                    "rotacao_logs": self.config.logging.rotacao_logs,
                    "tamanho_max_mb": self.config.logging.tamanho_max_mb,
                },
                "testes": {
                    "max_examples": self.config.testes.max_examples,
                    "deadline": self.config.testes.deadline,
                    "tolerancia_float": self.config.testes.tolerancia_float,
                    "tolerancia_percentual": self.config.testes.tolerancia_percentual,
                    "seed_aleatoria": self.config.testes.seed_aleatoria,
                },
            }

            with open(arquivo_saida, "w", encoding="utf-8") as f:
                json.dump(config_dict, f, indent=2, ensure_ascii=False)

            self.logger.info(f"Configuração salva em {arquivo_saida}")

        except Exception as e:
            self.logger.error(f"Erro ao salvar configuração: {e}")
            raise

    def obter_configuracao(
        self, secao: Optional[str] = None
    ) -> Union[ConfiguracaoCompleta, Any]:
        """
        Obtém configuração completa ou de uma seção específica.

        Args:
            secao: Nome da seção (dados, custos, modelo, dashboard, caminhos, logging, testes)
                  Se None, retorna configuração completa

        Returns:
            Configuração solicitada

        Raises:
            ValueError: Se a seção não existir
        """
        if secao is None:
            return self.config

        if hasattr(self.config, secao):
            return getattr(self.config, secao)
        else:
            raise ValueError(f"Seção de configuração '{secao}' não existe")

    def listar_configuracoes(self) -> Dict[str, Dict[str, Any]]:
        """
        Lista todas as configurações atuais de forma estruturada.

        Returns:
            Dicionário com todas as configurações organizadas por seção
        """
        return {
            "dados": {
                "periodo": f"{self.config.dados.data_inicio.date()} a {self.config.dados.data_fim.date()}",
                "tipos_bolo": len(self.config.dados.tipos_bolo),
                "faixa_quantidade": f"{self.config.dados.quantidade_min}-{self.config.dados.quantidade_max}",
                "multiplicadores": {
                    "dezembro": self.config.dados.multiplicador_dezembro,
                    "feriado": self.config.dados.multiplicador_feriado,
                    "fim_semana": self.config.dados.multiplicador_fim_semana,
                },
            },
            "modelo": {
                "algoritmo": "XGBoost",
                "divisao_dados": f"treino: {1 - self.config.modelo.tamanho_teste - self.config.modelo.tamanho_validacao:.1%}, "
                f"validacao: {self.config.modelo.tamanho_validacao:.1%}, "
                f"teste: {self.config.modelo.tamanho_teste:.1%}",
                "features": len(self.config.modelo.features_temporais)
                + len(self.config.modelo.features_lag),
                "meses_previsao": self.config.modelo.meses_previsao,
            },
            "dashboard": {
                "porta": self.config.dashboard.porta,
                "tema": self.config.dashboard.tema,
                "dimensoes_grafico": f"{self.config.dashboard.largura_grafico}x{self.config.dashboard.altura_grafico}",
            },
            "sistema": {
                "logging_nivel": self.config.logging.nivel,
                "testes_max_examples": self.config.testes.max_examples,
                "diretorios_criados": 5,  # bronze, silver, gold, modelos, logs
            },
        }


# Instância global do gerenciador de configuração
_gerenciador_config: Optional[GerenciadorConfiguracao] = None


def obter_configuracao(
    secao: Optional[str] = None, arquivo_config: Optional[str] = None
) -> Union[ConfiguracaoCompleta, Any]:
    """
    Função utilitária para obter configurações do sistema.

    Args:
        secao: Seção específica da configuração (opcional)
        arquivo_config: Arquivo de configuração personalizada (opcional)

    Returns:
        Configuração solicitada
    """
    global _gerenciador_config

    if _gerenciador_config is None:
        _gerenciador_config = GerenciadorConfiguracao(arquivo_config)

    return _gerenciador_config.obter_configuracao(secao)


def validar_configuracao_sistema() -> bool:
    """
    Valida se todas as configurações do sistema estão corretas.

    Returns:
        True se todas as configurações são válidas

    Raises:
        ValueError: Se alguma configuração for inválida
    """
    global _gerenciador_config

    if _gerenciador_config is None:
        _gerenciador_config = GerenciadorConfiguracao()

    try:
        _gerenciador_config.validar_configuracao()
        return True
    except Exception:
        raise


def listar_configuracoes_sistema() -> Dict[str, Dict[str, Any]]:
    """
    Lista todas as configurações do sistema de forma organizada.

    Returns:
        Dicionário com resumo das configurações
    """
    global _gerenciador_config

    if _gerenciador_config is None:
        _gerenciador_config = GerenciadorConfiguracao()

    return _gerenciador_config.listar_configuracoes()


if __name__ == "__main__":
    # Exemplo de uso do módulo de configuração
    print("=== Módulo de Configuração - POC Fábrica de Bolos ML ===")

    # Criar gerenciador de configuração
    gerenciador = GerenciadorConfiguracao()

    # Listar configurações
    print("\nConfigurações atuais:")
    configuracoes = gerenciador.listar_configuracoes()

    for secao, valores in configuracoes.items():
        print(f"\n{secao.upper()}:")
        for chave, valor in valores.items():
            print(f"  {chave}: {valor}")

    # Exemplo de validação
    try:
        gerenciador.validar_configuracao()
        print("\n✅ Todas as configurações são válidas!")
    except ValueError as e:
        print(f"\n❌ Erro de configuração: {e}")

    # Exemplo de acesso a configuração específica
    config_dados = gerenciador.obter_configuracao("dados")
    print(f"\nTipos de bolo configurados: {config_dados.tipos_bolo}")

    print("\n=== Módulo de configuração carregado com sucesso ===")
