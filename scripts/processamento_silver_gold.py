"""
Script de processamento Silver → Gold para o sistema de fábrica de bolos.

Este script implementa:
- Integração de agregação e criação de features
- Implementação de validação de dados agregados
- Pipeline completo Silver → Gold

Requisitos atendidos: 2.3
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
import logging
import os
import sys

# Importar módulos de agregação e features ML
from scripts.agregacao_dados import AgregadorDados
from scripts.criacao_features_ml import CriadorFeaturesML

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/processamento_silver_gold.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


class ProcessadorSilverGold:
    """
    Classe responsável pelo processamento completo Silver → Gold.

    Integra agregação de dados e criação de features ML, implementando
    validações abrangentes dos dados processados.
    """

    def __init__(self):
        """Inicializa o processador Silver → Gold."""
        self.agregador = AgregadorDados()
        self.criador_features = CriadorFeaturesML()
        logger.info("ProcessadorSilverGold inicializado")

    def validar_dados_entrada(
        self, df_vendas: pd.DataFrame, df_custos: pd.DataFrame
    ) -> Dict[str, Any]:
        """
        Valida os dados de entrada da camada Silver.

        Args:
            df_vendas: DataFrame de vendas enriquecidas
            df_custos: DataFrame de custos enriquecidos

        Returns:
            Dicionário com resultados da validação
        """
        logger.info("Validando dados de entrada da camada Silver...")

        validacao = {
            "timestamp": datetime.now().isoformat(),
            "validacao_passou": True,
            "erros": [],
            "avisos": [],
            "estatisticas": {},
        }

        # Validar vendas
        stats_vendas = {
            "total_registros": len(df_vendas),
            "colunas": list(df_vendas.columns),
            "valores_ausentes": df_vendas.isnull().sum().sum(),
            "periodo_inicio": (
                df_vendas["data"].min() if "data" in df_vendas.columns else None
            ),
            "periodo_fim": (
                df_vendas["data"].max() if "data" in df_vendas.columns else None
            ),
        }

        # Validar custos
        stats_custos = {
            "total_registros": len(df_custos),
            "colunas": list(df_custos.columns),
            "valores_ausentes": df_custos.isnull().sum().sum(),
            "periodo_inicio": (
                df_custos["data"].min() if "data" in df_custos.columns else None
            ),
            "periodo_fim": (
                df_custos["data"].max() if "data" in df_custos.columns else None
            ),
        }

        # Validações específicas

        # 1. Verificar se DataFrames não estão vazios
        if len(df_vendas) == 0:
            validacao["erros"].append("DataFrame de vendas está vazio")
            validacao["validacao_passou"] = False

        if len(df_custos) == 0:
            validacao["erros"].append("DataFrame de custos está vazio")
            validacao["validacao_passou"] = False

        # 2. Verificar colunas obrigatórias
        colunas_obrigatorias_vendas = ["data", "quantidade_vendida", "receita_total"]
        for coluna in colunas_obrigatorias_vendas:
            if coluna not in df_vendas.columns:
                validacao["erros"].append(
                    f"Coluna obrigatória '{coluna}' não encontrada em vendas"
                )
                validacao["validacao_passou"] = False

        colunas_obrigatorias_custos = ["data", "custo_total"]
        for coluna in colunas_obrigatorias_custos:
            if coluna not in df_custos.columns:
                validacao["erros"].append(
                    f"Coluna obrigatória '{coluna}' não encontrada em custos"
                )
                validacao["validacao_passou"] = False

        # 3. Verificar consistência temporal
        if stats_vendas["periodo_inicio"] and stats_custos["periodo_inicio"]:
            if (
                abs(
                    (
                        pd.to_datetime(stats_vendas["periodo_inicio"])
                        - pd.to_datetime(stats_custos["periodo_inicio"])
                    ).days
                )
                > 30
            ):
                validacao["avisos"].append(
                    "Períodos de vendas e custos têm diferença significativa"
                )

        # 4. Verificar valores ausentes excessivos (excluindo nome_feriado que é esperado ter valores ausentes)
        vendas_ausentes_criticos = stats_vendas["valores_ausentes"]
        custos_ausentes_criticos = stats_custos["valores_ausentes"]

        # Ajustar contagem excluindo nome_feriado se presente
        if "nome_feriado" in df_vendas.columns:
            vendas_ausentes_criticos -= df_vendas["nome_feriado"].isnull().sum()
        if "nome_feriado" in df_custos.columns:
            custos_ausentes_criticos -= df_custos["nome_feriado"].isnull().sum()

        if vendas_ausentes_criticos > len(df_vendas) * 0.05:
            validacao["avisos"].append(
                f"Muitos valores ausentes em vendas: {vendas_ausentes_criticos}"
            )

        if custos_ausentes_criticos > len(df_custos) * 0.05:
            validacao["avisos"].append(
                f"Muitos valores ausentes em custos: {custos_ausentes_criticos}"
            )

        # 5. Verificar features de enriquecimento
        features_esperadas_vendas = ["mes", "dia_semana", "eh_feriado", "eh_fim_semana"]
        for feature in features_esperadas_vendas:
            if feature not in df_vendas.columns:
                validacao["avisos"].append(
                    f"Feature de enriquecimento '{feature}' não encontrada em vendas"
                )

        validacao["estatisticas"] = {"vendas": stats_vendas, "custos": stats_custos}

        if validacao["validacao_passou"]:
            logger.info("✅ Validação dos dados de entrada passou")
        else:
            logger.error(
                f"❌ Validação dos dados de entrada falhou: {validacao['erros']}"
            )

        if validacao["avisos"]:
            logger.warning(f"⚠️ Avisos na validação: {validacao['avisos']}")

        return validacao

    def validar_dados_agregados(
        self, datasets: Dict[str, pd.DataFrame]
    ) -> Dict[str, Any]:
        """
        Valida os dados agregados gerados.

        Args:
            datasets: Dicionário com datasets agregados

        Returns:
            Dicionário com resultados da validação
        """
        logger.info("Validando dados agregados...")

        validacao = {
            "timestamp": datetime.now().isoformat(),
            "validacao_passou": True,
            "erros": [],
            "avisos": [],
            "estatisticas": {},
        }

        # Validar cada dataset
        for nome, df in datasets.items():
            logger.info(f"Validando dataset agregado: {nome}")

            stats = {
                "total_registros": len(df),
                "total_colunas": len(df.columns),
                "valores_ausentes": df.isnull().sum().sum(),
                "periodo_inicio": df["data"].min() if "data" in df.columns else None,
                "periodo_fim": df["data"].max() if "data" in df.columns else None,
                "colunas_numericas": len(df.select_dtypes(include=[np.number]).columns),
                "registros_com_dados": (
                    df.select_dtypes(include=[np.number]).sum(axis=1) > 0
                ).sum(),
            }

            # Validações específicas por tipo de dataset
            if nome == "diario":
                # Validar continuidade temporal diária
                if "data" in df.columns and len(df) > 1:
                    df_temp = df.copy()
                    df_temp["data"] = pd.to_datetime(df_temp["data"])
                    df_temp = df_temp.sort_values("data")

                    # Verificar lacunas maiores que 1 dia
                    diferencas = df_temp["data"].diff().dt.days
                    lacunas_grandes = (diferencas > 1).sum()

                    if lacunas_grandes > 0:
                        validacao["avisos"].append(
                            f"Dataset diário tem {lacunas_grandes} lacunas temporais"
                        )

                # Validar métricas essenciais
                metricas_essenciais = [
                    "demanda_total",
                    "receita_total",
                    "custo_total",
                    "margem",
                ]
                for metrica in metricas_essenciais:
                    if metrica not in df.columns:
                        validacao["erros"].append(
                            f"Métrica essencial '{metrica}' não encontrada no dataset diário"
                        )
                        validacao["validacao_passou"] = False

            elif nome == "semanal":
                # Validar que há pelo menos 52 semanas por ano
                if len(df) > 0 and "data" in df.columns:
                    df_temp = df.copy()
                    df_temp["data"] = pd.to_datetime(df_temp["data"])
                    data_inicio = df_temp["data"].min()
                    data_fim = df_temp["data"].max()

                    # Calcular número de semanas no período real
                    dias_periodo = (data_fim - data_inicio).days
                    semanas_esperadas = max(1, dias_periodo // 7)  # Pelo menos 1 semana

                    if len(df) < semanas_esperadas * 0.8:  # Tolerância de 20%
                        validacao["avisos"].append(
                            f"Dataset semanal tem menos semanas que o esperado: {len(df)} vs {semanas_esperadas}"
                        )

            elif nome == "mensal":
                # Validar que há 12 meses por ano
                if len(df) > 0 and "data" in df.columns:
                    anos_unicos = pd.to_datetime(df["data"]).dt.year.nunique()
                    meses_esperados = anos_unicos * 12

                    if len(df) < meses_esperados * 0.9:  # Tolerância de 10%
                        validacao["avisos"].append(
                            f"Dataset mensal tem menos meses que o esperado: {len(df)} vs {meses_esperados}"
                        )

            elif nome == "ml_features":
                # Validar features específicas para ML
                features_ml_essenciais = [
                    "demanda_total",
                    "receita_total",
                    "custo_total",
                    "mes",
                    "dia_semana",
                    "eh_feriado",
                    "eh_fim_semana",
                ]

                for feature in features_ml_essenciais:
                    if feature not in df.columns:
                        validacao["erros"].append(
                            f"Feature ML essencial '{feature}' não encontrada"
                        )
                        validacao["validacao_passou"] = False

                # Verificar se há features de lag
                features_lag = [col for col in df.columns if "lag_" in col]
                if len(features_lag) == 0:
                    validacao["avisos"].append(
                        "Nenhuma feature de lag encontrada no dataset ML"
                    )

                # Verificar se há features de médias móveis
                features_ma = [
                    col for col in df.columns if "_ma_" in col or "_ema_" in col
                ]
                if len(features_ma) == 0:
                    validacao["avisos"].append(
                        "Nenhuma feature de média móvel encontrada no dataset ML"
                    )

            # Validações gerais
            if stats["total_registros"] == 0:
                validacao["erros"].append(f"Dataset {nome} está vazio")
                validacao["validacao_passou"] = False

            # Verificar valores ausentes (excluindo nome_feriado que é esperado ter valores ausentes)
            valores_ausentes_criticos = stats["valores_ausentes"]
            if "nome_feriado" in df.columns:
                valores_ausentes_criticos -= df["nome_feriado"].isnull().sum()

            if valores_ausentes_criticos > stats["total_registros"] * 0.1:
                validacao["avisos"].append(
                    f"Dataset {nome} tem muitos valores ausentes: {valores_ausentes_criticos}"
                )

            if stats["registros_com_dados"] < stats["total_registros"] * 0.9:
                validacao["avisos"].append(
                    f"Dataset {nome} tem muitos registros sem dados numéricos"
                )

            validacao["estatisticas"][nome] = stats

        # Validar consistência entre datasets
        if "diario" in datasets and "semanal" in datasets and "mensal" in datasets:
            # Verificar se períodos são consistentes
            periodo_diario = (
                datasets["diario"]["data"].min(),
                datasets["diario"]["data"].max(),
            )
            periodo_semanal = (
                datasets["semanal"]["data"].min(),
                datasets["semanal"]["data"].max(),
            )
            periodo_mensal = (
                datasets["mensal"]["data"].min(),
                datasets["mensal"]["data"].max(),
            )

            # Converter para datetime para comparação
            periodos = [
                (pd.to_datetime(periodo_diario[0]), pd.to_datetime(periodo_diario[1])),
                (
                    pd.to_datetime(periodo_semanal[0]),
                    pd.to_datetime(periodo_semanal[1]),
                ),
                (pd.to_datetime(periodo_mensal[0]), pd.to_datetime(periodo_mensal[1])),
            ]

            # Verificar se todos os períodos se sobrepõem significativamente
            inicio_max = max(p[0] for p in periodos)
            fim_min = min(p[1] for p in periodos)

            if inicio_max > fim_min:
                validacao["avisos"].append(
                    "Períodos dos datasets agregados não se sobrepõem adequadamente"
                )

        if validacao["validacao_passou"]:
            logger.info("✅ Validação dos dados agregados passou")
        else:
            logger.error(
                f"❌ Validação dos dados agregados falhou: {validacao['erros']}"
            )

        if validacao["avisos"]:
            logger.warning(f"⚠️ Avisos na validação: {validacao['avisos']}")

        return validacao

    def executar_processamento_completo(
        self,
        caminho_vendas: str = "dados/silver/vendas_enriquecidas.csv",
        caminho_custos: str = "dados/silver/custos_enriquecidos.csv",
        diretorio_gold: str = "dados/gold",
    ) -> Dict[str, Any]:
        """
        Executa o processamento completo Silver → Gold.

        Args:
            caminho_vendas: Caminho para dados de vendas enriquecidas
            caminho_custos: Caminho para dados de custos enriquecidos
            diretorio_gold: Diretório da camada Gold

        Returns:
            Dicionário com resultados do processamento
        """
        logger.info("=== INICIANDO PROCESSAMENTO SILVER → GOLD ===")

        try:
            # 1. Carregar dados da camada Silver
            logger.info("Carregando dados da camada Silver...")

            if not os.path.exists(caminho_vendas):
                raise FileNotFoundError(f"Arquivo não encontrado: {caminho_vendas}")
            if not os.path.exists(caminho_custos):
                raise FileNotFoundError(f"Arquivo não encontrado: {caminho_custos}")

            df_vendas = pd.read_csv(caminho_vendas)
            df_custos = pd.read_csv(caminho_custos)

            logger.info(
                f"Dados carregados - Vendas: {len(df_vendas)} registros, Custos: {len(df_custos)} registros"
            )

            # 2. Validar dados de entrada
            validacao_entrada = self.validar_dados_entrada(df_vendas, df_custos)

            if not validacao_entrada["validacao_passou"]:
                raise Exception(
                    f"Validação de entrada falhou: {validacao_entrada['erros']}"
                )

            # 3. Executar agregação de dados
            logger.info("Executando agregação de dados...")
            datasets_agregados = self.agregador.gerar_dataset_agregado_completo(
                df_vendas, df_custos
            )

            # 4. Validar dados agregados
            validacao_agregados = self.validar_dados_agregados(datasets_agregados)

            if not validacao_agregados["validacao_passou"]:
                raise Exception(
                    f"Validação de agregados falhou: {validacao_agregados['erros']}"
                )

            # 5. Criar features ML completas
            logger.info("Criando features ML completas...")
            df_ml_completo = self.criador_features.criar_dataset_ml_completo(
                datasets_agregados["diario"]
            )

            # Adicionar dataset ML completo aos datasets
            datasets_agregados["ml_features_completo"] = df_ml_completo

            # 6. Validar features ML
            validacao_ml = self.criador_features.validar_features_ml(df_ml_completo)

            if not validacao_ml["validacao_passou"]:
                raise Exception(
                    f"Validação de features ML falhou: {validacao_ml['erros']}"
                )

            # 7. Salvar todos os datasets na camada Gold
            logger.info("Salvando datasets na camada Gold...")

            # Criar diretório Gold se não existir
            os.makedirs(diretorio_gold, exist_ok=True)

            # Salvar cada dataset
            arquivos_salvos = {}
            for nome, df in datasets_agregados.items():
                caminho_arquivo = os.path.join(diretorio_gold, f"{nome}_agregado.csv")
                df.to_csv(caminho_arquivo, index=False)
                arquivos_salvos[nome] = caminho_arquivo
                logger.info(
                    f"Dataset {nome} salvo: {len(df)} registros em {caminho_arquivo}"
                )

            # 8. Gerar relatório de validação consolidado
            relatorio_validacao = self._gerar_relatorio_validacao(
                validacao_entrada, validacao_agregados, validacao_ml
            )

            # 9. Salvar relatório de validação
            caminho_relatorio = os.path.join(diretorio_gold, "relatorio_validacao.json")
            import json

            with open(caminho_relatorio, "w", encoding="utf-8") as f:
                json.dump(
                    relatorio_validacao, f, indent=2, ensure_ascii=False, default=str
                )

            logger.info("=== PROCESSAMENTO SILVER → GOLD CONCLUÍDO COM SUCESSO ===")

            return {
                "sucesso": True,
                "datasets": datasets_agregados,
                "arquivos_salvos": arquivos_salvos,
                "validacao_entrada": validacao_entrada,
                "validacao_agregados": validacao_agregados,
                "validacao_ml": validacao_ml,
                "relatorio_validacao": relatorio_validacao,
                "resumo": {
                    "datasets_gerados": len(datasets_agregados),
                    "total_registros_diarios": len(datasets_agregados["diario"]),
                    "total_registros_semanais": len(datasets_agregados["semanal"]),
                    "total_registros_mensais": len(datasets_agregados["mensal"]),
                    "features_ml_basicas": len(
                        datasets_agregados["ml_features"].columns
                    ),
                    "features_ml_completas": len(
                        datasets_agregados["ml_features_completo"].columns
                    ),
                    "periodo_inicio": datasets_agregados["diario"]["data"].min(),
                    "periodo_fim": datasets_agregados["diario"]["data"].max(),
                    "arquivos_gerados": len(arquivos_salvos),
                },
            }

        except Exception as e:
            logger.error(f"Erro durante processamento Silver → Gold: {str(e)}")
            return {
                "sucesso": False,
                "erro": str(e),
                "datasets": None,
                "validacao_entrada": None,
                "validacao_agregados": None,
                "validacao_ml": None,
            }

    def _gerar_relatorio_validacao(
        self,
        validacao_entrada: Dict[str, Any],
        validacao_agregados: Dict[str, Any],
        validacao_ml: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Gera relatório consolidado de validação.

        Args:
            validacao_entrada: Resultados da validação de entrada
            validacao_agregados: Resultados da validação de agregados
            validacao_ml: Resultados da validação de ML

        Returns:
            Relatório consolidado de validação
        """
        logger.info("Gerando relatório consolidado de validação...")

        relatorio = {
            "timestamp": datetime.now().isoformat(),
            "processamento_completo": {
                "sucesso": (
                    validacao_entrada["validacao_passou"]
                    and validacao_agregados["validacao_passou"]
                    and validacao_ml["validacao_passou"]
                ),
                "etapas_validadas": 3,
                "etapas_com_erro": sum(
                    [
                        not validacao_entrada["validacao_passou"],
                        not validacao_agregados["validacao_passou"],
                        not validacao_ml["validacao_passou"],
                    ]
                ),
            },
            "validacao_entrada": validacao_entrada,
            "validacao_agregados": validacao_agregados,
            "validacao_ml": validacao_ml,
            "resumo_erros": {
                "total_erros": (
                    len(validacao_entrada["erros"])
                    + len(validacao_agregados["erros"])
                    + len(validacao_ml["erros"])
                ),
                "total_avisos": (
                    len(validacao_entrada["avisos"])
                    + len(validacao_agregados["avisos"])
                    + len(validacao_ml["avisos"])
                ),
                "erros_por_etapa": {
                    "entrada": len(validacao_entrada["erros"]),
                    "agregados": len(validacao_agregados["erros"]),
                    "ml": len(validacao_ml["erros"]),
                },
                "avisos_por_etapa": {
                    "entrada": len(validacao_entrada["avisos"]),
                    "agregados": len(validacao_agregados["avisos"]),
                    "ml": len(validacao_ml["avisos"]),
                },
            },
            "recomendacoes": self._gerar_recomendacoes(
                validacao_entrada, validacao_agregados, validacao_ml
            ),
        }

        return relatorio

    def _gerar_recomendacoes(
        self,
        validacao_entrada: Dict[str, Any],
        validacao_agregados: Dict[str, Any],
        validacao_ml: Dict[str, Any],
    ) -> List[str]:
        """
        Gera recomendações baseadas nos resultados das validações.

        Args:
            validacao_entrada: Resultados da validação de entrada
            validacao_agregados: Resultados da validação de agregados
            validacao_ml: Resultados da validação de ML

        Returns:
            Lista de recomendações
        """
        recomendacoes = []

        # Recomendações baseadas em erros
        if not validacao_entrada["validacao_passou"]:
            recomendacoes.append(
                "Revisar qualidade dos dados na camada Silver antes do processamento"
            )

        if not validacao_agregados["validacao_passou"]:
            recomendacoes.append(
                "Verificar lógica de agregação e integridade dos dados"
            )

        if not validacao_ml["validacao_passou"]:
            recomendacoes.append(
                "Revisar criação de features ML e completude dos dados"
            )

        # Recomendações baseadas em avisos
        total_avisos = (
            len(validacao_entrada["avisos"])
            + len(validacao_agregados["avisos"])
            + len(validacao_ml["avisos"])
        )

        if total_avisos > 5:
            recomendacoes.append(
                "Muitos avisos detectados - considerar revisão detalhada dos dados"
            )

        # Recomendações específicas
        if any("valores ausentes" in aviso for aviso in validacao_entrada["avisos"]):
            recomendacoes.append(
                "Implementar tratamento mais robusto de valores ausentes na camada Silver"
            )

        if any("lacunas temporais" in aviso for aviso in validacao_agregados["avisos"]):
            recomendacoes.append(
                "Verificar continuidade temporal dos dados e preencher lacunas se necessário"
            )

        if any("feature" in aviso.lower() for aviso in validacao_ml["avisos"]):
            recomendacoes.append(
                "Considerar adicionar mais features para melhorar qualidade do modelo ML"
            )

        if not recomendacoes:
            recomendacoes.append(
                "Processamento executado com sucesso - dados prontos para uso"
            )

        return recomendacoes


