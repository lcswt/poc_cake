"""
Módulo de Análise de Padrões Semanais
Implementa detecção de diferenças entre fins de semana e dias úteis,
análise de padrões por dia da semana e visualização de padrões semanais.
"""

import pandas as pd
import numpy as np
from datetime import datetime
import json
import os
from typing import Dict, List, Tuple, Any
import matplotlib.pyplot as plt
import seaborn as sns


def detectar_diferencas_fim_semana_dias_uteis(
    dados_diarios: pd.DataFrame,
) -> Dict[str, Any]:
    """
    Detecta diferenças entre fins de semana e dias úteis.

    Args:
        dados_diarios: DataFrame com dados diários agregados

    Returns:
        Dict com análise de diferenças entre fins de semana e dias úteis
    """
    # Garantir que a coluna data está em formato datetime
    dados_diarios["data"] = pd.to_datetime(dados_diarios["data"])

    # Separar dados por tipo de dia
    dados_fim_semana = dados_diarios[dados_diarios["eh_fim_semana"] == True]
    dados_dias_uteis = dados_diarios[dados_diarios["eh_fim_semana"] == False]

    # Estatísticas para fins de semana
    stats_fim_semana = {
        "demanda_media": dados_fim_semana["demanda_total"].mean(),
        "demanda_mediana": dados_fim_semana["demanda_total"].median(),
        "demanda_desvio": dados_fim_semana["demanda_total"].std(),
        "receita_media": dados_fim_semana["receita_total"].mean(),
        "receita_mediana": dados_fim_semana["receita_total"].median(),
        "receita_desvio": dados_fim_semana["receita_total"].std(),
        "custo_medio": dados_fim_semana["custo_total"].mean(),
        "custo_mediano": dados_fim_semana["custo_total"].median(),
        "custo_desvio": dados_fim_semana["custo_total"].std(),
        "margem_media": dados_fim_semana["margem"].mean(),
        "margem_mediana": dados_fim_semana["margem"].median(),
        "margem_desvio": dados_fim_semana["margem"].std(),
        "total_registros": len(dados_fim_semana),
    }

    # Estatísticas para dias úteis
    stats_dias_uteis = {
        "demanda_media": dados_dias_uteis["demanda_total"].mean(),
        "demanda_mediana": dados_dias_uteis["demanda_total"].median(),
        "demanda_desvio": dados_dias_uteis["demanda_total"].std(),
        "receita_media": dados_dias_uteis["receita_total"].mean(),
        "receita_mediana": dados_dias_uteis["receita_total"].median(),
        "receita_desvio": dados_dias_uteis["receita_total"].std(),
        "custo_medio": dados_dias_uteis["custo_total"].mean(),
        "custo_mediano": dados_dias_uteis["custo_total"].median(),
        "custo_desvio": dados_dias_uteis["custo_total"].std(),
        "margem_media": dados_dias_uteis["margem"].mean(),
        "margem_mediana": dados_dias_uteis["margem"].median(),
        "margem_desvio": dados_dias_uteis["margem"].std(),
        "total_registros": len(dados_dias_uteis),
    }

    # Calcular diferenças percentuais
    diferenca_demanda_pct = (
        (stats_fim_semana["demanda_media"] - stats_dias_uteis["demanda_media"])
        / stats_dias_uteis["demanda_media"]
    ) * 100
    diferenca_receita_pct = (
        (stats_fim_semana["receita_media"] - stats_dias_uteis["receita_media"])
        / stats_dias_uteis["receita_media"]
    ) * 100
    diferenca_custo_pct = (
        (stats_fim_semana["custo_medio"] - stats_dias_uteis["custo_medio"])
        / stats_dias_uteis["custo_medio"]
    ) * 100
    diferenca_margem_pct = (
        (stats_fim_semana["margem_media"] - stats_dias_uteis["margem_media"])
        / stats_dias_uteis["margem_media"]
    ) * 100

    # Teste de significância estatística (teste t)
    from scipy import stats as scipy_stats

    # Teste t para demanda
    t_stat_demanda, p_value_demanda = scipy_stats.ttest_ind(
        dados_fim_semana["demanda_total"], dados_dias_uteis["demanda_total"]
    )

    # Teste t para receita
    t_stat_receita, p_value_receita = scipy_stats.ttest_ind(
        dados_fim_semana["receita_total"], dados_dias_uteis["receita_total"]
    )

    # Teste t para custo
    t_stat_custo, p_value_custo = scipy_stats.ttest_ind(
        dados_fim_semana["custo_total"], dados_dias_uteis["custo_total"]
    )

    # Teste t para margem
    t_stat_margem, p_value_margem = scipy_stats.ttest_ind(
        dados_fim_semana["margem"], dados_dias_uteis["margem"]
    )

    resultado = {
        "estatisticas_fim_semana": {
            k: round(v, 2) if isinstance(v, (int, float)) else v
            for k, v in stats_fim_semana.items()
        },
        "estatisticas_dias_uteis": {
            k: round(v, 2) if isinstance(v, (int, float)) else v
            for k, v in stats_dias_uteis.items()
        },
        "diferencas_percentuais": {
            "demanda": round(diferenca_demanda_pct, 2),
            "receita": round(diferenca_receita_pct, 2),
            "custo": round(diferenca_custo_pct, 2),
            "margem": round(diferenca_margem_pct, 2),
        },
        "significancia_estatistica": {
            "demanda": {
                "t_statistic": round(t_stat_demanda, 4),
                "p_value": round(p_value_demanda, 6),
                "significativo": p_value_demanda < 0.05,
            },
            "receita": {
                "t_statistic": round(t_stat_receita, 4),
                "p_value": round(p_value_receita, 6),
                "significativo": p_value_receita < 0.05,
            },
            "custo": {
                "t_statistic": round(t_stat_custo, 4),
                "p_value": round(p_value_custo, 6),
                "significativo": p_value_custo < 0.05,
            },
            "margem": {
                "t_statistic": round(t_stat_margem, 4),
                "p_value": round(p_value_margem, 6),
                "significativo": p_value_margem < 0.05,
            },
        },
        "interpretacao": {
            "fim_semana_maior_demanda": diferenca_demanda_pct > 0,
            "diferenca_significativa": p_value_demanda < 0.05,
            "magnitude_diferenca": (
                "alta"
                if abs(diferenca_demanda_pct) > 20
                else "média" if abs(diferenca_demanda_pct) > 10 else "baixa"
            ),
        },
        "timestamp_analise": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    return resultado


def analisar_padroes_por_dia_semana(dados_diarios: pd.DataFrame) -> Dict[str, Any]:
    """
    Implementa análise de padrões por dia da semana.

    Args:
        dados_diarios: DataFrame com dados diários agregados

    Returns:
        Dict com análise de padrões por dia da semana
    """
    # Garantir que a coluna data está em formato datetime
    dados_diarios["data"] = pd.to_datetime(dados_diarios["data"])

    # Mapear números dos dias para nomes
    nomes_dias = {
        0: "Domingo",
        1: "Segunda-feira",
        2: "Terça-feira",
        3: "Quarta-feira",
        4: "Quinta-feira",
        5: "Sexta-feira",
        6: "Sábado",
    }

    # Estatísticas por dia da semana
    stats_por_dia = (
        dados_diarios.groupby("dia_semana")
        .agg(
            {
                "demanda_total": ["mean", "median", "std", "min", "max", "count"],
                "receita_total": ["mean", "median", "std", "min", "max"],
                "custo_total": ["mean", "median", "std", "min", "max"],
                "margem": ["mean", "median", "std", "min", "max"],
                "margem_percentual": ["mean", "median", "std", "min", "max"],
            }
        )
        .round(2)
    )

    # Achatar as colunas multi-nível
    stats_por_dia.columns = ["_".join(col).strip() for col in stats_por_dia.columns]

    # Converter para dicionário com nomes dos dias
    stats_formatadas = {}
    for dia_num in stats_por_dia.index:
        nome_dia = nomes_dias[dia_num]
        stats_formatadas[nome_dia] = stats_por_dia.loc[dia_num].to_dict()

    # Ranking de dias por demanda
    demanda_media_por_dia = dados_diarios.groupby("dia_semana")["demanda_total"].mean()
    ranking_demanda = demanda_media_por_dia.sort_values(ascending=False)
    ranking_formatado = {
        nomes_dias[dia]: round(valor, 2) for dia, valor in ranking_demanda.items()
    }

    # Identificar dia de maior e menor demanda
    dia_maior_demanda = nomes_dias[demanda_media_por_dia.idxmax()]
    dia_menor_demanda = nomes_dias[demanda_media_por_dia.idxmin()]

    # Coeficiente de variação por dia (volatilidade)
    cv_por_dia = (
        dados_diarios.groupby("dia_semana")
        .agg(
            {
                "demanda_total": lambda x: (x.std() / x.mean()) * 100,
                "receita_total": lambda x: (x.std() / x.mean()) * 100,
                "custo_total": lambda x: (x.std() / x.mean()) * 100,
                "margem": lambda x: (x.std() / x.mean()) * 100,
            }
        )
        .round(2)
    )

    cv_formatado = {}
    for dia_num in cv_por_dia.index:
        nome_dia = nomes_dias[dia_num]
        cv_formatado[nome_dia] = cv_por_dia.loc[dia_num].to_dict()

    # Análise de sazonalidade semanal
    media_geral_demanda = dados_diarios["demanda_total"].mean()
    sazonalidade_semanal = {}
    for dia_num, nome_dia in nomes_dias.items():
        if dia_num in demanda_media_por_dia.index:
            media_dia = demanda_media_por_dia[dia_num]
            sazonalidade_pct = (
                (media_dia - media_geral_demanda) / media_geral_demanda
            ) * 100
            sazonalidade_semanal[nome_dia] = round(sazonalidade_pct, 2)

    # Padrões específicos
    dias_fim_semana = ["Sábado", "Domingo"]
    dias_uteis = [
        "Segunda-feira",
        "Terça-feira",
        "Quarta-feira",
        "Quinta-feira",
        "Sexta-feira",
    ]

    demanda_media_fim_semana = np.mean(
        [
            demanda_media_por_dia[dia]
            for dia in [6, 0]
            if dia in demanda_media_por_dia.index
        ]
    )
    demanda_media_dias_uteis = np.mean(
        [
            demanda_media_por_dia[dia]
            for dia in [1, 2, 3, 4, 5]
            if dia in demanda_media_por_dia.index
        ]
    )

    resultado = {
        "estatisticas_por_dia": stats_formatadas,
        "ranking_dias_por_demanda": ranking_formatado,
        "dia_maior_demanda": dia_maior_demanda,
        "dia_menor_demanda": dia_menor_demanda,
        "coeficiente_variacao_por_dia": cv_formatado,
        "sazonalidade_semanal_percentual": sazonalidade_semanal,
        "padroes_especificos": {
            "demanda_media_fim_semana": round(demanda_media_fim_semana, 2),
            "demanda_media_dias_uteis": round(demanda_media_dias_uteis, 2),
            "diferenca_fim_semana_dias_uteis_pct": round(
                (
                    (demanda_media_fim_semana - demanda_media_dias_uteis)
                    / demanda_media_dias_uteis
                )
                * 100,
                2,
            ),
            "dias_acima_media_geral": [
                dia for dia, sazon in sazonalidade_semanal.items() if sazon > 0
            ],
            "dias_abaixo_media_geral": [
                dia for dia, sazon in sazonalidade_semanal.items() if sazon < 0
            ],
        },
        "timestamp_analise": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    return resultado


def criar_visualizacao_padroes_semanais(
    dados_diarios: pd.DataFrame, caminho_saida: str = None
) -> str:
    """
    Adiciona visualização de padrões semanais.

    Args:
        dados_diarios: DataFrame com dados diários agregados
        caminho_saida: Caminho para salvar o gráfico (opcional)

    Returns:
        Caminho do arquivo de gráfico salvo
    """
    # Garantir que a coluna data está em formato datetime
    dados_diarios["data"] = pd.to_datetime(dados_diarios["data"])

    # Mapear números dos dias para nomes
    nomes_dias = {0: "Dom", 1: "Seg", 2: "Ter", 3: "Qua", 4: "Qui", 5: "Sex", 6: "Sáb"}

    # Adicionar coluna com nomes dos dias
    dados_diarios["nome_dia"] = dados_diarios["dia_semana"].map(nomes_dias)

    # Configurar o estilo dos gráficos
    plt.style.use("default")
    sns.set_palette("husl")

    # Criar figura com subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle(
        "Análise de Padrões Semanais - Fábrica de Bolos", fontsize=16, fontweight="bold"
    )

    # Gráfico 1: Demanda média por dia da semana
    demanda_por_dia = dados_diarios.groupby("nome_dia")["demanda_total"].mean()
    ordem_dias = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    demanda_ordenada = demanda_por_dia.reindex(ordem_dias)

    axes[0, 0].bar(
        demanda_ordenada.index,
        demanda_ordenada.values,
        color=[
            "lightblue" if dia in ["Seg", "Ter", "Qua", "Qui", "Sex"] else "lightcoral"
            for dia in demanda_ordenada.index
        ],
    )
    axes[0, 0].set_title("Demanda Média por Dia da Semana")
    axes[0, 0].set_ylabel("Demanda Média (unidades)")
    axes[0, 0].tick_params(axis="x", rotation=45)

    # Adicionar valores nas barras
    for i, v in enumerate(demanda_ordenada.values):
        axes[0, 0].text(
            i,
            v + max(demanda_ordenada.values) * 0.01,
            f"{v:.0f}",
            ha="center",
            va="bottom",
            fontweight="bold",
        )

    # Gráfico 2: Receita média por dia da semana
    receita_por_dia = dados_diarios.groupby("nome_dia")["receita_total"].mean()
    receita_ordenada = receita_por_dia.reindex(ordem_dias)

    axes[0, 1].bar(
        receita_ordenada.index,
        receita_ordenada.values,
        color=[
            "lightgreen" if dia in ["Seg", "Ter", "Qua", "Qui", "Sex"] else "orange"
            for dia in receita_ordenada.index
        ],
    )
    axes[0, 1].set_title("Receita Média por Dia da Semana")
    axes[0, 1].set_ylabel("Receita Média (R$)")
    axes[0, 1].tick_params(axis="x", rotation=45)

    # Adicionar valores nas barras
    for i, v in enumerate(receita_ordenada.values):
        axes[0, 1].text(
            i,
            v + max(receita_ordenada.values) * 0.01,
            f"R${v:.0f}",
            ha="center",
            va="bottom",
            fontweight="bold",
        )

    # Gráfico 3: Boxplot de demanda por tipo de dia (útil vs fim de semana)
    dados_diarios["tipo_dia"] = dados_diarios["eh_fim_semana"].map(
        {True: "Fim de Semana", False: "Dia Útil"}
    )

    sns.boxplot(data=dados_diarios, x="tipo_dia", y="demanda_total", ax=axes[1, 0])
    axes[1, 0].set_title("Distribuição da Demanda: Dias Úteis vs Fins de Semana")
    axes[1, 0].set_ylabel("Demanda Total (unidades)")
    axes[1, 0].set_xlabel("Tipo de Dia")

    # Gráfico 4: Heatmap de demanda por dia da semana e mês
    dados_diarios["mes_nome"] = dados_diarios["mes"].map(
        {
            1: "Jan",
            2: "Fev",
            3: "Mar",
            4: "Abr",
            5: "Mai",
            6: "Jun",
            7: "Jul",
            8: "Ago",
            9: "Set",
            10: "Out",
            11: "Nov",
            12: "Dez",
        }
    )

    # Criar pivot table para heatmap
    heatmap_data = dados_diarios.pivot_table(
        values="demanda_total", index="nome_dia", columns="mes_nome", aggfunc="mean"
    )

    # Reordenar linhas e colunas
    ordem_meses = [
        "Jan",
        "Fev",
        "Mar",
        "Abr",
        "Mai",
        "Jun",
        "Jul",
        "Ago",
        "Set",
        "Out",
        "Nov",
        "Dez",
    ]
    heatmap_data = heatmap_data.reindex(ordem_dias)
    heatmap_data = heatmap_data.reindex(columns=ordem_meses)

    sns.heatmap(heatmap_data, annot=True, fmt=".0f", cmap="YlOrRd", ax=axes[1, 1])
    axes[1, 1].set_title("Demanda Média por Dia da Semana e Mês")
    axes[1, 1].set_ylabel("Dia da Semana")
    axes[1, 1].set_xlabel("Mês")

    # Ajustar layout
    plt.tight_layout()

    # Salvar gráfico
    if caminho_saida is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        caminho_saida = f"dados/gold/visualizacao_padroes_semanais_{timestamp}.png"

    # Garantir que o diretório existe
    os.makedirs(os.path.dirname(caminho_saida), exist_ok=True)

    plt.savefig(caminho_saida, dpi=300, bbox_inches="tight")
    plt.close()

    return caminho_saida


def executar_analise_padroes_semanais_completa(
    caminho_dados_diarios: str = "dados/gold/diario_agregado.csv",
) -> Dict[str, Any]:
    """
    Executa análise completa de padrões semanais.

    Args:
        caminho_dados_diarios: Caminho para o arquivo de dados diários agregados

    Returns:
        Dict com análise completa de padrões semanais
    """
    # Carregar dados
    if not os.path.exists(caminho_dados_diarios):
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho_dados_diarios}")

    dados_diarios = pd.read_csv(caminho_dados_diarios)

    # Executar todas as análises
    diferencas_fim_semana = detectar_diferencas_fim_semana_dias_uteis(dados_diarios)
    padroes_por_dia = analisar_padroes_por_dia_semana(dados_diarios)

    # Criar visualização
    try:
        caminho_grafico = criar_visualizacao_padroes_semanais(dados_diarios)
        visualizacao_criada = True
    except Exception as e:
        print(f"Aviso: Não foi possível criar visualização: {e}")
        caminho_grafico = None
        visualizacao_criada = False

    # Consolidar resultados
    resultado_completo = {
        "analise_fim_semana_vs_dias_uteis": diferencas_fim_semana,
        "padroes_por_dia_semana": padroes_por_dia,
        "visualizacao": {
            "criada": visualizacao_criada,
            "caminho_arquivo": caminho_grafico,
        },
        "resumo_executivo": {
            "diferenca_fim_semana_dias_uteis_pct": diferencas_fim_semana[
                "diferencas_percentuais"
            ]["demanda"],
            "diferenca_significativa": diferencas_fim_semana[
                "significancia_estatistica"
            ]["demanda"]["significativo"],
            "dia_maior_demanda": padroes_por_dia["dia_maior_demanda"],
            "dia_menor_demanda": padroes_por_dia["dia_menor_demanda"],
            "fim_semana_maior_demanda": diferencas_fim_semana["interpretacao"][
                "fim_semana_maior_demanda"
            ],
            "magnitude_diferenca": diferencas_fim_semana["interpretacao"][
                "magnitude_diferenca"
            ],
            "dias_acima_media": padroes_por_dia["padroes_especificos"][
                "dias_acima_media_geral"
            ],
            "dias_abaixo_media": padroes_por_dia["padroes_especificos"][
                "dias_abaixo_media_geral"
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
    elif isinstance(obj, (np.bool_, np.bool)):
        return bool(obj)
    elif isinstance(obj, dict):
        return {
            key: converter_para_json_serializavel(value) for key, value in obj.items()
        }
    elif isinstance(obj, list):
        return [converter_para_json_serializavel(item) for item in obj]
    else:
        return obj


def salvar_analise_padroes_semanais(
    resultado_analise: Dict[str, Any], caminho_saida: str = None
) -> str:
    """
    Salva os resultados da análise de padrões semanais em arquivo JSON.

    Args:
        resultado_analise: Resultado da análise de padrões semanais
        caminho_saida: Caminho para salvar o arquivo (opcional)

    Returns:
        Caminho do arquivo salvo
    """
    if caminho_saida is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        caminho_saida = f"dados/gold/analise_padroes_semanais_{timestamp}.json"

    # Garantir que o diretório existe
    os.makedirs(os.path.dirname(caminho_saida), exist_ok=True)

    # Converter para tipos serializáveis
    resultado_serializavel = converter_para_json_serializavel(resultado_analise)

    # Salvar arquivo
    with open(caminho_saida, "w", encoding="utf-8") as f:
        json.dump(resultado_serializavel, f, indent=2, ensure_ascii=False)

    return caminho_saida


if __name__ == "__main__":
    # Executar análise de padrões semanais completa
    try:
        print("Iniciando análise de padrões semanais...")
        resultado = executar_analise_padroes_semanais_completa()

        # Salvar resultados
        arquivo_salvo = salvar_analise_padroes_semanais(resultado)
        print(f"Análise de padrões semanais concluída e salva em: {arquivo_salvo}")

        # Mostrar resumo executivo
        resumo = resultado["resumo_executivo"]
        print("\n=== RESUMO EXECUTIVO - PADRÕES SEMANAIS ===")
        print(
            f"Diferença fim de semana vs dias úteis: {resumo['diferenca_fim_semana_dias_uteis_pct']:.1f}%"
        )
        print(
            f"Diferença estatisticamente significativa: {resumo['diferenca_significativa']}"
        )
        print(f"Dia de maior demanda: {resumo['dia_maior_demanda']}")
        print(f"Dia de menor demanda: {resumo['dia_menor_demanda']}")
        print(f"Fim de semana tem maior demanda: {resumo['fim_semana_maior_demanda']}")
        print(f"Magnitude da diferença: {resumo['magnitude_diferenca']}")
        print(f"Dias acima da média geral: {', '.join(resumo['dias_acima_media'])}")
        print(f"Dias abaixo da média geral: {', '.join(resumo['dias_abaixo_media'])}")

        if resultado["visualizacao"]["criada"]:
            print(
                f"Visualização salva em: {resultado['visualizacao']['caminho_arquivo']}"
            )

    except Exception as e:
        print(f"Erro na análise de padrões semanais: {e}")
        raise
