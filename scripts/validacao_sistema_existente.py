#!/usr/bin/env python3
"""
Script de Validação do Sistema com Dados Existentes - POC Fábrica de Bolos ML

Este script valida o sistema usando dados já existentes, sem regenerar dados.
Implementa a task 14.1 de forma não-destrutiva.

Uso:
    python scripts/validacao_sistema_existente.py
"""

import os
import sys
import json
import time
import psutil
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import pandas as pd
import numpy as np

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import CAMINHOS, DASHBOARD_CONFIG
from utils.logging_utils import configurar_logging_script
from scripts.inicializar_dashboard import InicializadorDashboard

# Configurar logging
logger = configurar_logging_script(__name__, console_output=True)


class ValidadorSistemaExistente:
    """
    Classe para validação do sistema usando dados existentes.
    """

    def __init__(self):
        """Inicializa o validador."""
        self.resultados = {
            "timestamp_inicio": datetime.now().isoformat(),
            "validacoes": {},
            "resumo": {},
        }
        self.inicializador_dashboard = InicializadorDashboard()
        logger.info("ValidadorSistemaExistente inicializado")

    def validar_dados_existentes(self) -> Dict[str, Any]:
        """
        Valida dados existentes no sistema.

        Returns:
            Dicionário com resultados da validação
        """
        logger.info("=== VALIDANDO DADOS EXISTENTES ===")

        validacao = {
            "sucesso": True,
            "dados_bronze": {},
            "dados_silver": {},
            "dados_gold": {},
            "modelos": {},
            "problemas": [],
        }

        try:
            # Validar dados Bronze
            validacao["dados_bronze"] = self._validar_camada_bronze()

            # Validar dados Silver
            validacao["dados_silver"] = self._validar_camada_silver()

            # Validar dados Gold
            validacao["dados_gold"] = self._validar_camada_gold()

            # Validar modelos
            validacao["modelos"] = self._validar_modelos_existentes()

            # Determinar sucesso geral
            camadas_criticas = ["dados_gold"]
            for camada in camadas_criticas:
                if not validacao[camada].get("status_ok", False):
                    validacao["sucesso"] = False
                    validacao["problemas"].append(f"Problemas na camada: {camada}")

        except Exception as e:
            logger.error(f"Erro na validação de dados: {e}")
            validacao["sucesso"] = False
            validacao["erro"] = str(e)

        self.resultados["validacoes"]["dados_existentes"] = validacao
        return validacao

    def _validar_camada_bronze(self) -> Dict[str, Any]:
        """Valida dados da camada Bronze."""
        validacao = {
            "status_ok": True,
            "arquivos_encontrados": [],
            "arquivos_faltando": [],
            "detalhes": {},
        }

        arquivos_bronze = ["vendas_diarias.csv", "custos_producao.csv"]

        for arquivo in arquivos_bronze:
            caminho = os.path.join(CAMINHOS["dados_bronze"], arquivo)

            if os.path.exists(caminho):
                try:
                    df = pd.read_csv(caminho)
                    validacao["arquivos_encontrados"].append(arquivo)
                    validacao["detalhes"][arquivo] = {
                        "registros": len(df),
                        "colunas": len(df.columns),
                        "tamanho_mb": os.path.getsize(caminho) / (1024**2),
                    }
                except Exception as e:
                    validacao["arquivos_faltando"].append(f"{arquivo} (erro: {e})")
                    validacao["status_ok"] = False
            else:
                validacao["arquivos_faltando"].append(arquivo)
                validacao["status_ok"] = False

        return validacao

    def _validar_camada_silver(self) -> Dict[str, Any]:
        """Valida dados da camada Silver."""
        validacao = {
            "status_ok": True,
            "arquivos_encontrados": [],
            "arquivos_faltando": [],
            "detalhes": {},
        }

        arquivos_silver = ["vendas_enriquecidas.csv", "custos_enriquecidos.csv"]

        for arquivo in arquivos_silver:
            caminho = os.path.join(CAMINHOS["dados_silver"], arquivo)

            if os.path.exists(caminho):
                try:
                    df = pd.read_csv(caminho)
                    validacao["arquivos_encontrados"].append(arquivo)
                    validacao["detalhes"][arquivo] = {
                        "registros": len(df),
                        "colunas": len(df.columns),
                        "tamanho_mb": os.path.getsize(caminho) / (1024**2),
                    }
                except Exception as e:
                    validacao["arquivos_faltando"].append(f"{arquivo} (erro: {e})")
                    validacao["status_ok"] = False
            else:
                validacao["arquivos_faltando"].append(arquivo)
                validacao["status_ok"] = False

        return validacao

    def _validar_camada_gold(self) -> Dict[str, Any]:
        """Valida dados da camada Gold."""
        validacao = {
            "status_ok": True,
            "arquivos_encontrados": [],
            "arquivos_faltando": [],
            "detalhes": {},
        }

        # Arquivos essenciais da camada Gold
        arquivos_gold = [
            "diario_agregado.csv",
            "mensal_agregado.csv",
            "ml_features_completo_agregado.csv",
            "custos_mensais_agregados.csv",
        ]

        for arquivo in arquivos_gold:
            caminho = os.path.join(CAMINHOS["dados_gold"], arquivo)

            if os.path.exists(caminho):
                try:
                    df = pd.read_csv(caminho)
                    validacao["arquivos_encontrados"].append(arquivo)
                    validacao["detalhes"][arquivo] = {
                        "registros": len(df),
                        "colunas": len(df.columns),
                        "tamanho_mb": os.path.getsize(caminho) / (1024**2),
                    }

                    # Validações específicas
                    if arquivo == "diario_agregado.csv" and "data" in df.columns:
                        df["data"] = pd.to_datetime(df["data"])
                        periodo_dias = (df["data"].max() - df["data"].min()).days
                        validacao["detalhes"][arquivo]["periodo_dias"] = periodo_dias

                except Exception as e:
                    validacao["arquivos_faltando"].append(f"{arquivo} (erro: {e})")
                    validacao["status_ok"] = False
            else:
                validacao["arquivos_faltando"].append(arquivo)

        # Verificar previsões (opcionais)
        arquivos_previsoes = list(
            Path(CAMINHOS["dados_gold"]).glob("previsoes_demanda_*.csv")
        )
        if arquivos_previsoes:
            arquivo_mais_recente = max(arquivos_previsoes, key=os.path.getctime)
            try:
                df_previsoes = pd.read_csv(arquivo_mais_recente)
                validacao["detalhes"]["previsoes"] = {
                    "arquivo": arquivo_mais_recente.name,
                    "registros": len(df_previsoes),
                    "data_criacao": datetime.fromtimestamp(
                        os.path.getctime(arquivo_mais_recente)
                    ).isoformat(),
                }
            except Exception as e:
                validacao["detalhes"]["previsoes"] = {"erro": str(e)}

        # Determinar se dados críticos estão presentes
        arquivos_criticos = ["diario_agregado.csv", "mensal_agregado.csv"]
        criticos_presentes = all(
            arquivo in validacao["arquivos_encontrados"]
            for arquivo in arquivos_criticos
        )

        if not criticos_presentes:
            validacao["status_ok"] = False

        return validacao

    def _validar_modelos_existentes(self) -> Dict[str, Any]:
        """Valida modelos existentes."""
        validacao = {
            "status_ok": False,
            "modelos_encontrados": [],
            "detalhes": {},
        }

        # Procurar modelos XGBoost
        modelos_xgboost = list(Path(CAMINHOS["modelos"]).glob("xgboost_demanda_*.pkl"))

        if modelos_xgboost:
            validacao["status_ok"] = True

            for modelo in modelos_xgboost:
                nome_modelo = modelo.name
                validacao["modelos_encontrados"].append(nome_modelo)
                validacao["detalhes"][nome_modelo] = {
                    "tamanho_mb": os.path.getsize(modelo) / (1024**2),
                    "data_criacao": datetime.fromtimestamp(
                        os.path.getctime(modelo)
                    ).isoformat(),
                }

            # Verificar relatórios de performance
            relatorios_performance = list(
                Path(CAMINHOS["modelos"]).glob("relatorio_performance_*.json")
            )
            if relatorios_performance:
                relatorio_mais_recente = max(
                    relatorios_performance, key=os.path.getctime
                )
                try:
                    with open(relatorio_mais_recente, "r", encoding="utf-8") as f:
                        metricas = json.load(f)
                    validacao["detalhes"]["performance"] = {
                        "arquivo": relatorio_mais_recente.name,
                        "metricas": metricas.get("metricas_teste", {}),
                    }
                except Exception as e:
                    validacao["detalhes"]["performance"] = {"erro": str(e)}

        return validacao

    def validar_dashboard_funcional(self) -> Dict[str, Any]:
        """
        Valida funcionalidades do dashboard.

        Returns:
            Dicionário com resultados da validação
        """
        logger.info("=== VALIDANDO DASHBOARD FUNCIONAL ===")

        validacao = {
            "sucesso": True,
            "integridade_sistema": {},
            "carregamento_dados": {},
            "estrutura_arquivo": {},
            "imports_dashboard": {},
            "problemas": [],
        }

        try:
            # 1. Verificar integridade do sistema
            logger.info("Verificando integridade do sistema...")
            integridade = self.inicializador_dashboard.verificar_integridade_sistema()
            validacao["integridade_sistema"] = integridade

            # 2. Testar carregamento de dados
            logger.info("Testando carregamento de dados...")
            carregamento = self.inicializador_dashboard.carregar_dados_automaticamente()
            validacao["carregamento_dados"] = carregamento

            if not carregamento["sucesso"]:
                validacao["sucesso"] = False
                validacao["problemas"].extend(carregamento["erros"])

            # 3. Validar estrutura do arquivo do dashboard
            logger.info("Validando estrutura do dashboard...")
            estrutura = self._validar_estrutura_dashboard()
            validacao["estrutura_arquivo"] = estrutura

            if not estrutura["validacao_passou"]:
                validacao["sucesso"] = False
                validacao["problemas"].extend(estrutura["problemas"])

            # 4. Testar imports
            logger.info("Testando imports do dashboard...")
            imports = self._validar_imports_dashboard()
            validacao["imports_dashboard"] = imports

            if not imports["validacao_passou"]:
                validacao["sucesso"] = False
                validacao["problemas"].extend(imports["problemas"])

        except Exception as e:
            logger.error(f"Erro na validação do dashboard: {e}")
            validacao["sucesso"] = False
            validacao["erro"] = str(e)

        self.resultados["validacoes"]["dashboard"] = validacao
        return validacao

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

    def validar_performance_sistema(self) -> Dict[str, Any]:
        """
        Valida performance do sistema.

        Returns:
            Dicionário com resultados da validação
        """
        logger.info("=== VALIDANDO PERFORMANCE DO SISTEMA ===")

        validacao = {
            "sucesso": True,
            "metricas_sistema": {},
            "benchmarks": {},
            "alertas": [],
            "recomendacoes": [],
        }

        try:
            # Capturar métricas do sistema
            metricas = self._capturar_metricas_sistema()
            validacao["metricas_sistema"] = metricas

            # Executar benchmarks básicos
            benchmarks = self._executar_benchmarks_basicos()
            validacao["benchmarks"] = benchmarks

            # Analisar performance
            alertas, recomendacoes = self._analisar_performance(metricas, benchmarks)
            validacao["alertas"] = alertas
            validacao["recomendacoes"] = recomendacoes

            if alertas:
                validacao["sucesso"] = False

        except Exception as e:
            logger.error(f"Erro na validação de performance: {e}")
            validacao["sucesso"] = False
            validacao["erro"] = str(e)

        self.resultados["validacoes"]["performance"] = validacao
        return validacao

    def _capturar_metricas_sistema(self) -> Dict[str, Any]:
        """Captura métricas atuais do sistema."""
        try:
            processo_atual = psutil.Process()
            memoria_sistema = psutil.virtual_memory()

            return {
                "timestamp": datetime.now().isoformat(),
                "cpu_percent": psutil.cpu_percent(interval=1),
                "memoria_sistema": {
                    "total_gb": memoria_sistema.total / (1024**3),
                    "disponivel_gb": memoria_sistema.available / (1024**3),
                    "usado_percent": memoria_sistema.percent,
                },
                "memoria_processo": {
                    "rss_mb": processo_atual.memory_info().rss / (1024**2),
                    "vms_mb": processo_atual.memory_info().vms / (1024**2),
                },
                "disco": {
                    "uso_percent": (
                        psutil.disk_usage("/").percent
                        if os.name != "nt"
                        else psutil.disk_usage("C:").percent
                    ),
                },
            }
        except Exception as e:
            return {"erro": str(e)}

    def _executar_benchmarks_basicos(self) -> Dict[str, Any]:
        """Executa benchmarks básicos de performance."""
        benchmarks = {}

        try:
            # Benchmark 1: Carregamento de dados
            arquivo_teste = os.path.join(CAMINHOS["dados_gold"], "diario_agregado.csv")
            if os.path.exists(arquivo_teste):
                inicio = time.time()
                df = pd.read_csv(arquivo_teste)
                tempo_carregamento = time.time() - inicio

                benchmarks["carregamento_dados"] = {
                    "tempo_segundos": tempo_carregamento,
                    "registros": len(df),
                    "velocidade_registros_por_segundo": (
                        len(df) / tempo_carregamento if tempo_carregamento > 0 else 0
                    ),
                }

            # Benchmark 2: Operações de memória
            inicio = time.time()
            dados_teste = np.random.rand(50000, 5)
            df_teste = pd.DataFrame(dados_teste)
            resultado = df_teste.sum().sum()
            tempo_memoria = time.time() - inicio

            benchmarks["operacoes_memoria"] = {
                "tempo_segundos": tempo_memoria,
                "dados_processados_mb": dados_teste.nbytes / (1024**2),
            }

        except Exception as e:
            benchmarks["erro"] = str(e)

        return benchmarks

    def _analisar_performance(self, metricas: Dict, benchmarks: Dict) -> tuple:
        """Analisa performance e gera alertas/recomendações."""
        alertas = []
        recomendacoes = []

        # Analisar uso de memória
        memoria_sistema = metricas.get("memoria_sistema", {}).get("usado_percent", 0)
        if memoria_sistema > 85:
            alertas.append(f"Uso elevado de memória do sistema: {memoria_sistema:.1f}%")
            recomendacoes.append(
                "Considere fechar aplicações desnecessárias ou aumentar RAM"
            )

        # Analisar uso de disco
        disco_uso = metricas.get("disco", {}).get("uso_percent", 0)
        if disco_uso > 90:
            alertas.append(f"Uso elevado de disco: {disco_uso:.1f}%")
            recomendacoes.append(
                "Considere limpar arquivos temporários ou aumentar espaço em disco"
            )

        # Analisar benchmarks
        carregamento = benchmarks.get("carregamento_dados", {})
        if carregamento.get("tempo_segundos", 0) > 5:
            alertas.append(
                f"Carregamento de dados lento: {carregamento['tempo_segundos']:.1f}s"
            )
            recomendacoes.append("Considere usar formatos mais eficientes como Parquet")

        return alertas, recomendacoes

    def executar_validacao_completa(self) -> Dict[str, Any]:
        """
        Executa validação completa do sistema.

        Returns:
            Dicionário com todos os resultados
        """
        logger.info("=== INICIANDO VALIDAÇÃO COMPLETA DO SISTEMA ===")

        inicio_validacao = time.time()

        try:
            # 1. Validar dados existentes
            self.validar_dados_existentes()

            # 2. Validar dashboard
            self.validar_dashboard_funcional()

            # 3. Validar performance
            self.validar_performance_sistema()

            # 4. Gerar resumo
            tempo_total = time.time() - inicio_validacao
            resumo = self._gerar_resumo_final(tempo_total)
            self.resultados["resumo"] = resumo
            self.resultados["timestamp_fim"] = datetime.now().isoformat()

        except Exception as e:
            logger.error(f"Erro durante validação: {e}")
            self.resultados["erro"] = str(e)

        logger.info("=== VALIDAÇÃO COMPLETA FINALIZADA ===")
        return self.resultados

    def _gerar_resumo_final(self, tempo_total: float) -> Dict[str, Any]:
        """Gera resumo final da validação."""
        resumo = {
            "tempo_total_segundos": tempo_total,
            "validacoes_executadas": list(self.resultados["validacoes"].keys()),
            "sucessos": [],
            "falhas": [],
            "status_geral": "SUCESSO",
            "pontuacao": 0,
        }

        # Analisar resultados
        for nome, resultado in self.resultados["validacoes"].items():
            if resultado.get("sucesso", False):
                resumo["sucessos"].append(nome)
            else:
                resumo["falhas"].append(nome)

        # Calcular pontuação
        total = len(resumo["validacoes_executadas"])
        sucessos = len(resumo["sucessos"])

        if total > 0:
            resumo["pontuacao"] = (sucessos / total) * 100

        # Determinar status
        if resumo["pontuacao"] == 100:
            resumo["status_geral"] = "SUCESSO_COMPLETO"
        elif resumo["pontuacao"] >= 80:
            resumo["status_geral"] = "SUCESSO_PARCIAL"
        elif resumo["pontuacao"] >= 50:
            resumo["status_geral"] = "PROBLEMAS_MENORES"
        else:
            resumo["status_geral"] = "FALHA_CRITICA"

        return resumo

    def gerar_relatorio_final(self, salvar_arquivo: bool = True) -> str:
        """Gera relatório final da validação."""
        relatorio = []
        relatorio.append("=" * 80)
        relatorio.append("RELATÓRIO DE VALIDAÇÃO DO SISTEMA - POC FÁBRICA DE BOLOS ML")
        relatorio.append("=" * 80)

        # Cabeçalho
        relatorio.append(f"Data/Hora: {self.resultados.get('timestamp_inicio', 'N/A')}")
        resumo = self.resultados.get("resumo", {})
        relatorio.append(
            f"Tempo Total: {resumo.get('tempo_total_segundos', 0):.1f} segundos"
        )
        relatorio.append(f"Status Geral: {resumo.get('status_geral', 'DESCONHECIDO')}")
        relatorio.append(f"Pontuação: {resumo.get('pontuacao', 0):.1f}/100")
        relatorio.append("")

        # Seção de dados existentes
        if "dados_existentes" in self.resultados["validacoes"]:
            dados = self.resultados["validacoes"]["dados_existentes"]
            relatorio.append("📊 VALIDAÇÃO DE DADOS EXISTENTES")
            relatorio.append("-" * 50)
            relatorio.append(
                f"Status: {'✅ SUCESSO' if dados.get('sucesso') else '❌ FALHA'}"
            )

            # Detalhes por camada
            for camada in ["dados_bronze", "dados_silver", "dados_gold", "modelos"]:
                if camada in dados:
                    info = dados[camada]
                    status = "✅" if info.get("status_ok", False) else "❌"
                    relatorio.append(f"  {status} {camada.replace('_', ' ').title()}")

                    if "arquivos_encontrados" in info:
                        relatorio.append(
                            f"    Arquivos encontrados: {len(info['arquivos_encontrados'])}"
                        )
                    if "modelos_encontrados" in info:
                        relatorio.append(
                            f"    Modelos encontrados: {len(info['modelos_encontrados'])}"
                        )

            relatorio.append("")

        # Seção do dashboard
        if "dashboard" in self.resultados["validacoes"]:
            dashboard = self.resultados["validacoes"]["dashboard"]
            relatorio.append("🖥️ VALIDAÇÃO DO DASHBOARD")
            relatorio.append("-" * 50)
            relatorio.append(
                f"Status: {'✅ SUCESSO' if dashboard.get('sucesso') else '❌ FALHA'}"
            )

            if dashboard.get("problemas"):
                relatorio.append("Problemas encontrados:")
                for problema in dashboard["problemas"]:
                    relatorio.append(f"  • {problema}")

            relatorio.append("")

        # Seção de performance
        if "performance" in self.resultados["validacoes"]:
            performance = self.resultados["validacoes"]["performance"]
            relatorio.append("⚡ VALIDAÇÃO DE PERFORMANCE")
            relatorio.append("-" * 50)
            relatorio.append(
                f"Status: {'✅ SUCESSO' if performance.get('sucesso') else '❌ FALHA'}"
            )

            # Métricas do sistema
            metricas = performance.get("metricas_sistema", {})
            if metricas and "memoria_sistema" in metricas:
                memoria = metricas["memoria_sistema"]
                relatorio.append(
                    f"Memória do sistema: {memoria.get('usado_percent', 0):.1f}%"
                )
                relatorio.append(f"CPU: {metricas.get('cpu_percent', 0):.1f}%")

            # Alertas
            alertas = performance.get("alertas", [])
            if alertas:
                relatorio.append("Alertas:")
                for alerta in alertas:
                    relatorio.append(f"  ⚠️ {alerta}")

            relatorio.append("")

        # Resumo final
        relatorio.append("📋 RESUMO FINAL")
        relatorio.append("-" * 30)
        relatorio.append(
            f"Validações executadas: {len(resumo.get('validacoes_executadas', []))}"
        )
        relatorio.append(f"Sucessos: {len(resumo.get('sucessos', []))}")
        relatorio.append(f"Falhas: {len(resumo.get('falhas', []))}")

        if resumo.get("falhas"):
            relatorio.append(f"Componentes com falha: {', '.join(resumo['falhas'])}")

        relatorio.append("")
        relatorio.append("=" * 80)

        relatorio_texto = "\n".join(relatorio)

        # Salvar em arquivo se solicitado
        if salvar_arquivo:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nome_arquivo = f"relatorio_validacao_sistema_{timestamp}.txt"
            caminho_arquivo = os.path.join(CAMINHOS["logs"], nome_arquivo)

            os.makedirs(CAMINHOS["logs"], exist_ok=True)

            with open(caminho_arquivo, "w", encoding="utf-8") as f:
                f.write(relatorio_texto)

            # Salvar resultados em JSON
            nome_json = f"resultados_validacao_sistema_{timestamp}.json"
            caminho_json = os.path.join(CAMINHOS["logs"], nome_json)

            with open(caminho_json, "w", encoding="utf-8") as f:
                json.dump(self.resultados, f, indent=2, ensure_ascii=False, default=str)

            logger.info(f"Relatório salvo em: {caminho_arquivo}")
            logger.info(f"Resultados JSON salvos em: {caminho_json}")

        return relatorio_texto


def main():
    """Função principal do script."""
    print("🚀 Iniciando validação do sistema com dados existentes...")

    # Criar validador
    validador = ValidadorSistemaExistente()

    try:
        # Executar validação completa
        resultados = validador.executar_validacao_completa()

        # Gerar e exibir relatório
        print("\n" + "=" * 80)
        print("GERANDO RELATÓRIO FINAL...")
        print("=" * 80)

        relatorio = validador.gerar_relatorio_final(salvar_arquivo=True)
        print(relatorio)

        # Determinar código de saída
        resumo = resultados.get("resumo", {})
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
