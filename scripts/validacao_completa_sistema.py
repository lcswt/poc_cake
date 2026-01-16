#!/usr/bin/env python3
"""
Script de Validação Completa do Sistema - POC Fábrica de Bolos ML

Este script implementa a validação completa do sistema conforme task 14.1:
- Testar pipeline completo com dados sintéticos
- Validar todas as visualizações do dashboard
- Verificar performance e uso de memória

Requisitos atendidos: Todos

Uso:
    python scripts/validacao_completa_sistema.py                    # Validação completa
    python scripts/validacao_completa_sistema.py --pipeline-only   # Apenas pipeline
    python scripts/validacao_completa_sistema.py --dashboard-only  # Apenas dashboard
    python scripts/validacao_completa_sistema.py --performance     # Foco em performance
    python scripts/validacao_completa_sistema.py --relatorio       # Gerar relatório detalhado
"""

import argparse
import os
import sys
import json
import time
import psutil
import threading
import subprocess
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import pandas as pd
import numpy as np

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import CAMINHOS, DASHBOARD_CONFIG, LOGGING_CONFIG
from utils.logging_utils import configurar_logging_script
from main import PipelineExecutor
from scripts.inicializar_dashboard import InicializadorDashboard

# Configurar logging
logger = configurar_logging_script(__name__, console_output=True)


class MonitorPerformance:
    """
    Classe para monitoramento de performance e uso de recursos.
    """

    def __init__(self):
        """Inicializa o monitor de performance."""
        self.processo_atual = psutil.Process()
        self.metricas_iniciais = self._capturar_metricas_sistema()
        self.historico_metricas = []
        self.monitoramento_ativo = False
        self.thread_monitoramento = None

    def _capturar_metricas_sistema(self) -> Dict[str, Any]:
        """
        Captura métricas atuais do sistema.

        Returns:
            Dicionário com métricas do sistema
        """
        try:
            memoria_sistema = psutil.virtual_memory()
            cpu_percent = psutil.cpu_percent(interval=1)

            # Métricas do processo atual
            memoria_processo = self.processo_atual.memory_info()

            return {
                "timestamp": datetime.now().isoformat(),
                "cpu_percent": cpu_percent,
                "memoria_sistema": {
                    "total_gb": memoria_sistema.total / (1024**3),
                    "disponivel_gb": memoria_sistema.available / (1024**3),
                    "usado_percent": memoria_sistema.percent,
                },
                "memoria_processo": {
                    "rss_mb": memoria_processo.rss / (1024**2),
                    "vms_mb": memoria_processo.vms / (1024**2),
                },
                "disco": {
                    "uso_percent": psutil.disk_usage("/").percent,
                },
            }
        except Exception as e:
            logger.warning(f"Erro ao capturar métricas: {e}")
            return {"erro": str(e)}

    def iniciar_monitoramento(self, intervalo: float = 5.0):
        """
        Inicia monitoramento contínuo de performance.

        Args:
            intervalo: Intervalo entre capturas em segundos
        """
        if self.monitoramento_ativo:
            return

        self.monitoramento_ativo = True
        self.thread_monitoramento = threading.Thread(
            target=self._loop_monitoramento, args=(intervalo,), daemon=True
        )
        self.thread_monitoramento.start()
        logger.info(f"Monitoramento de performance iniciado (intervalo: {intervalo}s)")

    def parar_monitoramento(self):
        """Para o monitoramento contínuo."""
        self.monitoramento_ativo = False
        if self.thread_monitoramento:
            self.thread_monitoramento.join(timeout=10)
        logger.info("Monitoramento de performance parado")

    def _loop_monitoramento(self, intervalo: float):
        """Loop principal do monitoramento."""
        while self.monitoramento_ativo:
            metricas = self._capturar_metricas_sistema()
            self.historico_metricas.append(metricas)
            time.sleep(intervalo)

    def obter_resumo_performance(self) -> Dict[str, Any]:
        """
        Obtém resumo das métricas de performance coletadas.

        Returns:
            Dicionário com resumo de performance
        """
        if not self.historico_metricas:
            return {"erro": "Nenhuma métrica coletada"}

        # Extrair valores para análise
        cpu_values = [
            m.get("cpu_percent", 0)
            for m in self.historico_metricas
            if "cpu_percent" in m
        ]
        memoria_rss = [
            m.get("memoria_processo", {}).get("rss_mb", 0)
            for m in self.historico_metricas
        ]
        memoria_sistema = [
            m.get("memoria_sistema", {}).get("usado_percent", 0)
            for m in self.historico_metricas
        ]

        resumo = {
            "periodo_monitoramento": {
                "inicio": self.historico_metricas[0].get("timestamp"),
                "fim": self.historico_metricas[-1].get("timestamp"),
                "total_amostras": len(self.historico_metricas),
            },
            "cpu": {
                "media_percent": np.mean(cpu_values) if cpu_values else 0,
                "max_percent": np.max(cpu_values) if cpu_values else 0,
                "min_percent": np.min(cpu_values) if cpu_values else 0,
            },
            "memoria_processo": {
                "media_mb": np.mean(memoria_rss) if memoria_rss else 0,
                "max_mb": np.max(memoria_rss) if memoria_rss else 0,
                "min_mb": np.min(memoria_rss) if memoria_rss else 0,
            },
            "memoria_sistema": {
                "media_percent": np.mean(memoria_sistema) if memoria_sistema else 0,
                "max_percent": np.max(memoria_sistema) if memoria_sistema else 0,
            },
            "metricas_iniciais": self.metricas_iniciais,
            "metricas_finais": (
                self.historico_metricas[-1] if self.historico_metricas else {}
            ),
        }

        return resumo


