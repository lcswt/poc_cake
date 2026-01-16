"""
Módulo de Análise Sazonal
Implementa detecção de picos de demanda, padrões mensais/trimestrais e comparações históricas.
"""

import pandas as pd
import numpy as np
from datetime import datetime
import json
import os
from typing import Dict, List, Tuple, Any


def detectar_picos_dezembro(dados_diarios: pd.DataFrame) -> Dict[str, Any]:
    """
    Detecta picos de demanda em dezembro comparado com outros meses.

    Args:
        dados_diarios: DataFrame com dados diários agregados

    Returns:
        Dict com análise de picos de dezembro
    """
    # Garantir que a coluna data está em formato datetime
    dados_diarios["data"] = pd.to_datetime(dados_diarios["data"])
    dados_diarios["mes"] = dados_diarios["data"].dt.month
    dados_diarios["ano"] = dados_diarios["data"].dt.year

    # Calcular médias mensais
    medias_mensais = (
        dados_diarios.groupby("mes")
        .agg({"demanda_total": "mean", "receita_total": "mean", "custo_total": "mean"})
        .round(2)
    )

    # Média geral (excluindo dezembro)
    media_geral_demanda = dados_diarios[dados_diarios["mes"] != 12][
        "demanda_total"
    ].mean()
    media_geral_receita = dados_diarios[dados_diarios["mes"] != 12][
        "receita_total"
    ].mean()
    media_geral_custo = dados_diarios[dados_diarios["mes"] != 12]["custo_total"].mean()

    # Dezembro vs outros meses
    dezembro_demanda = medias_mensais.loc[12, "demanda_total"]
    dezembro_receita = medias_mensais.loc[12, "receita_total"]
    dezembro_custo = medias_mensais.loc[12, "custo_total"]

    # Calcular percentuais de aumento
    aumento_demanda_pct = (
        (dezembro_demanda - media_geral_demanda) / media_geral_demanda
    ) * 100
    aumento_receita_pct = (
        (dezembro_receita - media_geral_receita) / media_geral_receita
    ) * 100
    aumento_custo_pct = ((dezembro_custo - media_geral_custo) / media_geral_custo) * 100

    # Análise por ano
    dezembro_por_ano = (
        dados_diarios[dados_diarios["mes"] == 12]
        .groupby("ano")
        .agg({"demanda_total": "mean", "receita_total": "mean", "custo_total": "mean"})
        .round(2)
    )

    resultado = {
        "pico_dezembro_detectado": aumento_demanda_pct
        > 50,  # Considera pico se aumento > 50%
        "medias_mensais": medias_mensais.to_dict("index"),
        "dezembro_vs_media_geral": {
            "demanda_dezembro": round(dezembro_demanda, 2),
            "demanda_media_outros_meses": round(media_geral_demanda, 2),
            "aumento_demanda_percentual": round(aumento_demanda_pct, 2),
            "receita_dezembro": round(dezembro_receita, 2),
            "receita_media_outros_meses": round(media_geral_receita, 2),
            "aumento_receita_percentual": round(aumento_receita_pct, 2),
            "custo_dezembro": round(dezembro_custo, 2),
            "custo_media_outros_meses": round(media_geral_custo, 2),
            "aumento_custo_percentual": round(aumento_custo_pct, 2),
        },
        "dezembro_por_ano": dezembro_por_ano.to_dict("index"),
        "timestamp_analise": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    return resultado


def identificar_padroes_mensais(dados_diarios: pd.DataFrame) -> Dict[str, Any]:
    """
    Identifica padrões mensais de demanda, receita e custos.

    Args:
        dados_diarios: DataFrame com dados diários agregados

    Returns:
        Dict com análise de padrões mensais
    """
    # Garantir que a coluna data está em formato datetime
    dados_diarios["data"] = pd.to_datetime(dados_diarios["data"])
    dados_diarios["mes"] = dados_diarios["data"].dt.month

    # Estatísticas mensais
    stats_mensais = (
        dados_diarios.groupby("mes")
        .agg(
            {
                "demanda_total": ["mean", "std", "min", "max"],
                "receita_total": ["mean", "std", "min", "max"],
                "custo_total": ["mean", "std", "min", "max"],
            }
        )
        .round(2)
    )

    # Achatar as colunas multi-nível
    stats_mensais.columns = ["_".join(col).strip() for col in stats_mensais.columns]

    # Identificar meses de alta e baixa demanda
    demanda_media_por_mes = dados_diarios.groupby("mes")["demanda_total"].mean()
    media_geral = demanda_media_por_mes.mean()

    meses_alta_demanda = demanda_media_por_mes[
        demanda_media_por_mes > media_geral * 1.2
    ].index.tolist()
    meses_baixa_demanda = demanda_media_por_mes[
        demanda_media_por_mes < media_geral * 0.8
    ].index.tolist()

    # Variabilidade mensal (coeficiente de variação)
    cv_mensal = (
        dados_diarios.groupby("mes")
        .agg(
            {
                "demanda_total": lambda x: (x.std() / x.mean()) * 100,
                "receita_total": lambda x: (x.std() / x.mean()) * 100,
                "custo_total": lambda x: (x.std() / x.mean()) * 100,
            }
        )
        .round(2)
    )

    # Ranking de meses por demanda
    ranking_demanda = demanda_media_por_mes.sort_values(ascending=False)

    resultado = {
        "estatisticas_mensais": stats_mensais.to_dict("index"),
        "media_geral_demanda": round(media_geral, 2),
        "meses_alta_demanda": meses_alta_demanda,
        "meses_baixa_demanda": meses_baixa_demanda,
        "coeficiente_variacao_mensal": cv_mensal.to_dict("index"),
        "ranking_meses_por_demanda": {
            int(mes): round(valor, 2) for mes, valor in ranking_demanda.items()
        },
        "timestamp_analise": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    return resultado


def identificar_padroes_trimestrais(dados_diarios: pd.DataFrame) -> Dict[str, Any]:
    """
    Identifica padrões trimestrais de demanda, receita e custos.

    Args:
        dados_diarios: DataFrame com dados diários agregados

    Returns:
        Dict com análise de padrões trimestrais
    """
    # Garantir que a coluna data está em formato datetime
    dados_diarios["data"] = pd.to_datetime(dados_diarios["data"])
    dados_diarios["trimestre"] = dados_diarios["data"].dt.quarter

    # Estatísticas trimestrais
    stats_trimestrais = (
        dados_diarios.groupby("trimestre")
        .agg(
            {
                "demanda_total": ["mean", "std", "sum"],
                "receita_total": ["mean", "std", "sum"],
                "custo_total": ["mean", "std", "sum"],
                "margem": ["mean", "std"],
            }
        )
        .round(2)
    )

    # Achatar as colunas multi-nível
    stats_trimestrais.columns = [
        "_".join(col).strip() for col in stats_trimestrais.columns
    ]

    # Crescimento trimestre a trimestre
    demanda_trimestral = dados_diarios.groupby("trimestre")["demanda_total"].mean()
    crescimento_trimestral = demanda_trimestral.pct_change() * 100

    # Identificar trimestre de pico
    trimestre_pico = demanda_trimestral.idxmax()
    trimestre_baixo = demanda_trimestral.idxmin()

    # Sazonalidade trimestral
    media_anual = demanda_trimestral.mean()
    sazonalidade_trimestral = ((demanda_trimestral - media_anual) / media_anual) * 100

    resultado = {
        "estatisticas_trimestrais": stats_trimestrais.to_dict("index"),
        "demanda_media_por_trimestre": {
            int(trim): round(valor, 2) for trim, valor in demanda_trimestral.items()
        },
        "crescimento_trimestral_percentual": {
            int(trim): round(valor, 2) if not pd.isna(valor) else None
            for trim, valor in crescimento_trimestral.items()
        },
        "trimestre_pico_demanda": int(trimestre_pico),
        "trimestre_baixa_demanda": int(trimestre_baixo),
        "sazonalidade_trimestral_percentual": {
            int(trim): round(valor, 2)
            for trim, valor in sazonalidade_trimestral.items()
        },
        "timestamp_analise": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    return resultado


def comparar_com_medias_historicas(dados_diarios: pd.DataFrame) -> Dict[str, Any]:
    """
    Compara períodos atuais com médias históricas.

    Args:
        dados_diarios: DataFrame com dados diários agregados

    Returns:
        Dict com comparações históricas
    """
    # Garantir que a coluna data está em formato datetime
    dados_diarios["data"] = pd.to_datetime(dados_diarios["data"])
    dados_diarios["ano"] = dados_diarios["data"].dt.year
    dados_diarios["mes"] = dados_diarios["data"].dt.month

    # Médias históricas gerais
    media_historica_demanda = dados_diarios["demanda_total"].mean()
    media_historica_receita = dados_diarios["receita_total"].mean()
    media_historica_custo = dados_diarios["custo_total"].mean()

    # Médias por ano
    medias_anuais = (
        dados_diarios.groupby("ano")
        .agg(
            {
                "demanda_total": "mean",
                "receita_total": "mean",
                "custo_total": "mean",
                "margem": "mean",
            }
        )
        .round(2)
    )

    # Crescimento ano a ano
    crescimento_anual = medias_anuais.pct_change() * 100

    # Desvios em relação à média histórica por ano
    desvios_anuais = {}
    for ano in medias_anuais.index:
        desvio_demanda = (
            (medias_anuais.loc[ano, "demanda_total"] - media_historica_demanda)
            / media_historica_demanda
        ) * 100
        desvio_receita = (
            (medias_anuais.loc[ano, "receita_total"] - media_historica_receita)
            / media_historica_receita
        ) * 100
        desvio_custo = (
            (medias_anuais.loc[ano, "custo_total"] - media_historica_custo)
            / media_historica_custo
        ) * 100

        desvios_anuais[int(ano)] = {
            "desvio_demanda_percentual": round(desvio_demanda, 2),
            "desvio_receita_percentual": round(desvio_receita, 2),
            "desvio_custo_percentual": round(desvio_custo, 2),
        }

    # Tendência geral (regressão linear simples)
    anos = dados_diarios["ano"].unique()
    demandas_anuais = [medias_anuais.loc[ano, "demanda_total"] for ano in anos]

    # Coeficiente de correlação com o tempo
    correlacao_tempo = np.corrcoef(anos, demandas_anuais)[0, 1]

    # Volatilidade (desvio padrão das médias anuais)
    volatilidade_demanda = medias_anuais["demanda_total"].std()
    volatilidade_receita = medias_anuais["receita_total"].std()
    volatilidade_custo = medias_anuais["custo_total"].std()

    resultado = {
        "medias_historicas": {
            "demanda_total": round(media_historica_demanda, 2),
            "receita_total": round(media_historica_receita, 2),
            "custo_total": round(media_historica_custo, 2),
        },
        "medias_anuais": medias_anuais.to_dict("index"),
        "crescimento_anual_percentual": {
            int(ano): {
                "demanda": (
                    round(crescimento_anual.loc[ano, "demanda_total"], 2)
                    if not pd.isna(crescimento_anual.loc[ano, "demanda_total"])
                    else None
                ),
                "receita": (
                    round(crescimento_anual.loc[ano, "receita_total"], 2)
                    if not pd.isna(crescimento_anual.loc[ano, "receita_total"])
                    else None
                ),
                "custo": (
                    round(crescimento_anual.loc[ano, "custo_total"], 2)
                    if not pd.isna(crescimento_anual.loc[ano, "custo_total"])
                    else None
                ),
            }
            for ano in crescimento_anual.index
        },
        "desvios_da_media_historica": desvios_anuais,
        "tendencia_temporal": {
            "correlacao_demanda_tempo": round(correlacao_tempo, 3),
            "tendencia": (
                "crescente"
                if correlacao_tempo > 0.1
                else "decrescente" if correlacao_tempo < -0.1 else "estável"
            ),
        },
        "volatilidade": {
            "demanda_total": round(volatilidade_demanda, 2),
            "receita_total": round(volatilidade_receita, 2),
            "custo_total": round(volatilidade_custo, 2),
        },
        "timestamp_analise": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    return resultado


def executar_analise_sazonal_completa(
    caminho_dados_diarios: str = "dados/gold/diario_agregado.csv",
) -> Dict[str, Any]:
    """
    Executa análise sazonal completa dos dados.

    Args:
        caminho_dados_diarios: Caminho para o arquivo de dados diários agregados

    Returns:
        Dict com análise sazonal completa
    """
    # Carregar dados
    if not os.path.exists(caminho_dados_diarios):
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho_dados_diarios}")

    dados_diarios = pd.read_csv(caminho_dados_diarios)

    # Executar todas as análises
    picos_dezembro = detectar_picos_dezembro(dados_diarios)
    padroes_mensais = identificar_padroes_mensais(dados_diarios)
    padroes_trimestrais = identificar_padroes_trimestrais(dados_diarios)
    comparacao_historica = comparar_com_medias_historicas(dados_diarios)

    # Consolidar resultados
    resultado_completo = {
        "analise_picos_dezembro": picos_dezembro,
        "padroes_mensais": padroes_mensais,
        "padroes_trimestrais": padroes_trimestrais,
        "comparacao_historica": comparacao_historica,
        "resumo_executivo": {
            "pico_dezembro_confirmado": picos_dezembro["pico_dezembro_detectado"],
            "aumento_demanda_dezembro": picos_dezembro["dezembro_vs_media_geral"][
                "aumento_demanda_percentual"
            ],
            "mes_maior_demanda": max(
                padroes_mensais["ranking_meses_por_demanda"],
                key=padroes_mensais["ranking_meses_por_demanda"].get,
            ),
            "trimestre_pico": padroes_trimestrais["trimestre_pico_demanda"],
            "tendencia_geral": comparacao_historica["tendencia_temporal"]["tendencia"],
            "correlacao_tempo": comparacao_historica["tendencia_temporal"][
                "correlacao_demanda_tempo"
            ],
        },
        "timestamp_analise": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    return resultado_completo


def converter_para_json_serializavel(obj):
    """
    Converte objetos numpy e pandas para tipos serializáveis em JSON.
    """
    if isinstance(obj, (np.integer, np.int64)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64)):
        return float(obj)
    elif isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    elif isinstance(obj, dict):
        return {
            key: converter_para_json_serializavel(value) for key, value in obj.items()
        }
    elif isinstance(obj, list):
        return [converter_para_json_serializavel(item) for item in obj]
    else:
        return obj


def salvar_analise_sazonal(
    resultado_analise: Dict[str, Any], caminho_saida: str = None
) -> str:
    """
    Salva os resultados da análise sazonal em arquivo JSON.

    Args:
        resultado_analise: Resultado da análise sazonal
        caminho_saida: Caminho para salvar o arquivo (opcional)

    Returns:
        Caminho do arquivo salvo
    """
    if caminho_saida is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        caminho_saida = f"dados/gold/analise_sazonal_{timestamp}.json"

    # Garantir que o diretório existe
    os.makedirs(os.path.dirname(caminho_saida), exist_ok=True)

    # Converter para tipos serializáveis
    resultado_serializavel = converter_para_json_serializavel(resultado_analise)

    # Salvar arquivo
    with open(caminho_saida, "w", encoding="utf-8") as f:
        json.dump(resultado_serializavel, f, indent=2, ensure_ascii=False)

    return caminho_saida


if __name__ == "__main__":
    # Executar análise sazonal completa
    try:
        print("Iniciando análise sazonal...")
        resultado = executar_analise_sazonal_completa()

        # Salvar resultados
        arquivo_salvo = salvar_analise_sazonal(resultado)
        print(f"Análise sazonal concluída e salva em: {arquivo_salvo}")

        # Mostrar resumo executivo
        resumo = resultado["resumo_executivo"]
        print("\n=== RESUMO EXECUTIVO ===")
        print(f"Pico em dezembro confirmado: {resumo['pico_dezembro_confirmado']}")
        print(
            f"Aumento de demanda em dezembro: {resumo['aumento_demanda_dezembro']:.1f}%"
        )
        print(f"Mês de maior demanda: {resumo['mes_maior_demanda']}")
        print(f"Trimestre de pico: {resumo['trimestre_pico']}º trimestre")
        print(f"Tendência geral: {resumo['tendencia_geral']}")
        print(f"Correlação com tempo: {resumo['correlacao_tempo']:.3f}")

    except Exception as e:
        print(f"Erro na análise sazonal: {e}")
        raise
