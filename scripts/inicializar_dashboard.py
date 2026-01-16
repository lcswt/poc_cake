#!/usr/bin/env python3
"""
Script de Inicialização do Dashboard - POC Fábrica de Bolos ML

Este script implementa a inicialização automática do dashboard Streamlit com:
- Carregamento automático de dados e modelos
- Verificação de integridade antes da inicialização
- Opções de configuração para o dashboard

Requisitos atendidos: 5.1

Uso:
    python scripts/inicializar_dashboard.py                    # Inicialização padrão
    python scripts/inicializar_dashboard.py --verificar       # Apenas verificar integridade
    python scripts/inicializar_dashboard.py --config custom   # Usar configuração personalizada
    python scripts/inicializar_dashboard.py --porta 8502      # Especificar porta
    python scripts/inicializar_dashboard.py --debug           # Modo debug
"""

import argparse
import os
import sys
import json
import subprocess
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import pandas as pd

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import CAMINHOS, DASHBOARD_CONFIG, LOGGING_CONFIG
from utils.logging_utils import configurar_logging_script

# Configurar logging
logger = configurar_logging_script(__name__, console_output=True)


class InicializadorDashboard:
    """
    Classe responsável pela inicialização do dashboard Streamlit.

    Funcionalidades:
    - Verificação de integridade de dados e modelos
    - Carregamento automático de configurações
    - Validação de dependências do sistema
    - Inicialização do servidor Streamlit
    """

    def __init__(self, config_personalizada: Optional[str] = None):
        """
        Inicializa o inicializador do dashboard.

        Args:
            config_personalizada: Caminho para arquivo de configuração personalizada
        """
        self.config_personalizada = config_personalizada
        self.config_dashboard = self._carregar_configuracao()
        self.status_integridade = {}
        self.dados_disponiveis = {}
        self.modelos_disponiveis = {}

        logger.info("InicializadorDashboard inicializado")

    def _carregar_configuracao(self) -> Dict[str, Any]:
        """
        Carrega configuração do dashboard (padrão ou personalizada).

        Returns:
            Dicionário com configurações do dashboard
        """
        config = DASHBOARD_CONFIG.copy()

        if self.config_personalizada:
            try:
                with open(self.config_personalizada, "r", encoding="utf-8") as f:
                    config_custom = json.load(f)

                # Mesclar configurações (personalizada sobrescreve padrão)
                config.update(config_custom)
                logger.info(
                    f"Configuração personalizada carregada: {self.config_personalizada}"
                )

            except Exception as e:
                logger.warning(f"Erro ao carregar configuração personalizada: {e}")
                logger.info("Usando configuração padrão")

        return config

    def verificar_integridade_sistema(self) -> Dict[str, Any]:
        """
        Verifica integridade completa do sistema antes da inicialização.

        Returns:
            Dicionário com status de integridade de todos os componentes
        """
        logger.info("Iniciando verificação de integridade do sistema...")

        integridade = {
            "timestamp": datetime.now().isoformat(),
            "sistema_ok": True,
            "componentes": {},
            "alertas": [],
            "recomendacoes": [],
        }

        # Verificar estrutura de diretórios
        integridade["componentes"]["diretorios"] = self._verificar_diretorios()

        # Verificar dados disponíveis
        integridade["componentes"]["dados"] = self._verificar_dados()

        # Verificar modelos disponíveis
        integridade["componentes"]["modelos"] = self._verificar_modelos()

        # Verificar dependências Python
        integridade["componentes"]["dependencias"] = self._verificar_dependencias()

        # Verificar configurações
        integridade["componentes"]["configuracoes"] = self._verificar_configuracoes()

        # Determinar status geral
        componentes_criticos = ["diretorios", "dados", "dependencias"]
        for componente in componentes_criticos:
            if not integridade["componentes"][componente]["status_ok"]:
                integridade["sistema_ok"] = False
                integridade["alertas"].append(
                    f"Componente crítico com problemas: {componente}"
                )

        # Gerar recomendações
        integridade["recomendacoes"] = self._gerar_recomendacoes(integridade)

        self.status_integridade = integridade

        if integridade["sistema_ok"]:
            logger.info("✅ Verificação de integridade concluída - Sistema OK")
        else:
            logger.warning("⚠️ Verificação de integridade encontrou problemas")

        return integridade

    def _verificar_diretorios(self) -> Dict[str, Any]:
        """Verifica se todos os diretórios necessários existem."""
        logger.debug("Verificando estrutura de diretórios...")

        diretorios_necessarios = [
            CAMINHOS["dados"],
            CAMINHOS["dados_bronze"],
            CAMINHOS["dados_silver"],
            CAMINHOS["dados_gold"],
            CAMINHOS["modelos"],
            CAMINHOS["logs"],
            CAMINHOS["app"],
        ]

        diretorios_faltando = []
        diretorios_ok = []

        for diretorio in diretorios_necessarios:
            if os.path.exists(diretorio):
                diretorios_ok.append(diretorio)
            else:
                diretorios_faltando.append(diretorio)

        status_ok = len(diretorios_faltando) == 0

        return {
            "status_ok": status_ok,
            "diretorios_ok": len(diretorios_ok),
            "diretorios_faltando": diretorios_faltando,
            "total_verificados": len(diretorios_necessarios),
        }

    def _verificar_dados(self) -> Dict[str, Any]:
        """Verifica disponibilidade e qualidade dos dados."""
        logger.debug("Verificando dados disponíveis...")

        # Arquivos de dados essenciais
        arquivos_essenciais = {
            "vendas_bronze": os.path.join(
                CAMINHOS["dados_bronze"], "vendas_diarias.csv"
            ),
            "custos_bronze": os.path.join(
                CAMINHOS["dados_bronze"], "custos_producao.csv"
            ),
            "vendas_silver": os.path.join(
                CAMINHOS["dados_silver"], "vendas_enriquecidas.csv"
            ),
            "custos_silver": os.path.join(
                CAMINHOS["dados_silver"], "custos_enriquecidos.csv"
            ),
            "diario_gold": os.path.join(CAMINHOS["dados_gold"], "diario_agregado.csv"),
            "mensal_gold": os.path.join(CAMINHOS["dados_gold"], "mensal_agregado.csv"),
            "ml_features": os.path.join(
                CAMINHOS["dados_gold"], "ml_features_completo_agregado.csv"
            ),
        }

        dados_status = {}
        dados_ok = 0
        dados_com_problemas = []

        for nome, caminho in arquivos_essenciais.items():
            if os.path.exists(caminho):
                try:
                    # Verificar se arquivo pode ser lido
                    df = pd.read_csv(caminho, nrows=5)  # Ler apenas 5 linhas para teste

                    # Verificar se não está vazio
                    if len(df) > 0:
                        dados_status[nome] = {
                            "existe": True,
                            "legivel": True,
                            "vazio": False,
                            "tamanho_mb": os.path.getsize(caminho) / (1024 * 1024),
                        }
                        dados_ok += 1
                    else:
                        dados_status[nome] = {
                            "existe": True,
                            "legivel": True,
                            "vazio": True,
                            "problema": "Arquivo vazio",
                        }
                        dados_com_problemas.append(f"{nome}: arquivo vazio")

                except Exception as e:
                    dados_status[nome] = {
                        "existe": True,
                        "legivel": False,
                        "problema": f"Erro ao ler: {str(e)}",
                    }
                    dados_com_problemas.append(f"{nome}: erro de leitura")
            else:
                dados_status[nome] = {
                    "existe": False,
                    "problema": "Arquivo não encontrado",
                }
                dados_com_problemas.append(f"{nome}: não encontrado")

        # Verificar dados de previsões (opcionais)
        arquivos_previsoes = list(
            Path(CAMINHOS["dados_gold"]).glob("previsoes_demanda_*.csv")
        )
        previsoes_disponiveis = len(arquivos_previsoes) > 0

        if previsoes_disponiveis:
            arquivo_previsao_mais_recente = max(
                arquivos_previsoes, key=os.path.getctime
            )
            dados_status["previsoes"] = {
                "existe": True,
                "arquivo_mais_recente": str(arquivo_previsao_mais_recente),
                "data_modificacao": datetime.fromtimestamp(
                    os.path.getctime(arquivo_previsao_mais_recente)
                ).isoformat(),
            }

        # Status geral dos dados
        arquivos_criticos = ["diario_gold", "mensal_gold", "ml_features"]
        dados_criticos_ok = all(
            dados_status.get(arquivo, {}).get("existe", False)
            and dados_status.get(arquivo, {}).get("legivel", False)
            and not dados_status.get(arquivo, {}).get("vazio", True)
            for arquivo in arquivos_criticos
        )

        self.dados_disponiveis = dados_status

        return {
            "status_ok": dados_criticos_ok,
            "arquivos_ok": dados_ok,
            "total_arquivos": len(arquivos_essenciais),
            "problemas": dados_com_problemas,
            "previsoes_disponiveis": previsoes_disponiveis,
            "detalhes": dados_status,
        }

    def _verificar_modelos(self) -> Dict[str, Any]:
        """Verifica disponibilidade de modelos treinados."""
        logger.debug("Verificando modelos disponíveis...")

        # Procurar modelos XGBoost
        modelos_xgboost = list(Path(CAMINHOS["modelos"]).glob("xgboost_demanda_*.pkl"))

        modelos_status = {}

        if modelos_xgboost:
            # Modelo mais recente
            modelo_mais_recente = max(modelos_xgboost, key=os.path.getctime)

            modelos_status["modelo_principal"] = {
                "existe": True,
                "caminho": str(modelo_mais_recente),
                "data_criacao": datetime.fromtimestamp(
                    os.path.getctime(modelo_mais_recente)
                ).isoformat(),
                "tamanho_mb": os.path.getsize(modelo_mais_recente) / (1024 * 1024),
            }

            # Verificar metadados de performance
            arquivos_performance = list(
                Path(CAMINHOS["modelos"]).glob("relatorio_performance_*.json")
            )
            if arquivos_performance:
                performance_mais_recente = max(
                    arquivos_performance, key=os.path.getctime
                )

                try:
                    with open(performance_mais_recente, "r", encoding="utf-8") as f:
                        metricas = json.load(f)

                    modelos_status["metricas_performance"] = {
                        "existe": True,
                        "caminho": str(performance_mais_recente),
                        "metricas": metricas.get("metricas_teste", {}),
                    }
                except Exception as e:
                    modelos_status["metricas_performance"] = {
                        "existe": True,
                        "erro": f"Erro ao ler métricas: {str(e)}",
                    }

        modelo_disponivel = len(modelos_xgboost) > 0
        self.modelos_disponiveis = modelos_status

        return {
            "status_ok": modelo_disponivel,
            "modelos_encontrados": len(modelos_xgboost),
            "modelo_principal_disponivel": modelo_disponivel,
            "detalhes": modelos_status,
        }

    def _verificar_dependencias(self) -> Dict[str, Any]:
        """Verifica se todas as dependências Python estão instaladas."""
        logger.debug("Verificando dependências Python...")

        dependencias_necessarias = [
            "streamlit",
            "pandas",
            "plotly",
            "numpy",
            "xgboost",
            "scikit-learn",
        ]

        dependencias_ok = []
        dependencias_faltando = []
        versoes = {}

        for dep in dependencias_necessarias:
            try:
                module = __import__(dep)
                dependencias_ok.append(dep)

                # Tentar obter versão
                if hasattr(module, "__version__"):
                    versoes[dep] = module.__version__
                elif hasattr(module, "version"):
                    versoes[dep] = module.version
                else:
                    versoes[dep] = "versão desconhecida"

            except ImportError:
                dependencias_faltando.append(dep)

        status_ok = len(dependencias_faltando) == 0

        return {
            "status_ok": status_ok,
            "dependencias_ok": dependencias_ok,
            "dependencias_faltando": dependencias_faltando,
            "versoes": versoes,
        }

    def _verificar_configuracoes(self) -> Dict[str, Any]:
        """Verifica se as configurações estão válidas."""
        logger.debug("Verificando configurações...")

        problemas_config = []

        # Verificar configurações do dashboard
        if not isinstance(self.config_dashboard.get("titulo"), str):
            problemas_config.append("Título do dashboard inválido")

        if not isinstance(self.config_dashboard.get("cores"), dict):
            problemas_config.append("Configuração de cores inválida")

        # Verificar se porta está disponível (se especificada)
        porta = self.config_dashboard.get("porta", 8501)
        if not isinstance(porta, int) or porta < 1024 or porta > 65535:
            problemas_config.append(f"Porta inválida: {porta}")

        status_ok = len(problemas_config) == 0

        return {
            "status_ok": status_ok,
            "problemas": problemas_config,
            "config_carregada": self.config_personalizada is not None,
        }

    def _gerar_recomendacoes(self, integridade: Dict[str, Any]) -> List[str]:
        """
        Gera recomendações baseadas no status de integridade.

        Args:
            integridade: Dicionário com status de integridade

        Returns:
            Lista de recomendações
        """
        recomendacoes = []

        # Recomendações para diretórios
        if not integridade["componentes"]["diretorios"]["status_ok"]:
            recomendacoes.append(
                "Execute o script de geração de dados para criar a estrutura necessária"
            )

        # Recomendações para dados
        dados_info = integridade["componentes"]["dados"]
        if not dados_info["status_ok"]:
            if dados_info["arquivos_ok"] == 0:
                recomendacoes.append("Execute o pipeline completo: python main.py")
            elif dados_info["arquivos_ok"] < dados_info["total_arquivos"] // 2:
                recomendacoes.append(
                    "Execute as etapas de processamento: python main.py --etapa bronze-silver"
                )
            else:
                recomendacoes.append(
                    "Execute a agregação final: python main.py --etapa silver-gold"
                )

        # Recomendações para modelos
        if not integridade["componentes"]["modelos"]["status_ok"]:
            recomendacoes.append("Treine o modelo: python main.py --etapa treinamento")

        # Recomendações para dependências
        if not integridade["componentes"]["dependencias"]["status_ok"]:
            deps_faltando = integridade["componentes"]["dependencias"][
                "dependencias_faltando"
            ]
            recomendacoes.append(
                f"Instale dependências faltando: pip install {' '.join(deps_faltando)}"
            )

        # Recomendações gerais
        if not dados_info.get("previsoes_disponiveis", False):
            recomendacoes.append(
                "Gere previsões futuras: python main.py --etapa previsao"
            )

        return recomendacoes

    def carregar_dados_automaticamente(self) -> Dict[str, Any]:
        """
        Carrega automaticamente todos os dados necessários para o dashboard.

        Returns:
            Dicionário com status do carregamento
        """
        logger.info("Iniciando carregamento automático de dados...")

        resultado = {"sucesso": True, "dados_carregados": {}, "erros": [], "avisos": []}

        try:
            # Carregar dados diários
            arquivo_diario = os.path.join(CAMINHOS["dados_gold"], "diario_agregado.csv")
            if os.path.exists(arquivo_diario):
                df_diario = pd.read_csv(arquivo_diario)
                resultado["dados_carregados"]["diario"] = {
                    "registros": len(df_diario),
                    "periodo": f"{df_diario['data'].min()} - {df_diario['data'].max()}",
                    "colunas": list(df_diario.columns),
                }
                logger.info(f"✅ Dados diários carregados: {len(df_diario)} registros")
            else:
                resultado["erros"].append("Dados diários não encontrados")

            # Carregar dados mensais
            arquivo_mensal = os.path.join(CAMINHOS["dados_gold"], "mensal_agregado.csv")
            if os.path.exists(arquivo_mensal):
                df_mensal = pd.read_csv(arquivo_mensal)
                resultado["dados_carregados"]["mensal"] = {
                    "registros": len(df_mensal),
                    "periodo": f"{df_mensal['data'].min()} - {df_mensal['data'].max()}",
                    "colunas": list(df_mensal.columns),
                }
                logger.info(f"✅ Dados mensais carregados: {len(df_mensal)} registros")
            else:
                resultado["erros"].append("Dados mensais não encontrados")

            # Carregar custos mensais
            arquivo_custos = os.path.join(
                CAMINHOS["dados_gold"], "custos_mensais_agregados.csv"
            )
            if os.path.exists(arquivo_custos):
                df_custos = pd.read_csv(arquivo_custos)
                resultado["dados_carregados"]["custos"] = {
                    "registros": len(df_custos),
                    "periodo": f"{df_custos['data'].min()} - {df_custos['data'].max()}",
                    "colunas": list(df_custos.columns),
                }
                logger.info(f"✅ Custos mensais carregados: {len(df_custos)} registros")
            else:
                resultado["avisos"].append("Custos mensais não encontrados")

            # Carregar previsões (se disponíveis)
            arquivos_previsoes = list(
                Path(CAMINHOS["dados_gold"]).glob("previsoes_demanda_*.csv")
            )
            if arquivos_previsoes:
                arquivo_previsao_mais_recente = max(
                    arquivos_previsoes, key=os.path.getctime
                )
                df_previsoes = pd.read_csv(arquivo_previsao_mais_recente)
                resultado["dados_carregados"]["previsoes"] = {
                    "registros": len(df_previsoes),
                    "arquivo": str(arquivo_previsao_mais_recente),
                    "colunas": list(df_previsoes.columns),
                }
                logger.info(f"✅ Previsões carregadas: {len(df_previsoes)} registros")
            else:
                resultado["avisos"].append("Previsões não encontradas")

            # Verificar se dados críticos foram carregados
            dados_criticos = ["diario", "mensal"]
            dados_criticos_carregados = all(
                dado in resultado["dados_carregados"] for dado in dados_criticos
            )

            if not dados_criticos_carregados:
                resultado["sucesso"] = False
                resultado["erros"].append("Dados críticos não puderam ser carregados")

        except Exception as e:
            logger.error(f"Erro durante carregamento automático: {str(e)}")
            resultado["sucesso"] = False
            resultado["erros"].append(f"Erro geral: {str(e)}")

        return resultado

    def inicializar_dashboard(self, porta: int = 8501, debug: bool = False) -> bool:
        """
        Inicializa o servidor Streamlit do dashboard.

        Args:
            porta: Porta para o servidor Streamlit
            debug: Se deve executar em modo debug

        Returns:
            True se inicialização foi bem-sucedida
        """
        logger.info(f"Inicializando dashboard na porta {porta}...")

        # Verificar se arquivo do dashboard existe
        arquivo_dashboard = os.path.join(CAMINHOS["app"], "dashboard_streamlit.py")
        if not os.path.exists(arquivo_dashboard):
            logger.error(f"Arquivo do dashboard não encontrado: {arquivo_dashboard}")
            return False

        # Preparar comando Streamlit
        comando = [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            arquivo_dashboard,
            "--server.port",
            str(porta),
            "--server.headless",
            "true" if not debug else "false",
            "--server.enableCORS",
            "false",
            "--server.enableXsrfProtection",
            "false",
        ]

        # Adicionar configurações específicas se disponíveis
        if self.config_dashboard.get("tema"):
            comando.extend(["--theme.base", self.config_dashboard["tema"]])

        try:
            logger.info(f"Executando comando: {' '.join(comando)}")

            if debug:
                # Em modo debug, executar em primeiro plano
                processo = subprocess.run(comando, check=True)
                return processo.returncode == 0
            else:
                # Em modo normal, executar em background
                processo = subprocess.Popen(
                    comando, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
                )

                logger.info(f"Dashboard iniciado com PID: {processo.pid}")
                logger.info(f"Acesse o dashboard em: http://localhost:{porta}")

                return True

        except subprocess.CalledProcessError as e:
            logger.error(f"Erro ao inicializar dashboard: {e}")
            return False
        except Exception as e:
            logger.error(f"Erro inesperado ao inicializar dashboard: {e}")
            return False

    def gerar_relatorio_integridade(self, salvar_arquivo: bool = True) -> str:
        """
        Gera relatório detalhado de integridade do sistema.

        Args:
            salvar_arquivo: Se deve salvar relatório em arquivo

        Returns:
            Relatório em formato texto
        """
        if not self.status_integridade:
            self.verificar_integridade_sistema()

        relatorio = []
        relatorio.append("=" * 80)
        relatorio.append(
            "RELATÓRIO DE INTEGRIDADE DO SISTEMA - DASHBOARD FÁBRICA DE BOLOS"
        )
        relatorio.append("=" * 80)
        relatorio.append(f"Data/Hora: {self.status_integridade['timestamp']}")
        relatorio.append(
            f"Status Geral: {'✅ OK' if self.status_integridade['sistema_ok'] else '❌ PROBLEMAS'}"
        )
        relatorio.append("")

        # Seção de componentes
        relatorio.append("📋 STATUS DOS COMPONENTES:")
        relatorio.append("-" * 50)

        for nome, info in self.status_integridade["componentes"].items():
            status_emoji = "✅" if info["status_ok"] else "❌"
            relatorio.append(
                f"{status_emoji} {nome.upper()}: {'OK' if info['status_ok'] else 'PROBLEMAS'}"
            )

            # Detalhes específicos por componente
            if nome == "dados":
                relatorio.append(
                    f"   - Arquivos OK: {info['arquivos_ok']}/{info['total_arquivos']}"
                )
                relatorio.append(
                    f"   - Previsões: {'Disponíveis' if info['previsoes_disponiveis'] else 'Não disponíveis'}"
                )
                if info["problemas"]:
                    relatorio.append(f"   - Problemas: {', '.join(info['problemas'])}")

            elif nome == "modelos":
                relatorio.append(
                    f"   - Modelos encontrados: {info['modelos_encontrados']}"
                )
                relatorio.append(
                    f"   - Modelo principal: {'Disponível' if info['modelo_principal_disponivel'] else 'Não disponível'}"
                )

            elif nome == "dependencias":
                relatorio.append(
                    f"   - Dependências OK: {len(info['dependencias_ok'])}"
                )
                if info["dependencias_faltando"]:
                    relatorio.append(
                        f"   - Faltando: {', '.join(info['dependencias_faltando'])}"
                    )

        relatorio.append("")

        # Seção de alertas
        if self.status_integridade["alertas"]:
            relatorio.append("⚠️ ALERTAS:")
            relatorio.append("-" * 20)
            for alerta in self.status_integridade["alertas"]:
                relatorio.append(f"   • {alerta}")
            relatorio.append("")

        # Seção de recomendações
        if self.status_integridade["recomendacoes"]:
            relatorio.append("💡 RECOMENDAÇÕES:")
            relatorio.append("-" * 25)
            for i, recomendacao in enumerate(
                self.status_integridade["recomendacoes"], 1
            ):
                relatorio.append(f"   {i}. {recomendacao}")
            relatorio.append("")

        relatorio.append("=" * 80)

        relatorio_texto = "\n".join(relatorio)

        # Salvar em arquivo se solicitado
        if salvar_arquivo:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nome_arquivo = f"relatorio_integridade_dashboard_{timestamp}.txt"
            caminho_arquivo = os.path.join(CAMINHOS["logs"], nome_arquivo)

            os.makedirs(CAMINHOS["logs"], exist_ok=True)

            with open(caminho_arquivo, "w", encoding="utf-8") as f:
                f.write(relatorio_texto)

            logger.info(f"Relatório de integridade salvo em: {caminho_arquivo}")

        return relatorio_texto

    def executar_inicializacao_completa(
        self, porta: int = 8501, debug: bool = False
    ) -> bool:
        """
        Executa inicialização completa do dashboard.

        Args:
            porta: Porta para o servidor Streamlit
            debug: Se deve executar em modo debug

        Returns:
            True se inicialização foi bem-sucedida
        """
        logger.info("=== INICIANDO INICIALIZAÇÃO COMPLETA DO DASHBOARD ===")

        # 1. Verificar integridade do sistema
        print("🔍 Verificando integridade do sistema...")
        integridade = self.verificar_integridade_sistema()

        if not integridade["sistema_ok"]:
            print("❌ Sistema com problemas críticos!")
            print("\n📋 RELATÓRIO DE INTEGRIDADE:")
            print(self.gerar_relatorio_integridade(salvar_arquivo=True))

            resposta = input("\nDeseja continuar mesmo assim? (s/N): ").lower().strip()
            if resposta not in ["s", "sim", "y", "yes"]:
                logger.info("Inicialização cancelada pelo usuário")
                return False
        else:
            print("✅ Sistema íntegro!")

        # 2. Carregar dados automaticamente
        print("\n📊 Carregando dados automaticamente...")
        resultado_carregamento = self.carregar_dados_automaticamente()

        if resultado_carregamento["sucesso"]:
            print("✅ Dados carregados com sucesso!")
            for tipo, info in resultado_carregamento["dados_carregados"].items():
                print(f"   - {tipo}: {info['registros']} registros")
        else:
            print("⚠️ Problemas no carregamento de dados:")
            for erro in resultado_carregamento["erros"]:
                print(f"   • {erro}")

        # 3. Inicializar dashboard
        print(f"\n🚀 Inicializando dashboard na porta {porta}...")

        sucesso_inicializacao = self.inicializar_dashboard(porta=porta, debug=debug)

        if sucesso_inicializacao:
            print("✅ Dashboard inicializado com sucesso!")
            print(f"🌐 Acesse em: http://localhost:{porta}")

            if not debug:
                print("\n💡 Dicas:")
                print("   - Use Ctrl+C para parar o dashboard")
                print("   - Verifique os logs em caso de problemas")
                print("   - Execute com --debug para mais informações")
        else:
            print("❌ Falha na inicialização do dashboard!")
            return False

        logger.info("=== INICIALIZAÇÃO COMPLETA FINALIZADA ===")
        return True