class ValidadorSistemaCompleto:
    """
    Classe principal para validação completa do sistema.

    Responsável por:
    - Executar e validar pipeline completo
    - Testar funcionalidades do dashboard
    - Monitorar performance e uso de recursos
    - Gerar relatórios detalhados de validação
    """

    def __init__(self):
        """Inicializa o validador do sistema."""
        self.monitor_performance = MonitorPerformance()
        self.resultados_validacao = {
            "timestamp_inicio": datetime.now().isoformat(),
            "pipeline": {},
            "dashboard": {},
            "performance": {},
            "resumo_geral": {},
        }
        self.pipeline_executor = PipelineExecutor()
        self.inicializador_dashboard = InicializadorDashboard()

        logger.info("ValidadorSistemaCompleto inicializado")

    def validar_pipeline_completo(self) -> Dict[str, Any]:
        """
        Executa e valida o pipeline completo com dados sintéticos.

        Returns:
            Dicionário com resultados da validação do pipeline
        """
        logger.info("=== INICIANDO VALIDAÇÃO DO PIPELINE COMPLETO ===")

        resultado_pipeline = {
            "sucesso": True,
            "etapas_testadas": [],
            "etapas_falharam": [],
            "tempo_total": 0,
            "dados_gerados": {},
            "modelos_treinados": {},
            "previsoes_geradas": {},
            "validacoes_especificas": {},
        }

        inicio_pipeline = time.time()

        try:
            # 1. Limpar dados existentes para teste limpo
            logger.info("Limpando dados existentes para teste limpo...")
            self._limpar_dados_teste()

            # 2. Executar pipeline completo
            logger.info("Executando pipeline completo...")
            resultado_execucao = self.pipeline_executor.executar_pipeline_completo()

            # 3. Validar resultados de cada etapa
            for etapa, resultado_etapa in resultado_execucao[
                "resultados_por_etapa"
            ].items():
                if resultado_etapa["sucesso"]:
                    resultado_pipeline["etapas_testadas"].append(etapa)

                    # Validações específicas por etapa
                    validacao_etapa = self._validar_etapa_especifica(
                        etapa, resultado_etapa
                    )
                    resultado_pipeline["validacoes_especificas"][
                        etapa
                    ] = validacao_etapa

                    if not validacao_etapa["validacao_passou"]:
                        resultado_pipeline["sucesso"] = False
                        resultado_pipeline["etapas_falharam"].append(etapa)
                else:
                    resultado_pipeline["etapas_falharam"].append(etapa)
                    resultado_pipeline["sucesso"] = False

            # 4. Validar integridade dos dados finais
            validacao_dados = self._validar_integridade_dados_finais()
            resultado_pipeline["validacoes_especificas"][
                "integridade_dados"
            ] = validacao_dados

            # 5. Validar modelos gerados
            validacao_modelos = self._validar_modelos_gerados()
            resultado_pipeline["validacoes_especificas"]["modelos"] = validacao_modelos

            # 6. Validar previsões geradas
            validacao_previsoes = self._validar_previsoes_geradas()
            resultado_pipeline["validacoes_especificas"][
                "previsoes"
            ] = validacao_previsoes

            resultado_pipeline["tempo_total"] = time.time() - inicio_pipeline

        except Exception as e:
            logger.error(f"Erro durante validação do pipeline: {e}")
            resultado_pipeline["sucesso"] = False
            resultado_pipeline["erro"] = str(e)

        self.resultados_validacao["pipeline"] = resultado_pipeline
        logger.info("=== VALIDAÇÃO DO PIPELINE COMPLETA ===")

        return resultado_pipeline

    def _limpar_dados_teste(self):
        """Limpa dados existentes para garantir teste limpo."""
        diretorios_limpar = [
            CAMINHOS["dados_bronze"],
            CAMINHOS["dados_silver"],
            CAMINHOS["dados_gold"],
        ]

        for diretorio in diretorios_limpar:
            if os.path.exists(diretorio):
                for arquivo in os.listdir(diretorio):
                    if arquivo.endswith((".csv", ".json")):
                        caminho_arquivo = os.path.join(diretorio, arquivo)
                        try:
                            os.remove(caminho_arquivo)
                            logger.debug(f"Removido: {caminho_arquivo}")
                        except Exception as e:
                            logger.warning(f"Erro ao remover {caminho_arquivo}: {e}")

    def _validar_etapa_especifica(
        self, etapa: str, resultado_etapa: Dict
    ) -> Dict[str, Any]:
        """
        Valida resultados específicos de uma etapa do pipeline.

        Args:
            etapa: Nome da etapa
            resultado_etapa: Resultado da execução da etapa

        Returns:
            Dicionário com validação específica da etapa
        """
        validacao = {
            "validacao_passou": True,
            "verificacoes": [],
            "problemas": [],
        }

        try:
            if etapa == "geracao":
                # Validar geração de dados
                arquivos_esperados = ["vendas_diarias.csv", "custos_producao.csv"]
                for arquivo in arquivos_esperados:
                    caminho = os.path.join(CAMINHOS["dados_bronze"], arquivo)
                    if os.path.exists(caminho):
                        df = pd.read_csv(caminho)
                        if len(df) > 0:
                            validacao["verificacoes"].append(
                                f"✅ {arquivo}: {len(df)} registros"
                            )
                        else:
                            validacao["problemas"].append(
                                f"❌ {arquivo}: arquivo vazio"
                            )
                            validacao["validacao_passou"] = False
                    else:
                        validacao["problemas"].append(f"❌ {arquivo}: não encontrado")
                        validacao["validacao_passou"] = False

            elif etapa == "bronze-silver":
                # Validar processamento Bronze→Silver
                arquivos_esperados = [
                    "vendas_enriquecidas.csv",
                    "custos_enriquecidos.csv",
                ]
                for arquivo in arquivos_esperados:
                    caminho = os.path.join(CAMINHOS["dados_silver"], arquivo)
                    if os.path.exists(caminho):
                        df = pd.read_csv(caminho)
                        # Verificar se tem mais colunas que os dados bronze
                        validacao["verificacoes"].append(
                            f"✅ {arquivo}: {len(df)} registros, {len(df.columns)} colunas"
                        )
                    else:
                        validacao["problemas"].append(f"❌ {arquivo}: não encontrado")
                        validacao["validacao_passou"] = False

            elif etapa == "silver-gold":
                # Validar processamento Silver→Gold
                arquivos_esperados = [
                    "diario_agregado.csv",
                    "mensal_agregado.csv",
                    "ml_features_completo_agregado.csv",
                ]
                for arquivo in arquivos_esperados:
                    caminho = os.path.join(CAMINHOS["dados_gold"], arquivo)
                    if os.path.exists(caminho):
                        df = pd.read_csv(caminho)
                        validacao["verificacoes"].append(
                            f"✅ {arquivo}: {len(df)} registros"
                        )
                    else:
                        validacao["problemas"].append(f"❌ {arquivo}: não encontrado")
                        validacao["validacao_passou"] = False

            elif etapa == "treinamento":
                # Validar treinamento do modelo
                modelos_xgboost = list(
                    Path(CAMINHOS["modelos"]).glob("xgboost_demanda_*.pkl")
                )
                if modelos_xgboost:
                    validacao["verificacoes"].append(
                        f"✅ Modelo treinado: {len(modelos_xgboost)} arquivo(s)"
                    )

                    # Verificar métricas de performance
                    if "metricas" in resultado_etapa:
                        metricas = resultado_etapa["metricas"]
                        if "rmse" in metricas and "mae" in metricas:
                            validacao["verificacoes"].append(
                                f"✅ Métricas: RMSE={metricas['rmse']:.2f}, MAE={metricas['mae']:.2f}"
                            )
                        else:
                            validacao["problemas"].append(
                                "❌ Métricas de avaliação incompletas"
                            )
                            validacao["validacao_passou"] = False
                else:
                    validacao["problemas"].append(
                        "❌ Nenhum modelo treinado encontrado"
                    )
                    validacao["validacao_passou"] = False

            elif etapa == "previsao":
                # Validar geração de previsões
                arquivos_previsoes = list(
                    Path(CAMINHOS["dados_gold"]).glob("previsoes_demanda_*.csv")
                )
                if arquivos_previsoes:
                    arquivo_mais_recente = max(arquivos_previsoes, key=os.path.getctime)
                    df_previsoes = pd.read_csv(arquivo_mais_recente)

                    if len(df_previsoes) >= 12:  # Pelo menos 12 meses
                        validacao["verificacoes"].append(
                            f"✅ Previsões: {len(df_previsoes)} períodos"
                        )
                    else:
                        validacao["problemas"].append(
                            f"❌ Previsões insuficientes: {len(df_previsoes)} < 12"
                        )
                        validacao["validacao_passou"] = False
                else:
                    validacao["problemas"].append("❌ Nenhuma previsão encontrada")
                    validacao["validacao_passou"] = False

        except Exception as e:
            validacao["problemas"].append(f"❌ Erro na validação: {str(e)}")
            validacao["validacao_passou"] = False

        return validacao

    def _validar_integridade_dados_finais(self) -> Dict[str, Any]:
        """Valida integridade dos dados finais gerados."""
        validacao = {
            "validacao_passou": True,
            "verificacoes": [],
            "problemas": [],
        }

        try:
            # Verificar dados diários
            arquivo_diario = os.path.join(CAMINHOS["dados_gold"], "diario_agregado.csv")
            if os.path.exists(arquivo_diario):
                df_diario = pd.read_csv(arquivo_diario)

                # Verificar período de 5 anos
                df_diario["data"] = pd.to_datetime(df_diario["data"])
                periodo_dias = (df_diario["data"].max() - df_diario["data"].min()).days

                if periodo_dias >= 1800:  # Aproximadamente 5 anos
                    validacao["verificacoes"].append(
                        f"✅ Período de dados: {periodo_dias} dias (~5 anos)"
                    )
                else:
                    validacao["problemas"].append(
                        f"❌ Período insuficiente: {periodo_dias} dias"
                    )
                    validacao["validacao_passou"] = False

                # Verificar colunas essenciais
                colunas_essenciais = ["data", "demanda_total", "receita_total"]
                colunas_faltando = [
                    col for col in colunas_essenciais if col not in df_diario.columns
                ]

                if not colunas_faltando:
                    validacao["verificacoes"].append("✅ Colunas essenciais presentes")
                else:
                    validacao["problemas"].append(
                        f"❌ Colunas faltando: {colunas_faltando}"
                    )
                    validacao["validacao_passou"] = False

            else:
                validacao["problemas"].append("❌ Dados diários não encontrados")
                validacao["validacao_passou"] = False

        except Exception as e:
            validacao["problemas"].append(
                f"❌ Erro na validação de integridade: {str(e)}"
            )
            validacao["validacao_passou"] = False

        return validacao

    def _validar_modelos_gerados(self) -> Dict[str, Any]:
        """Valida modelos gerados pelo treinamento."""
        validacao = {
            "validacao_passou": True,
            "verificacoes": [],
            "problemas": [],
        }

        try:
            # Procurar modelos XGBoost
            modelos_xgboost = list(
                Path(CAMINHOS["modelos"]).glob("xgboost_demanda_*.pkl")
            )

            if modelos_xgboost:
                modelo_mais_recente = max(modelos_xgboost, key=os.path.getctime)
                tamanho_mb = os.path.getsize(modelo_mais_recente) / (1024**2)

                validacao["verificacoes"].append(
                    f"✅ Modelo encontrado: {modelo_mais_recente.name}"
                )
                validacao["verificacoes"].append(
                    f"✅ Tamanho do modelo: {tamanho_mb:.2f} MB"
                )

                # Verificar se modelo pode ser carregado
                try:
                    import pickle

                    with open(modelo_mais_recente, "rb") as f:
                        modelo = pickle.load(f)
                    validacao["verificacoes"].append("✅ Modelo pode ser carregado")
                except Exception as e:
                    validacao["problemas"].append(
                        f"❌ Erro ao carregar modelo: {str(e)}"
                    )
                    validacao["validacao_passou"] = False

            else:
                validacao["problemas"].append("❌ Nenhum modelo encontrado")
                validacao["validacao_passou"] = False

        except Exception as e:
            validacao["problemas"].append(f"❌ Erro na validação de modelos: {str(e)}")
            validacao["validacao_passou"] = False

        return validacao

    def _validar_previsoes_geradas(self) -> Dict[str, Any]:
        """Valida previsões geradas pelo modelo."""
        validacao = {
            "validacao_passou": True,
            "verificacoes": [],
            "problemas": [],
        }

        try:
            # Procurar arquivos de previsões
            arquivos_previsoes = list(
                Path(CAMINHOS["dados_gold"]).glob("previsoes_demanda_*.csv")
            )

            if arquivos_previsoes:
                arquivo_mais_recente = max(arquivos_previsoes, key=os.path.getctime)
                df_previsoes = pd.read_csv(arquivo_mais_recente)

                validacao["verificacoes"].append(
                    f"✅ Previsões encontradas: {len(df_previsoes)} registros"
                )

                # Verificar colunas essenciais
                colunas_essenciais = ["data", "demanda_prevista"]
                colunas_presentes = [
                    col for col in colunas_essenciais if col in df_previsoes.columns
                ]

                if len(colunas_presentes) == len(colunas_essenciais):
                    validacao["verificacoes"].append("✅ Colunas de previsão presentes")
                else:
                    validacao["problemas"].append(f"❌ Colunas faltando nas previsões")
                    validacao["validacao_passou"] = False

                # Verificar se previsões são positivas
                if "demanda_prevista" in df_previsoes.columns:
                    previsoes_negativas = (df_previsoes["demanda_prevista"] < 0).sum()
                    if previsoes_negativas == 0:
                        validacao["verificacoes"].append(
                            "✅ Todas as previsões são positivas"
                        )
                    else:
                        validacao["problemas"].append(
                            f"❌ {previsoes_negativas} previsões negativas encontradas"
                        )
                        validacao["validacao_passou"] = False

            else:
                validacao["problemas"].append("❌ Nenhuma previsão encontrada")
                validacao["validacao_passou"] = False

        except Exception as e:
            validacao["problemas"].append(
                f"❌ Erro na validação de previsões: {str(e)}"
            )
            validacao["validacao_passou"] = False

        return validacao

    def validar_dashboard_completo(self) -> Dict[str, Any]:
        """
        Valida todas as funcionalidades do dashboard.

        Returns:
            Dicionário com resultados da validação do dashboard
        """
        logger.info("=== INICIANDO VALIDAÇÃO DO DASHBOARD ===")

        resultado_dashboard = {
            "sucesso": True,
            "integridade_sistema": {},
            "carregamento_dados": {},
            "funcionalidades_testadas": [],
            "problemas_encontrados": [],
            "tempo_validacao": 0,
        }

        inicio_dashboard = time.time()

        try:
            # 1. Verificar integridade do sistema para dashboard
            logger.info("Verificando integridade do sistema...")
            integridade = self.inicializador_dashboard.verificar_integridade_sistema()
            resultado_dashboard["integridade_sistema"] = integridade

            if not integridade["sistema_ok"]:
                resultado_dashboard["sucesso"] = False
                resultado_dashboard["problemas_encontrados"].extend(
                    integridade["alertas"]
                )

            # 2. Testar carregamento automático de dados
            logger.info("Testando carregamento automático de dados...")
            carregamento = self.inicializador_dashboard.carregar_dados_automaticamente()
            resultado_dashboard["carregamento_dados"] = carregamento

            if not carregamento["sucesso"]:
                resultado_dashboard["sucesso"] = False
                resultado_dashboard["problemas_encontrados"].extend(
                    carregamento["erros"]
                )

            # 3. Validar estrutura do arquivo do dashboard
            logger.info("Validando estrutura do dashboard...")
            validacao_estrutura = self._validar_estrutura_dashboard()
            resultado_dashboard["estrutura_dashboard"] = validacao_estrutura

            if not validacao_estrutura["validacao_passou"]:
                resultado_dashboard["sucesso"] = False
                resultado_dashboard["problemas_encontrados"].extend(
                    validacao_estrutura["problemas"]
                )

            # 4. Testar importações do dashboard
            logger.info("Testando importações do dashboard...")
            validacao_imports = self._validar_imports_dashboard()
            resultado_dashboard["imports_dashboard"] = validacao_imports

            if not validacao_imports["validacao_passou"]:
                resultado_dashboard["sucesso"] = False
                resultado_dashboard["problemas_encontrados"].extend(
                    validacao_imports["problemas"]
                )

            resultado_dashboard["tempo_validacao"] = time.time() - inicio_dashboard

        except Exception as e:
            logger.error(f"Erro durante validação do dashboard: {e}")
            resultado_dashboard["sucesso"] = False
            resultado_dashboard["erro"] = str(e)

        self.resultados_validacao["dashboard"] = resultado_dashboard
        logger.info("=== VALIDAÇÃO DO DASHBOARD COMPLETA ===")

        return resultado_dashboard

    def _validar_estrutura_dashboard(self) -> Dict[str, Any]:
        """Valida estrutura do arquivo do dashboard."""
        validacao = {
            "validacao_passou": True,
            "verificacoes": [],
            "problemas": [],
        }

        try:
            arquivo_dashboard = os.path.join(CAMINHOS["app"], "dashboard_streamlit.py")

            if os.path.exists(arquivo_dashboard):
                validacao["verificacoes"].append("✅ Arquivo do dashboard encontrado")

                # Ler conteúdo do arquivo
                with open(arquivo_dashboard, "r", encoding="utf-8") as f:
                    conteudo = f.read()

                # Verificar elementos essenciais do Streamlit
                elementos_essenciais = [
                    "import streamlit",
                    "st.title",
                    "st.sidebar",
                    "plotly",
                ]

                for elemento in elementos_essenciais:
                    if elemento in conteudo:
                        validacao["verificacoes"].append(
                            f"✅ Elemento encontrado: {elemento}"
                        )
                    else:
                        validacao["problemas"].append(
                            f"❌ Elemento faltando: {elemento}"
                        )
                        validacao["validacao_passou"] = False

            else:
                validacao["problemas"].append("❌ Arquivo do dashboard não encontrado")
                validacao["validacao_passou"] = False

        except Exception as e:
            validacao["problemas"].append(
                f"❌ Erro na validação da estrutura: {str(e)}"
            )
            validacao["validacao_passou"] = False

        return validacao

    def _validar_imports_dashboard(self) -> Dict[str, Any]:
        """Testa se todas as importações do dashboard funcionam."""
        validacao = {
            "validacao_passou": True,
            "verificacoes": [],
            "problemas": [],
        }

        try:
            # Testar importações principais
            imports_testar = [
                ("streamlit", "st"),
                ("pandas", "pd"),
                ("plotly.express", "px"),
                ("plotly.graph_objects", "go"),
                ("numpy", "np"),
            ]

            for import_name, alias in imports_testar:
                try:
                    if alias:
                        exec(f"import {import_name} as {alias}")
                    else:
                        exec(f"import {import_name}")
                    validacao["verificacoes"].append(f"✅ Import OK: {import_name}")
                except ImportError as e:
                    validacao["problemas"].append(
                        f"❌ Import falhou: {import_name} - {str(e)}"
                    )
                    validacao["validacao_passou"] = False

        except Exception as e:
            validacao["problemas"].append(f"❌ Erro na validação de imports: {str(e)}")
            validacao["validacao_passou"] = False

        return validacao

    def validar_performance_memoria(self) -> Dict[str, Any]:
        """
        Valida performance e uso de memória do sistema.

        Returns:
            Dicionário com resultados da validação de performance
        """
        logger.info("=== INICIANDO VALIDAÇÃO DE PERFORMANCE E MEMÓRIA ===")

        resultado_performance = {
            "sucesso": True,
            "metricas_sistema": {},
            "benchmarks": {},
            "alertas_performance": [],
            "recomendacoes": [],
        }

        try:
            # 1. Capturar métricas iniciais
            metricas_iniciais = self.monitor_performance._capturar_metricas_sistema()
            resultado_performance["metricas_sistema"]["inicial"] = metricas_iniciais

            # 2. Executar benchmarks de operações críticas
            logger.info("Executando benchmarks de operações críticas...")
            benchmarks = self._executar_benchmarks()
            resultado_performance["benchmarks"] = benchmarks

            # 3. Capturar métricas finais
            metricas_finais = self.monitor_performance._capturar_metricas_sistema()
            resultado_performance["metricas_sistema"]["final"] = metricas_finais

            # 4. Analisar uso de recursos
            analise_recursos = self._analisar_uso_recursos(
                metricas_iniciais, metricas_finais
            )
            resultado_performance["analise_recursos"] = analise_recursos

            # 5. Gerar alertas e recomendações
            alertas, recomendacoes = self._gerar_alertas_performance(
                analise_recursos, benchmarks
            )
            resultado_performance["alertas_performance"] = alertas
            resultado_performance["recomendacoes"] = recomendacoes

            # Determinar sucesso geral
            if alertas:
                resultado_performance["sucesso"] = False

        except Exception as e:
            logger.error(f"Erro durante validação de performance: {e}")
            resultado_performance["sucesso"] = False
            resultado_performance["erro"] = str(e)

        self.resultados_validacao["performance"] = resultado_performance
        logger.info("=== VALIDAÇÃO DE PERFORMANCE COMPLETA ===")

        return resultado_performance

    def _executar_benchmarks(self) -> Dict[str, Any]:
        """Executa benchmarks de operações críticas."""
        benchmarks = {}

        try:
            # Benchmark 1: Carregamento de dados
            logger.info("Benchmark: Carregamento de dados...")
            inicio = time.time()

            arquivo_teste = os.path.join(CAMINHOS["dados_gold"], "diario_agregado.csv")
            if os.path.exists(arquivo_teste):
                df = pd.read_csv(arquivo_teste)
                tempo_carregamento = time.time() - inicio

                benchmarks["carregamento_dados"] = {
                    "tempo_segundos": tempo_carregamento,
                    "registros_carregados": len(df),
                    "velocidade_registros_por_segundo": (
                        len(df) / tempo_carregamento if tempo_carregamento > 0 else 0
                    ),
                }
            else:
                benchmarks["carregamento_dados"] = {
                    "erro": "Arquivo de teste não encontrado"
                }

            # Benchmark 2: Agregações de dados
            logger.info("Benchmark: Agregações de dados...")
            if "df" in locals():
                inicio = time.time()

                # Simular agregações típicas do dashboard
                if "data" in df.columns:
                    df["data"] = pd.to_datetime(df["data"])
                    agregacao_mensal = df.groupby(df["data"].dt.to_period("M")).sum()

                tempo_agregacao = time.time() - inicio

                benchmarks["agregacao_dados"] = {
                    "tempo_segundos": tempo_agregacao,
                    "registros_agregados": len(agregacao_mensal),
                }

            # Benchmark 3: Operações de memória
            logger.info("Benchmark: Operações de memória...")
            inicio = time.time()

            # Simular operações intensivas de memória
            dados_teste = np.random.rand(100000, 10)
            df_teste = pd.DataFrame(dados_teste)
            resultado_calculo = df_teste.sum().sum()

            tempo_memoria = time.time() - inicio

            benchmarks["operacoes_memoria"] = {
                "tempo_segundos": tempo_memoria,
                "dados_processados_mb": dados_teste.nbytes / (1024**2),
            }

        except Exception as e:
            benchmarks["erro"] = str(e)

        return benchmarks

    def _analisar_uso_recursos(
        self, metricas_iniciais: Dict, metricas_finais: Dict
    ) -> Dict[str, Any]:
        """Analisa uso de recursos entre métricas inicial e final."""
        analise = {
            "diferenca_memoria_mb": 0,
            "diferenca_cpu_percent": 0,
            "uso_memoria_aceitavel": True,
            "uso_cpu_aceitavel": True,
        }

        try:
            # Analisar diferença de memória
            memoria_inicial = metricas_iniciais.get("memoria_processo", {}).get(
                "rss_mb", 0
            )
            memoria_final = metricas_finais.get("memoria_processo", {}).get("rss_mb", 0)
            analise["diferenca_memoria_mb"] = memoria_final - memoria_inicial

            # Analisar CPU
            cpu_inicial = metricas_iniciais.get("cpu_percent", 0)
            cpu_final = metricas_finais.get("cpu_percent", 0)
            analise["diferenca_cpu_percent"] = cpu_final - cpu_inicial

            # Definir limites aceitáveis
            LIMITE_MEMORIA_MB = 500  # 500MB de diferença máxima
            LIMITE_CPU_PERCENT = 80  # 80% de CPU máximo

            analise["uso_memoria_aceitavel"] = (
                abs(analise["diferenca_memoria_mb"]) < LIMITE_MEMORIA_MB
            )
            analise["uso_cpu_aceitavel"] = cpu_final < LIMITE_CPU_PERCENT

            # Informações adicionais
            analise["memoria_sistema_final_percent"] = metricas_finais.get(
                "memoria_sistema", {}
            ).get("usado_percent", 0)
            analise["disco_uso_percent"] = metricas_finais.get("disco", {}).get(
                "uso_percent", 0
            )

        except Exception as e:
            analise["erro"] = str(e)

        return analise

    def _gerar_alertas_performance(
        self, analise_recursos: Dict, benchmarks: Dict
    ) -> Tuple[List[str], List[str]]:
        """Gera alertas e recomendações baseados na análise de performance."""
        alertas = []
        recomendacoes = []

        # Alertas de memória
        if not analise_recursos.get("uso_memoria_aceitavel", True):
            alertas.append(
                f"Uso excessivo de memória: {analise_recursos['diferenca_memoria_mb']:.1f} MB"
            )
            recomendacoes.append(
                "Considere otimizar o carregamento de dados em lotes menores"
            )

        # Alertas de CPU
        if not analise_recursos.get("uso_cpu_aceitavel", True):
            alertas.append("Uso elevado de CPU detectado")
            recomendacoes.append(
                "Considere otimizar algoritmos ou usar processamento paralelo"
            )

        # Alertas de benchmarks
        carregamento = benchmarks.get("carregamento_dados", {})
        if carregamento.get("tempo_segundos", 0) > 10:
            alertas.append(
                f"Carregamento de dados lento: {carregamento['tempo_segundos']:.1f}s"
            )
            recomendacoes.append("Considere usar formatos mais eficientes como Parquet")

        # Alertas de sistema
        memoria_sistema = analise_recursos.get("memoria_sistema_final_percent", 0)
        if memoria_sistema > 85:
            alertas.append(f"Uso elevado de memória do sistema: {memoria_sistema:.1f}%")
            recomendacoes.append(
                "Considere aumentar a RAM disponível ou otimizar o uso de memória"
            )

        disco_uso = analise_recursos.get("disco_uso_percent", 0)
        if disco_uso > 90:
            alertas.append(f"Uso elevado de disco: {disco_uso:.1f}%")
            recomendacoes.append(
                "Considere limpar arquivos temporários ou aumentar espaço em disco"
            )

        return alertas, recomendacoes

    def executar_validacao_completa(
        self,
        incluir_pipeline: bool = True,
        incluir_dashboard: bool = True,
        incluir_performance: bool = True,
        monitorar_continuamente: bool = True,
    ) -> Dict[str, Any]:
        """
        Executa validação completa do sistema.

        Args:
            incluir_pipeline: Se deve validar o pipeline
            incluir_dashboard: Se deve validar o dashboard
            incluir_performance: Se deve validar performance
            monitorar_continuamente: Se deve monitorar performance continuamente

        Returns:
            Dicionário com resultados completos da validação
        """
        logger.info("=== INICIANDO VALIDAÇÃO COMPLETA DO SISTEMA ===")

        inicio_validacao = time.time()

        # Iniciar monitoramento contínuo se solicitado
        if monitorar_continuamente and incluir_performance:
            self.monitor_performance.iniciar_monitoramento(intervalo=2.0)

        try:
            # 1. Validar pipeline se solicitado
            if incluir_pipeline:
                logger.info("Executando validação do pipeline...")
                self.validar_pipeline_completo()

            # 2. Validar dashboard se solicitado
            if incluir_dashboard:
                logger.info("Executando validação do dashboard...")
                self.validar_dashboard_completo()

            # 3. Validar performance se solicitado
            if incluir_performance:
                logger.info("Executando validação de performance...")
                self.validar_performance_memoria()

            # 4. Parar monitoramento contínuo
            if monitorar_continuamente and incluir_performance:
                self.monitor_performance.parar_monitoramento()

                # Adicionar resumo do monitoramento contínuo
                resumo_monitoramento = (
                    self.monitor_performance.obter_resumo_performance()
                )
                self.resultados_validacao["performance"][
                    "monitoramento_continuo"
                ] = resumo_monitoramento

            # 5. Gerar resumo geral
            tempo_total = time.time() - inicio_validacao
            resumo_geral = self._gerar_resumo_geral(tempo_total)
            self.resultados_validacao["resumo_geral"] = resumo_geral
            self.resultados_validacao["timestamp_fim"] = datetime.now().isoformat()

        except Exception as e:
            logger.error(f"Erro durante validação completa: {e}")
            self.resultados_validacao["erro_geral"] = str(e)

        logger.info("=== VALIDAÇÃO COMPLETA DO SISTEMA FINALIZADA ===")

        return self.resultados_validacao

    def _gerar_resumo_geral(self, tempo_total: float) -> Dict[str, Any]:
        """Gera resumo geral da validação."""
        resumo = {
            "tempo_total_segundos": tempo_total,
            "validacoes_executadas": [],
            "sucessos": [],
            "falhas": [],
            "status_geral": "SUCESSO",
            "pontuacao_geral": 0,
        }

        # Analisar resultados de cada componente
        componentes = ["pipeline", "dashboard", "performance"]

        for componente in componentes:
            if componente in self.resultados_validacao:
                resultado = self.resultados_validacao[componente]
                resumo["validacoes_executadas"].append(componente)

                if resultado.get("sucesso", False):
                    resumo["sucessos"].append(componente)
                else:
                    resumo["falhas"].append(componente)

        # Calcular pontuação geral (0-100)
        total_validacoes = len(resumo["validacoes_executadas"])
        sucessos = len(resumo["sucessos"])

        if total_validacoes > 0:
            resumo["pontuacao_geral"] = (sucessos / total_validacoes) * 100

        # Determinar status geral
        if resumo["pontuacao_geral"] == 100:
            resumo["status_geral"] = "SUCESSO_COMPLETO"
        elif resumo["pontuacao_geral"] >= 80:
            resumo["status_geral"] = "SUCESSO_PARCIAL"
        elif resumo["pontuacao_geral"] >= 50:
            resumo["status_geral"] = "PROBLEMAS_MENORES"
        else:
            resumo["status_geral"] = "FALHA_CRITICA"

        return resumo

    def gerar_relatorio_detalhado(self, salvar_arquivo: bool = True) -> str:
        """
        Gera relatório detalhado da validação completa.

        Args:
            salvar_arquivo: Se deve salvar relatório em arquivo

        Returns:
            Relatório em formato texto
        """
        relatorio = []
        relatorio.append("=" * 100)
        relatorio.append(
            "RELATÓRIO DE VALIDAÇÃO COMPLETA DO SISTEMA - POC FÁBRICA DE BOLOS ML"
        )
        relatorio.append("=" * 100)

        # Cabeçalho
        relatorio.append(
            f"Data/Hora Início: {self.resultados_validacao.get('timestamp_inicio', 'N/A')}"
        )
        relatorio.append(
            f"Data/Hora Fim: {self.resultados_validacao.get('timestamp_fim', 'N/A')}"
        )

        resumo = self.resultados_validacao.get("resumo_geral", {})
        relatorio.append(
            f"Tempo Total: {resumo.get('tempo_total_segundos', 0):.1f} segundos"
        )
        relatorio.append(f"Status Geral: {resumo.get('status_geral', 'DESCONHECIDO')}")
        relatorio.append(f"Pontuação: {resumo.get('pontuacao_geral', 0):.1f}/100")
        relatorio.append("")

        # Seção Pipeline
        if "pipeline" in self.resultados_validacao:
            pipeline = self.resultados_validacao["pipeline"]
            relatorio.append("🔄 VALIDAÇÃO DO PIPELINE")
            relatorio.append("-" * 50)
            relatorio.append(
                f"Status: {'✅ SUCESSO' if pipeline.get('sucesso') else '❌ FALHA'}"
            )
            relatorio.append(
                f"Tempo de Execução: {pipeline.get('tempo_total', 0):.1f}s"
            )
            relatorio.append(
                f"Etapas Testadas: {len(pipeline.get('etapas_testadas', []))}"
            )
            relatorio.append(
                f"Etapas com Falha: {len(pipeline.get('etapas_falharam', []))}"
            )

            if pipeline.get("etapas_falharam"):
                relatorio.append(f"Falhas: {', '.join(pipeline['etapas_falharam'])}")

            relatorio.append("")

        # Seção Dashboard
        if "dashboard" in self.resultados_validacao:
            dashboard = self.resultados_validacao["dashboard"]
            relatorio.append("📊 VALIDAÇÃO DO DASHBOARD")
            relatorio.append("-" * 50)
            relatorio.append(
                f"Status: {'✅ SUCESSO' if dashboard.get('sucesso') else '❌ FALHA'}"
            )
            relatorio.append(
                f"Tempo de Validação: {dashboard.get('tempo_validacao', 0):.1f}s"
            )

            if dashboard.get("problemas_encontrados"):
                relatorio.append("Problemas Encontrados:")
                for problema in dashboard["problemas_encontrados"]:
                    relatorio.append(f"  • {problema}")

            relatorio.append("")

        # Seção Performance
        if "performance" in self.resultados_validacao:
            performance = self.resultados_validacao["performance"]
            relatorio.append("⚡ VALIDAÇÃO DE PERFORMANCE")
            relatorio.append("-" * 50)
            relatorio.append(
                f"Status: {'✅ SUCESSO' if performance.get('sucesso') else '❌ FALHA'}"
            )

            # Benchmarks
            benchmarks = performance.get("benchmarks", {})
            if benchmarks:
                relatorio.append("\nBenchmarks:")
                for nome, resultado in benchmarks.items():
                    if isinstance(resultado, dict) and "tempo_segundos" in resultado:
                        relatorio.append(
                            f"  • {nome}: {resultado['tempo_segundos']:.3f}s"
                        )

            # Alertas de performance
            alertas = performance.get("alertas_performance", [])
            if alertas:
                relatorio.append("\nAlertas de Performance:")
                for alerta in alertas:
                    relatorio.append(f"  ⚠️ {alerta}")

            # Recomendações
            recomendacoes = performance.get("recomendacoes", [])
            if recomendacoes:
                relatorio.append("\nRecomendações:")
                for recomendacao in recomendacoes:
                    relatorio.append(f"  💡 {recomendacao}")

            relatorio.append("")

        # Resumo Final
        relatorio.append("📋 RESUMO FINAL")
        relatorio.append("-" * 30)
        relatorio.append(
            f"Validações Executadas: {', '.join(resumo.get('validacoes_executadas', []))}"
        )
        relatorio.append(f"Sucessos: {', '.join(resumo.get('sucessos', []))}")

        if resumo.get("falhas"):
            relatorio.append(f"Falhas: {', '.join(resumo['falhas'])}")

        relatorio.append("")
        relatorio.append("=" * 100)

        relatorio_texto = "\n".join(relatorio)

        # Salvar em arquivo se solicitado
        if salvar_arquivo:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nome_arquivo = f"relatorio_validacao_completa_{timestamp}.txt"
            caminho_arquivo = os.path.join(CAMINHOS["logs"], nome_arquivo)

            os.makedirs(CAMINHOS["logs"], exist_ok=True)

            with open(caminho_arquivo, "w", encoding="utf-8") as f:
                f.write(relatorio_texto)

            # Também salvar resultados em JSON
            nome_json = f"resultados_validacao_completa_{timestamp}.json"
            caminho_json = os.path.join(CAMINHOS["logs"], nome_json)

            with open(caminho_json, "w", encoding="utf-8") as f:
                json.dump(
                    self.resultados_validacao,
                    f,
                    indent=2,
                    ensure_ascii=False,
                    default=str,
                )

            logger.info(f"Relatório salvo em: {caminho_arquivo}")
            logger.info(f"Resultados JSON salvos em: {caminho_json}")

        return relatorio_texto


