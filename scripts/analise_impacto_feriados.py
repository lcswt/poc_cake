"""
Módulo de Análise de Impacto de Feriados
Implementa quantificação do impacto de feriados brasileiros na demanda.
"""

import pandas as pd
import numpy as np
from datetime import datetime
import json
import os
import sys
from typing import Dict, List, Tuple, Any

# Adicionar o diretório raiz ao path para importar utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.feriados_brasileiros import FeriadosBrasileiros


def quantificar_impacto_feriados(dados_diarios: pd.DataFrame) -> Dict[str, Any]:
    """
    Quantifica o impacto de feriados brasileiros na demanda.

    Args:
        dados_diarios: DataFrame com dados diários agregados

    Returns:
        Dict com análise de impacto de feriados
    """
    # Garantir que a coluna data está em formato datetime
    dados_diarios["data"] = pd.to_datetime(dados_diarios["data"])

    # Separar dados de feriados e dias normais
    dados_feriados = dados_diarios[dados_diarios["eh_feriado"] == True].copy()
    dados_normais = dados_diarios[dados_diarios["eh_feriado"] == False].copy()

    # Calcular médias para feriados e dias normais
    media_demanda_feriados = dados_feriados["demanda_total"].mean()
    media_demanda_normais = dados_normais["demanda_total"].mean()
    media_receita_feriados = dados_feriados["receita_total"].mean()
    media_receita_normais = dados_normais["receita_total"].mean()

    # Para custos, considerar apenas dias com custos registrados (não-zero)
    # para evitar distorção estatística causada por dados ausentes
    feriados_com_custo = dados_feriados[dados_feriados["custo_total"] > 0]
    normais_com_custo = dados_normais[dados_normais["custo_total"] > 0]

    # Se houver dados suficientes com custos, usar apenas esses
    # Caso contrário, usar todos os dados (incluindo zeros)
    if len(feriados_com_custo) >= 5 and len(normais_com_custo) >= 30:
        media_custo_feriados = feriados_com_custo["custo_total"].mean()
        media_custo_normais = normais_com_custo["custo_total"].mean()
        total_feriados_custo = len(feriados_com_custo)
        total_normais_custo = len(normais_com_custo)
    else:
        # Fallback para todos os dados se não houver dados suficientes
        media_custo_feriados = dados_feriados["custo_total"].mean()
        media_custo_normais = dados_normais["custo_total"].mean()
        total_feriados_custo = len(dados_feriados)
        total_normais_custo = len(dados_normais)

    # Calcular impacto percentual
    impacto_demanda_pct = (
        (media_demanda_feriados - media_demanda_normais) / media_demanda_normais
    ) * 100
    impacto_receita_pct = (
        (media_receita_feriados - media_receita_normais) / media_receita_normais
    ) * 100

    # Para custos, só calcular impacto se houver dados válidos
    if media_custo_normais > 0:
        impacto_custo_pct = (
            (media_custo_feriados - media_custo_normais) / media_custo_normais
        ) * 100
    else:
        impacto_custo_pct = 0.0

    # Estatísticas descritivas
    stats_feriados = {
        "demanda": {
            "media": round(media_demanda_feriados, 2),
            "mediana": round(dados_feriados["demanda_total"].median(), 2),
            "desvio_padrao": round(dados_feriados["demanda_total"].std(), 2),
            "minimo": round(dados_feriados["demanda_total"].min(), 2),
            "maximo": round(dados_feriados["demanda_total"].max(), 2),
        },
        "receita": {
            "media": round(media_receita_feriados, 2),
            "mediana": round(dados_feriados["receita_total"].median(), 2),
            "desvio_padrao": round(dados_feriados["receita_total"].std(), 2),
            "minimo": round(dados_feriados["receita_total"].min(), 2),
            "maximo": round(dados_feriados["receita_total"].max(), 2),
        },
        "custo": {
            "media": round(media_custo_feriados, 2),
            "mediana": round(dados_feriados["custo_total"].median(), 2),
            "desvio_padrao": round(dados_feriados["custo_total"].std(), 2),
            "minimo": round(dados_feriados["custo_total"].min(), 2),
            "maximo": round(dados_feriados["custo_total"].max(), 2),
        },
    }

    stats_normais = {
        "demanda": {
            "media": round(media_demanda_normais, 2),
            "mediana": round(dados_normais["demanda_total"].median(), 2),
            "desvio_padrao": round(dados_normais["demanda_total"].std(), 2),
            "minimo": round(dados_normais["demanda_total"].min(), 2),
            "maximo": round(dados_normais["demanda_total"].max(), 2),
        },
        "receita": {
            "media": round(media_receita_normais, 2),
            "mediana": round(dados_normais["receita_total"].median(), 2),
            "desvio_padrao": round(dados_normais["receita_total"].std(), 2),
            "minimo": round(dados_normais["receita_total"].min(), 2),
            "maximo": round(dados_normais["receita_total"].max(), 2),
        },
        "custo": {
            "media": round(media_custo_normais, 2),
            "mediana": round(dados_normais["custo_total"].median(), 2),
            "desvio_padrao": round(dados_normais["custo_total"].std(), 2),
            "minimo": round(dados_normais["custo_total"].min(), 2),
            "maximo": round(dados_normais["custo_total"].max(), 2),
        },
    }

    resultado = {
        "total_feriados": len(dados_feriados),
        "total_dias_normais": len(dados_normais),
        "impacto_percentual": {
            "demanda": round(impacto_demanda_pct, 2),
            "receita": round(impacto_receita_pct, 2),
            "custo": round(impacto_custo_pct, 2),
        },
        "qualidade_dados_custo": {
            "feriados_com_custo_registrado": total_feriados_custo,
            "feriados_total": len(dados_feriados),
            "percentual_feriados_com_custo": round(
                (total_feriados_custo / len(dados_feriados)) * 100, 1
            ),
            "dias_normais_com_custo_registrado": total_normais_custo,
            "dias_normais_total": len(dados_normais),
            "percentual_dias_normais_com_custo": round(
                (total_normais_custo / len(dados_normais)) * 100, 1
            ),
            "aviso": (
                "Cálculo baseado apenas em dias com custos registrados (não-zero)"
                if total_feriados_custo < len(dados_feriados)
                else None
            ),
        },
        "estatisticas_feriados": stats_feriados,
        "estatisticas_dias_normais": stats_normais,
        "diferenca_absoluta": {
            "demanda": round(media_demanda_feriados - media_demanda_normais, 2),
            "receita": round(media_receita_feriados - media_receita_normais, 2),
            "custo": round(media_custo_feriados - media_custo_normais, 2),
        },
        "timestamp_analise": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    return resultado


def comparar_feriados_vs_dias_normais(dados_diarios: pd.DataFrame) -> Dict[str, Any]:
    """
    Compara demanda em feriados vs dias normais com análises estatísticas.

    Args:
        dados_diarios: DataFrame com dados diários agregados

    Returns:
        Dict com comparação detalhada
    """
    # Garantir que a coluna data está em formato datetime
    dados_diarios["data"] = pd.to_datetime(dados_diarios["data"])

    # Separar dados
    dados_feriados = dados_diarios[dados_diarios["eh_feriado"] == True].copy()
    dados_normais = dados_diarios[dados_diarios["eh_feriado"] == False].copy()

    # Análise por dia da semana para feriados
    feriados_por_dia_semana = (
        dados_feriados.groupby("dia_semana")
        .agg(
            {
                "demanda_total": ["count", "mean", "std"],
                "receita_total": ["mean", "std"],
                "custo_total": ["mean", "std"],
            }
        )
        .round(2)
    )

    # Achatar colunas multi-nível
    feriados_por_dia_semana.columns = [
        "_".join(col).strip() for col in feriados_por_dia_semana.columns
    ]

    # Análise por mês para feriados
    feriados_por_mes = (
        dados_feriados.groupby("mes")
        .agg(
            {
                "demanda_total": ["count", "mean", "std"],
                "receita_total": ["mean", "std"],
                "custo_total": ["mean", "std"],
            }
        )
        .round(2)
    )

    # Achatar colunas multi-nível
    feriados_por_mes.columns = [
        "_".join(col).strip() for col in feriados_por_mes.columns
    ]

    # Comparação de variabilidade (coeficiente de variação)
    # Para custos, tratar zeros como dados ausentes (NaN)
    custos_feriados = dados_feriados["custo_total"].replace(0, np.nan)
    custos_normais = dados_normais["custo_total"].replace(0, np.nan)

    cv_feriados = {
        "demanda": (
            dados_feriados["demanda_total"].std()
            / dados_feriados["demanda_total"].mean()
        )
        * 100,
        "receita": (
            dados_feriados["receita_total"].std()
            / dados_feriados["receita_total"].mean()
        )
        * 100,
        "custo": (
            (custos_feriados.std() / custos_feriados.mean()) * 100
            if custos_feriados.notna().sum() > 0
            else 0.0
        ),
    }

    cv_normais = {
        "demanda": (
            dados_normais["demanda_total"].std() / dados_normais["demanda_total"].mean()
        )
        * 100,
        "receita": (
            dados_normais["receita_total"].std() / dados_normais["receita_total"].mean()
        )
        * 100,
        "custo": (
            (custos_normais.std() / custos_normais.mean()) * 100
            if custos_normais.notna().sum() > 0
            else 0.0
        ),
    }

    # Análise de extremos
    percentil_95_feriados = dados_feriados["demanda_total"].quantile(0.95)
    percentil_5_feriados = dados_feriados["demanda_total"].quantile(0.05)
    percentil_95_normais = dados_normais["demanda_total"].quantile(0.95)
    percentil_5_normais = dados_normais["demanda_total"].quantile(0.05)

    resultado = {
        "distribuicao_feriados_por_dia_semana": feriados_por_dia_semana.to_dict(
            "index"
        ),
        "distribuicao_feriados_por_mes": feriados_por_mes.to_dict("index"),
        "coeficiente_variacao": {
            "feriados": {k: round(v, 2) for k, v in cv_feriados.items()},
            "dias_normais": {k: round(v, 2) for k, v in cv_normais.items()},
        },
        "qualidade_dados_cv_custo": {
            "feriados_com_custo_registrado": int(custos_feriados.notna().sum()),
            "feriados_total": len(dados_feriados),
            "percentual_feriados_com_custo": round(
                (custos_feriados.notna().sum() / len(dados_feriados)) * 100, 1
            ),
            "dias_normais_com_custo_registrado": int(custos_normais.notna().sum()),
            "dias_normais_total": len(dados_normais),
            "percentual_dias_normais_com_custo": round(
                (custos_normais.notna().sum() / len(dados_normais)) * 100, 1
            ),
            "observacao": "CV de custo calculado apenas com dias que possuem custos registrados (zeros tratados como dados ausentes)",
        },
        "percentis_demanda": {
            "feriados": {
                "percentil_5": round(percentil_5_feriados, 2),
                "percentil_95": round(percentil_95_feriados, 2),
                "amplitude": round(percentil_95_feriados - percentil_5_feriados, 2),
            },
            "dias_normais": {
                "percentil_5": round(percentil_5_normais, 2),
                "percentil_95": round(percentil_95_normais, 2),
                "amplitude": round(percentil_95_normais - percentil_5_normais, 2),
            },
        },
        "timestamp_analise": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    return resultado


def criar_ranking_feriados_por_impacto(dados_diarios: pd.DataFrame) -> Dict[str, Any]:
    """
    Cria ranking de feriados por impacto na demanda.

    Args:
        dados_diarios: DataFrame com dados diários agregados

    Returns:
        Dict com ranking de feriados
    """
    # Garantir que a coluna data está em formato datetime
    dados_diarios["data"] = pd.to_datetime(dados_diarios["data"])

    # Filtrar apenas feriados com nome
    dados_feriados = dados_diarios[
        (dados_diarios["eh_feriado"] == True) & (dados_diarios["nome_feriado"].notna())
    ].copy()

    if len(dados_feriados) == 0:
        return {
            "erro": "Nenhum feriado com nome encontrado nos dados",
            "timestamp_analise": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

    # Calcular média geral de dias normais para comparação
    dados_normais = dados_diarios[dados_diarios["eh_feriado"] == False]
    media_demanda_normal = dados_normais["demanda_total"].mean()
    media_receita_normal = dados_normais["receita_total"].mean()
    media_custo_normal = dados_normais["custo_total"].mean()

    # Agrupar por nome do feriado
    ranking_feriados = (
        dados_feriados.groupby("nome_feriado")
        .agg(
            {
                "demanda_total": ["count", "mean", "std", "min", "max"],
                "receita_total": ["mean", "std", "min", "max"],
                "custo_total": ["mean", "std", "min", "max"],
                "data": ["min", "max"],  # Para ver o período dos dados
            }
        )
        .round(2)
    )

    # Achatar colunas multi-nível
    ranking_feriados.columns = [
        "_".join(col).strip() for col in ranking_feriados.columns
    ]

    # Calcular impacto percentual para cada feriado
    ranking_com_impacto = []

    for feriado in ranking_feriados.index:
        demanda_media = ranking_feriados.loc[feriado, "demanda_total_mean"]
        receita_media = ranking_feriados.loc[feriado, "receita_total_mean"]
        custo_medio = ranking_feriados.loc[feriado, "custo_total_mean"]
        ocorrencias = ranking_feriados.loc[feriado, "demanda_total_count"]

        # Calcular impacto percentual
        impacto_demanda = (
            (demanda_media - media_demanda_normal) / media_demanda_normal
        ) * 100
        impacto_receita = (
            (receita_media - media_receita_normal) / media_receita_normal
        ) * 100
        impacto_custo = ((custo_medio - media_custo_normal) / media_custo_normal) * 100

        # Calcular margem média
        margem_media = receita_media - custo_medio
        margem_percentual = (
            (margem_media / receita_media) * 100 if receita_media > 0 else 0
        )

        ranking_com_impacto.append(
            {
                "nome_feriado": feriado,
                "ocorrencias": int(ocorrencias),
                "demanda_media": demanda_media,
                "receita_media": receita_media,
                "custo_medio": custo_medio,
                "margem_media": round(margem_media, 2),
                "margem_percentual": round(margem_percentual, 2),
                "impacto_demanda_percentual": round(impacto_demanda, 2),
                "impacto_receita_percentual": round(impacto_receita, 2),
                "impacto_custo_percentual": round(impacto_custo, 2),
                "demanda_desvio_padrao": ranking_feriados.loc[
                    feriado, "demanda_total_std"
                ],
                "demanda_minima": ranking_feriados.loc[feriado, "demanda_total_min"],
                "demanda_maxima": ranking_feriados.loc[feriado, "demanda_total_max"],
            }
        )

    # Ordenar por impacto na demanda (decrescente)
    ranking_com_impacto.sort(
        key=lambda x: x["impacto_demanda_percentual"], reverse=True
    )

    # Criar rankings específicos
    ranking_por_demanda = sorted(
        ranking_com_impacto, key=lambda x: x["demanda_media"], reverse=True
    )
    ranking_por_receita = sorted(
        ranking_com_impacto, key=lambda x: x["receita_media"], reverse=True
    )
    ranking_por_impacto_positivo = [
        f for f in ranking_com_impacto if f["impacto_demanda_percentual"] > 0
    ]
    ranking_por_impacto_negativo = [
        f for f in ranking_com_impacto if f["impacto_demanda_percentual"] < 0
    ]

    # Estatísticas gerais
    impactos_demanda = [f["impacto_demanda_percentual"] for f in ranking_com_impacto]

    resultado = {
        "media_demanda_dias_normais": round(media_demanda_normal, 2),
        "media_receita_dias_normais": round(media_receita_normal, 2),
        "media_custo_dias_normais": round(media_custo_normal, 2),
        "total_feriados_analisados": len(ranking_com_impacto),
        "ranking_por_impacto_demanda": ranking_com_impacto,
        "ranking_por_demanda_absoluta": ranking_por_demanda,
        "ranking_por_receita_absoluta": ranking_por_receita,
        "feriados_impacto_positivo": ranking_por_impacto_positivo,
        "feriados_impacto_negativo": ranking_por_impacto_negativo,
        "estatisticas_impacto": {
            "impacto_medio": round(np.mean(impactos_demanda), 2),
            "impacto_mediano": round(np.median(impactos_demanda), 2),
            "impacto_desvio_padrao": round(np.std(impactos_demanda), 2),
            "impacto_minimo": round(min(impactos_demanda), 2),
            "impacto_maximo": round(max(impactos_demanda), 2),
        },
        "resumo_executivo": {
            "feriado_maior_impacto_positivo": (
                ranking_por_impacto_positivo[0]["nome_feriado"]
                if ranking_por_impacto_positivo
                else None
            ),
            "maior_impacto_positivo_percentual": (
                ranking_por_impacto_positivo[0]["impacto_demanda_percentual"]
                if ranking_por_impacto_positivo
                else 0
            ),
            "feriado_maior_impacto_negativo": (
                ranking_por_impacto_negativo[-1]["nome_feriado"]
                if ranking_por_impacto_negativo
                else None
            ),
            "maior_impacto_negativo_percentual": (
                ranking_por_impacto_negativo[-1]["impacto_demanda_percentual"]
                if ranking_por_impacto_negativo
                else 0
            ),
            "feriado_maior_demanda_absoluta": ranking_por_demanda[0]["nome_feriado"],
            "maior_demanda_absoluta": ranking_por_demanda[0]["demanda_media"],
        },
        "timestamp_analise": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    return resultado


def executar_analise_impacto_feriados_completa(
    caminho_dados_diarios: str = "dados/gold/diario_agregado.csv",
) -> Dict[str, Any]:
    """
    Executa análise completa de impacto de feriados.

    Args:
        caminho_dados_diarios: Caminho para o arquivo de dados diários agregados

    Returns:
        Dict com análise completa de impacto de feriados
    """
    # Carregar dados
    if not os.path.exists(caminho_dados_diarios):
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho_dados_diarios}")

    dados_diarios = pd.read_csv(caminho_dados_diarios)

    # Executar todas as análises
    impacto_geral = quantificar_impacto_feriados(dados_diarios)
    comparacao_detalhada = comparar_feriados_vs_dias_normais(dados_diarios)
    ranking_feriados = criar_ranking_feriados_por_impacto(dados_diarios)

    # Consolidar resultados
    resultado_completo = {
        "impacto_geral": impacto_geral,
        "comparacao_detalhada": comparacao_detalhada,
        "ranking_feriados": ranking_feriados,
        "resumo_executivo": {
            "impacto_demanda_percentual": impacto_geral["impacto_percentual"][
                "demanda"
            ],
            "impacto_receita_percentual": impacto_geral["impacto_percentual"][
                "receita"
            ],
            "impacto_custo_percentual": impacto_geral["impacto_percentual"]["custo"],
            "total_feriados": impacto_geral["total_feriados"],
            "feriado_maior_impacto": ranking_feriados.get("resumo_executivo", {}).get(
                "feriado_maior_impacto_positivo"
            ),
            "maior_impacto_percentual": ranking_feriados.get(
                "resumo_executivo", {}
            ).get("maior_impacto_positivo_percentual"),
            "feriado_maior_demanda": ranking_feriados.get("resumo_executivo", {}).get(
                "feriado_maior_demanda_absoluta"
            ),
            "variabilidade_feriados_vs_normais": {
                "cv_demanda_feriados": comparacao_detalhada["coeficiente_variacao"][
                    "feriados"
                ]["demanda"],
                "cv_demanda_normais": comparacao_detalhada["coeficiente_variacao"][
                    "dias_normais"
                ]["demanda"],
            },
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


def salvar_analise_impacto_feriados(
    resultado_analise: Dict[str, Any], caminho_saida: str = None
) -> str:
    """
    Salva os resultados da análise de impacto de feriados em arquivo JSON.

    Args:
        resultado_analise: Resultado da análise de impacto de feriados
        caminho_saida: Caminho para salvar o arquivo (opcional)

    Returns:
        Caminho do arquivo salvo
    """
    if caminho_saida is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        caminho_saida = f"dados/gold/analise_impacto_feriados_{timestamp}.json"

    # Garantir que o diretório existe
    os.makedirs(os.path.dirname(caminho_saida), exist_ok=True)

    # Converter para tipos serializáveis
    resultado_serializavel = converter_para_json_serializavel(resultado_analise)

    # Salvar arquivo
    with open(caminho_saida, "w", encoding="utf-8") as f:
        json.dump(resultado_serializavel, f, indent=2, ensure_ascii=False)

    return caminho_saida


if __name__ == "__main__":
    # Executar análise de impacto de feriados completa
    try:
        print("Iniciando análise de impacto de feriados...")
        resultado = executar_analise_impacto_feriados_completa()

        # Salvar resultados
        arquivo_salvo = salvar_analise_impacto_feriados(resultado)
        print(f"Análise de impacto de feriados concluída e salva em: {arquivo_salvo}")

        # Mostrar resumo executivo
        resumo = resultado["resumo_executivo"]
        print("\n=== RESUMO EXECUTIVO - IMPACTO DE FERIADOS ===")
        print(f"Impacto geral na demanda: {resumo['impacto_demanda_percentual']:.1f}%")
        print(f"Impacto geral na receita: {resumo['impacto_receita_percentual']:.1f}%")
        print(f"Impacto geral nos custos: {resumo['impacto_custo_percentual']:.1f}%")
        print(f"Total de feriados analisados: {resumo['total_feriados']}")

        if resumo.get("feriado_maior_impacto"):
            print(
                f"Feriado com maior impacto: {resumo['feriado_maior_impacto']} ({resumo['maior_impacto_percentual']:.1f}%)"
            )

        if resumo.get("feriado_maior_demanda"):
            print(
                f"Feriado com maior demanda absoluta: {resumo['feriado_maior_demanda']}"
            )

        print(
            f"Variabilidade demanda - Feriados: {resumo['variabilidade_feriados_vs_normais']['cv_demanda_feriados']:.1f}%"
        )
        print(
            f"Variabilidade demanda - Dias normais: {resumo['variabilidade_feriados_vs_normais']['cv_demanda_normais']:.1f}%"
        )

    except Exception as e:
        print(f"Erro na análise de impacto de feriados: {e}")
        raise