def criar_parser() -> argparse.ArgumentParser:
    """
    Cria parser de argumentos da linha de comando.

    Returns:
        Parser configurado
    """
    parser = argparse.ArgumentParser(
        description="Inicializador do Dashboard - POC Fábrica de Bolos ML",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python scripts/inicializar_dashboard.py                    # Inicialização padrão
  python scripts/inicializar_dashboard.py --verificar       # Apenas verificar integridade
  python scripts/inicializar_dashboard.py --config custom   # Usar configuração personalizada
  python scripts/inicializar_dashboard.py --porta 8502      # Especificar porta
  python scripts/inicializar_dashboard.py --debug           # Modo debug
        """,
    )

    parser.add_argument(
        "--verificar",
        action="store_true",
        help="Apenas verificar integridade do sistema (não inicializar dashboard)",
    )

    parser.add_argument(
        "--config",
        type=str,
        help="Caminho para arquivo de configuração personalizada (JSON)",
    )

    parser.add_argument(
        "--porta",
        type=int,
        default=8501,
        help="Porta para o servidor Streamlit (padrão: 8501)",
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Executar em modo debug (mais informações, execução em primeiro plano)",
    )

    parser.add_argument(
        "--relatorio", action="store_true", help="Gerar apenas relatório de integridade"
    )

    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Saída mais detalhada"
    )

    return parser


def main():
    """Função principal do script."""
    # Parser de argumentos
    parser = criar_parser()
    args = parser.parse_args()

    # Configurar nível de logging
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Criar inicializador
    inicializador = InicializadorDashboard(config_personalizada=args.config)

    try:
        if args.relatorio:
            # Apenas gerar relatório
            print("📋 Gerando relatório de integridade...")
            inicializador.verificar_integridade_sistema()
            relatorio = inicializador.gerar_relatorio_integridade(salvar_arquivo=True)
            print(relatorio)
            return 0

        elif args.verificar:
            # Apenas verificar integridade
            print("🔍 Verificando integridade do sistema...")
            integridade = inicializador.verificar_integridade_sistema()

            if integridade["sistema_ok"]:
                print("✅ Sistema íntegro e pronto para uso!")
            else:
                print("❌ Sistema com problemas:")
                for alerta in integridade["alertas"]:
                    print(f"   • {alerta}")

                print("\n💡 Recomendações:")
                for recomendacao in integridade["recomendacoes"]:
                    print(f"   • {recomendacao}")

            return 0 if integridade["sistema_ok"] else 1

        else:
            # Inicialização completa
            sucesso = inicializador.executar_inicializacao_completa(
                porta=args.porta, debug=args.debug
            )

            return 0 if sucesso else 1

    except KeyboardInterrupt:
        print("\n\n⚠️ Inicialização interrompida pelo usuário")
        return 130

    except Exception as e:
        logger.error(f"Erro durante inicialização: {str(e)}")
        print(f"\n❌ Erro durante inicialização: {str(e)}")
        return 1


if __name__ == "__main__":
    exit(main())