def criar_parser() -> argparse.ArgumentParser:
    """
    Cria parser de argumentos da linha de comando.

    Returns:
        Parser configurado
    """
    parser = argparse.ArgumentParser(
        description="Validação Completa do Sistema - POC Fábrica de Bolos ML",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python scripts/validacao_completa_sistema.py                    # Validação completa
  python scripts/validacao_completa_sistema.py --pipeline-only   # Apenas pipeline
  python scripts/validacao_completa_sistema.py --dashboard-only  # Apenas dashboard
  python scripts/validacao_completa_sistema.py --performance     # Foco em performance
  python scripts/validacao_completa_sistema.py --relatorio       # Gerar relatório detalhado
        """,
    )

    parser.add_argument(
        "--pipeline-only",
        action="store_true",
        help="Executar apenas validação do pipeline",
    )

    parser.add_argument(
        "--dashboard-only",
        action="store_true",
        help="Executar apenas validação do dashboard",
    )

    parser.add_argument(
        "--performance",
        action="store_true",
        help="Focar na validação de performance e memória",
    )

    parser.add_argument(
        "--relatorio",
        action="store_true",
        help="Gerar apenas relatório detalhado (requer execução prévia)",
    )

    parser.add_argument(
        "--sem-monitoramento",
        action="store_true",
        help="Não executar monitoramento contínuo de performance",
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

    # Criar validador
    validador = ValidadorSistemaCompleto()

    try:
        if args.relatorio:
            # Apenas gerar relatório (assumindo que já existe dados)
            print("📋 Gerando relatório de validação...")
            relatorio = validador.gerar_relatorio_detalhado(salvar_arquivo=True)
            print(relatorio)
            return 0

        # Determinar quais validações executar
        incluir_pipeline = not args.dashboard_only
        incluir_dashboard = not args.pipeline_only
        incluir_performance = args.performance or (
            not args.pipeline_only and not args.dashboard_only
        )
        monitorar_continuamente = not args.sem_monitoramento

        if args.pipeline_only:
            incluir_dashboard = False
            incluir_performance = False
        elif args.dashboard_only:
            incluir_pipeline = False
            incluir_performance = False

        print("🚀 Iniciando validação completa do sistema...")
        print(f"   Pipeline: {'✅' if incluir_pipeline else '⏭️'}")
        print(f"   Dashboard: {'✅' if incluir_dashboard else '⏭️'}")
        print(f"   Performance: {'✅' if incluir_performance else '⏭️'}")
        print()

        # Executar validação completa
        resultados = validador.executar_validacao_completa(
            incluir_pipeline=incluir_pipeline,
            incluir_dashboard=incluir_dashboard,
            incluir_performance=incluir_performance,
            monitorar_continuamente=monitorar_continuamente,
        )

        # Gerar e exibir relatório
        print("\n" + "=" * 80)
        print("GERANDO RELATÓRIO FINAL...")
        print("=" * 80)

        relatorio = validador.gerar_relatorio_detalhado(salvar_arquivo=True)
        print(relatorio)

        # Determinar código de saída
        resumo = resultados.get("resumo_geral", {})
        status = resumo.get("status_geral", "FALHA_CRITICA")

        if status in ["SUCESSO_COMPLETO", "SUCESSO_PARCIAL"]:
            return 0
        else:
            return 1

    except KeyboardInterrupt:
        print("\n\n⚠️ Validação interrompida pelo usuário")
        return 130

    except Exception as e:
        logger.error(f"Erro durante validação: {str(e)}")
        print(f"\n❌ Erro durante validação: {str(e)}")
        return 1


if __name__ == "__main__":
    exit(main())