def main():
    """
    Função principal para executar o processamento Silver → Gold.
    """
    # Criar diretório de logs se não existir
    os.makedirs("logs", exist_ok=True)

    # Inicializar processador
    processador = ProcessadorSilverGold()

    # Executar processamento completo
    resultado = processador.executar_processamento_completo()

    if resultado["sucesso"]:
        print("✅ Processamento Silver → Gold concluído com sucesso!")
        print(f"📊 Resumo:")
        print(f"   - Datasets gerados: {resultado['resumo']['datasets_gerados']}")
        print(
            f"   - Registros diários: {resultado['resumo']['total_registros_diarios']}"
        )
        print(
            f"   - Registros semanais: {resultado['resumo']['total_registros_semanais']}"
        )
        print(
            f"   - Registros mensais: {resultado['resumo']['total_registros_mensais']}"
        )
        print(f"   - Features ML básicas: {resultado['resumo']['features_ml_basicas']}")
        print(
            f"   - Features ML completas: {resultado['resumo']['features_ml_completas']}"
        )
        print(
            f"   - Período: {resultado['resumo']['periodo_inicio']} a {resultado['resumo']['periodo_fim']}"
        )
        print(f"   - Arquivos gerados: {resultado['resumo']['arquivos_gerados']}")

        # Mostrar avisos se houver
        total_avisos = (
            len(resultado["validacao_entrada"]["avisos"])
            + len(resultado["validacao_agregados"]["avisos"])
            + len(resultado["validacao_ml"]["avisos"])
        )

        if total_avisos > 0:
            print(f"⚠️  Total de avisos: {total_avisos}")

        # Mostrar recomendações
        if resultado["relatorio_validacao"]["recomendacoes"]:
            print("💡 Recomendações:")
            for rec in resultado["relatorio_validacao"]["recomendacoes"]:
                print(f"   - {rec}")

    else:
        print("❌ Processamento Silver → Gold falhou!")
        print(f"Erro: {resultado['erro']}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
