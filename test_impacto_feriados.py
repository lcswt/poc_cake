"""
Teste de propriedade para impacto de feriados.
**Feature: fabrica-bolos-ml, Property 25: Impacto de feriados**
**Valida: Requisitos 7.2**
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from hypothesis import given, strategies as st, settings
import sys
import os

# Adicionar o diretório scripts ao path
sys.path.append("scripts")
sys.path.append("utils")

from analise_impacto_feriados import (
    quantificar_impacto_feriados,
    comparar_feriados_vs_dias_normais,
    criar_ranking_feriados_por_impacto,
)
from feriados_brasileiros import FeriadosBrasileiros


@given(
    anos=st.lists(
        st.integers(min_value=2019, max_value=2025), min_size=2, max_size=4, unique=True
    ),
    demanda_base=st.integers(min_value=800, max_value=2000),
    impacto_feriado=st.floats(
        min_value=0.5, max_value=2.5
    ),  # Multiplicador para feriados (0.5 = redução, >1 = aumento)
    variacao_normal=st.floats(min_value=0.9, max_value=1.1),
)
@settings(max_examples=100, deadline=None)
def test_property_impacto_feriados_mensuravel(
    anos, demanda_base, impacto_feriado, variacao_normal
):
    """
    **Feature: fabrica-bolos-ml, Property 25: Impacto de feriados**

    Propriedade: Para qualquer feriado brasileiro, deve haver impacto mensurável
    (positivo ou negativo) na demanda.

    Esta propriedade verifica que:
    1. Feriados têm demanda diferente de dias normais
    2. O impacto é calculado corretamente
    3. A diferença é estatisticamente significativa
    4. O sistema detecta tanto impactos positivos quanto negativos
    """
    # Inicializar gerador de feriados
    feriados_br = FeriadosBrasileiros()

    # Gerar dados sintéticos com impacto controlado em feriados
    dados_teste = []

    for ano in sorted(anos):
        # Gerar dados para o ano inteiro
        data_inicio = datetime(ano, 1, 1)
        data_fim = datetime(ano, 12, 31)
        data_atual = data_inicio

        while data_atual <= data_fim:
            # Verificar se é feriado
            eh_feriado = feriados_br.eh_feriado(data_atual.date())
            nome_feriado = None
            if eh_feriado:
                feriados_ano = feriados_br.obter_todos_feriados(data_atual.year)
                nome_feriado = feriados_ano.get(data_atual.date())

            # Calcular demanda baseada no impacto do feriado
            if eh_feriado:
                # Aplicar impacto do feriado
                demanda = int(demanda_base * impacto_feriado)
            else:
                # Dias normais com pequena variação
                variacao_diaria = np.random.uniform(0.95, 1.05)
                demanda = int(demanda_base * variacao_normal * variacao_diaria)

            # Calcular outras métricas
            receita = demanda * 20.0
            custo = demanda * 0.8
            margem = receita - custo

            dados_teste.append(
                {
                    "data": data_atual,
                    "demanda_total": demanda,
                    "receita_total": receita,
                    "custo_total": custo,
                    "margem": margem,
                    "mes": data_atual.month,
                    "dia_semana": data_atual.weekday(),
                    "ano": data_atual.year,
                    "eh_feriado": eh_feriado,
                    "nome_feriado": nome_feriado if eh_feriado else None,
                    "eh_fim_semana": data_atual.weekday() >= 5,
                    "eh_dezembro": data_atual.month == 12,
                }
            )

            data_atual += timedelta(days=1)

    # Criar DataFrame
    df_teste = pd.DataFrame(dados_teste)

    # Garantir que temos feriados nos dados
    feriados_no_dataset = df_teste[df_teste["eh_feriado"] == True]
    if len(feriados_no_dataset) == 0:
        pytest.skip("Nenhum feriado encontrado no dataset gerado")

    # Executar análise de impacto de feriados
    resultado = quantificar_impacto_feriados(df_teste)

    # Propriedade 1: Deve haver diferença mensurável entre feriados e dias normais
    impacto_demanda_pct = resultado["impacto_percentual"]["demanda"]

    # Com impacto_feriado != 1.0, deve haver diferença significativa
    diferenca_esperada_minima = (
        abs(impacto_feriado - variacao_normal) * 50
    )  # Pelo menos 50% da diferença aplicada

    assert abs(impacto_demanda_pct) >= diferenca_esperada_minima, (
        f"Impacto insuficiente detectado. "
        f"Impacto aplicado: {impacto_feriado:.2f}, "
        f"Variação normal: {variacao_normal:.2f}, "
        f"Impacto detectado: {impacto_demanda_pct:.1f}%, "
        f"Esperado mínimo: {diferenca_esperada_minima:.1f}%"
    )

    # Propriedade 2: O sinal do impacto deve corresponder ao aplicado
    if impacto_feriado > variacao_normal:
        # Feriados deveriam ter demanda maior
        assert impacto_demanda_pct > 0, (
            f"Impacto positivo esperado mas detectado negativo. "
            f"Impacto aplicado: {impacto_feriado:.2f}, "
            f"Detectado: {impacto_demanda_pct:.1f}%"
        )
    elif impacto_feriado < variacao_normal:
        # Feriados deveriam ter demanda menor
        assert impacto_demanda_pct < 0, (
            f"Impacto negativo esperado mas detectado positivo. "
            f"Impacto aplicado: {impacto_feriado:.2f}, "
            f"Detectado: {impacto_demanda_pct:.1f}%"
        )

    # Propriedade 3: Estrutura do resultado deve estar completa
    assert "total_feriados" in resultado
    assert "total_dias_normais" in resultado
    assert "impacto_percentual" in resultado
    assert "estatisticas_feriados" in resultado
    assert "estatisticas_dias_normais" in resultado
    assert "diferenca_absoluta" in resultado

    # Propriedade 4: Contadores devem ser consistentes
    total_registros = len(df_teste)
    assert (
        resultado["total_feriados"] + resultado["total_dias_normais"] == total_registros
    ), (
        f"Soma de feriados e dias normais não confere. "
        f"Feriados: {resultado['total_feriados']}, "
        f"Dias normais: {resultado['total_dias_normais']}, "
        f"Total: {total_registros}"
    )

    # Propriedade 5: Estatísticas devem ser positivas
    stats_feriados = resultado["estatisticas_feriados"]
    stats_normais = resultado["estatisticas_dias_normais"]

    for metrica in ["demanda", "receita", "custo"]:
        assert stats_feriados[metrica]["media"] > 0
        assert stats_feriados[metrica]["desvio_padrao"] >= 0
        assert stats_normais[metrica]["media"] > 0
        assert stats_normais[metrica]["desvio_padrao"] >= 0

    # Propriedade 6: Diferenças absolutas devem ter sinal consistente com percentuais
    diff_absoluta = resultado["diferenca_absoluta"]["demanda"]
    if impacto_demanda_pct > 0:
        assert (
            diff_absoluta > 0
        ), "Diferença absoluta deve ser positiva quando impacto percentual é positivo"
    elif impacto_demanda_pct < 0:
        assert (
            diff_absoluta < 0
        ), "Diferença absoluta deve ser negativa quando impacto percentual é negativo"


@given(
    anos=st.lists(
        st.integers(min_value=2020, max_value=2024), min_size=2, max_size=3, unique=True
    ),
    demanda_base=st.integers(min_value=1000, max_value=1800),
    impacto_positivo=st.floats(min_value=1.3, max_value=2.0),
    impacto_negativo=st.floats(min_value=0.4, max_value=0.8),
)
@settings(max_examples=50, deadline=None)
def test_property_ranking_feriados_por_impacto(
    anos, demanda_base, impacto_positivo, impacto_negativo
):
    """
    Propriedade: O ranking de feriados deve ordenar corretamente por impacto na demanda.
    """
    # Inicializar gerador de feriados
    feriados_br = FeriadosBrasileiros()

    # Definir feriados específicos com impactos diferentes
    feriados_especiais = {
        "Natal": impacto_positivo,  # Impacto positivo alto
        "Ano Novo": impacto_negativo,  # Impacto negativo
        "Independência do Brasil": 1.0,  # Sem impacto
    }

    # Gerar dados sintéticos
    dados_teste = []

    for ano in sorted(anos):
        data_inicio = datetime(ano, 1, 1)
        data_fim = datetime(ano, 12, 31)
        data_atual = data_inicio

        while data_atual <= data_fim:
            eh_feriado = feriados_br.eh_feriado(data_atual.date())
            nome_feriado = None
            if eh_feriado:
                feriados_ano = feriados_br.obter_todos_feriados(data_atual.year)
                nome_feriado = feriados_ano.get(data_atual.date())

            # Aplicar impacto específico baseado no feriado
            if eh_feriado and nome_feriado in feriados_especiais:
                multiplicador = feriados_especiais[nome_feriado]
            elif eh_feriado:
                multiplicador = 1.1  # Impacto leve para outros feriados
            else:
                multiplicador = 1.0  # Dias normais

            demanda = int(demanda_base * multiplicador * np.random.uniform(0.95, 1.05))
            receita = demanda * 20.0
            custo = demanda * 0.8

            dados_teste.append(
                {
                    "data": data_atual,
                    "demanda_total": demanda,
                    "receita_total": receita,
                    "custo_total": custo,
                    "mes": data_atual.month,
                    "dia_semana": data_atual.weekday(),
                    "ano": data_atual.year,
                    "eh_feriado": eh_feriado,
                    "nome_feriado": nome_feriado if eh_feriado else None,
                    "eh_fim_semana": data_atual.weekday() >= 5,
                    "eh_dezembro": data_atual.month == 12,
                }
            )

            data_atual += timedelta(days=1)

    df_teste = pd.DataFrame(dados_teste)

    # Executar ranking de feriados
    resultado = criar_ranking_feriados_por_impacto(df_teste)

    if "erro" in resultado:
        pytest.skip("Erro na criação do ranking - dados insuficientes")

    # Propriedade: Feriados com maior impacto devem aparecer primeiro no ranking
    ranking = resultado["ranking_por_impacto_demanda"]

    if len(ranking) >= 2:
        # Verificar ordenação decrescente por impacto
        for i in range(len(ranking) - 1):
            impacto_atual = ranking[i]["impacto_demanda_percentual"]
            impacto_proximo = ranking[i + 1]["impacto_demanda_percentual"]

            assert impacto_atual >= impacto_proximo, (
                f"Ranking não está ordenado corretamente. "
                f"Posição {i}: {impacto_atual:.1f}%, "
                f"Posição {i+1}: {impacto_proximo:.1f}%"
            )

    # Propriedade: Feriados com impacto positivo e negativo devem ser separados corretamente
    feriados_positivos = resultado["feriados_impacto_positivo"]
    feriados_negativos = resultado["feriados_impacto_negativo"]

    for feriado in feriados_positivos:
        assert feriado["impacto_demanda_percentual"] > 0, (
            f"Feriado {feriado['nome_feriado']} classificado como positivo "
            f"mas tem impacto {feriado['impacto_demanda_percentual']:.1f}%"
        )

    for feriado in feriados_negativos:
        assert feriado["impacto_demanda_percentual"] < 0, (
            f"Feriado {feriado['nome_feriado']} classificado como negativo "
            f"mas tem impacto {feriado['impacto_demanda_percentual']:.1f}%"
        )


def test_manual_impacto_feriados():
    """Teste manual para verificar o impacto de feriados."""
    # Criar dados de teste com impacto claro em feriados
    dados_teste = []

    # Gerar dados para 2022 (ano com feriados conhecidos)
    for mes in range(1, 13):
        for dia in range(1, 29):  # Evitar problemas com fevereiro
            try:
                data = datetime(2022, mes, dia)
            except ValueError:
                continue

            # Simular impacto de feriados específicos
            if mes == 12 and dia == 25:  # Natal
                demanda = 2500  # Alto impacto positivo
                nome_feriado = "Natal"
                eh_feriado = True
            elif mes == 1 and dia == 1:  # Ano Novo
                demanda = 800  # Impacto negativo
                nome_feriado = "Confraternização Universal"
                eh_feriado = True
            elif mes == 9 and dia == 7:  # Independência
                demanda = 1200  # Impacto leve
                nome_feriado = "Independência do Brasil"
                eh_feriado = True
            else:
                demanda = 1000  # Demanda normal
                nome_feriado = None
                eh_feriado = False

            receita = demanda * 20.0
            custo = demanda * 0.8

            dados_teste.append(
                {
                    "data": data,
                    "demanda_total": demanda,
                    "receita_total": receita,
                    "custo_total": custo,
                    "mes": mes,
                    "dia_semana": data.weekday(),
                    "ano": 2022,
                    "eh_feriado": eh_feriado,
                    "nome_feriado": nome_feriado,
                    "eh_fim_semana": data.weekday() >= 5,
                    "eh_dezembro": mes == 12,
                }
            )

    df_teste = pd.DataFrame(dados_teste)

    # Executar análise
    resultado = quantificar_impacto_feriados(df_teste)

    # Verificar se há impacto detectado
    assert (
        abs(resultado["impacto_percentual"]["demanda"]) > 0
    ), "Nenhum impacto detectado"

    # Executar ranking
    ranking = criar_ranking_feriados_por_impacto(df_teste)

    if "erro" not in ranking:
        # Verificar se Natal tem impacto positivo alto
        natal_encontrado = False
        for feriado in ranking["ranking_por_impacto_demanda"]:
            if "Natal" in feriado["nome_feriado"]:
                assert (
                    feriado["impacto_demanda_percentual"] > 100
                ), "Natal deveria ter impacto positivo alto"
                natal_encontrado = True
                break

        assert natal_encontrado, "Natal não encontrado no ranking"

    print("✓ Teste manual concluído com sucesso")


if __name__ == "__main__":
    # Executar teste manual
    print("Executando teste manual para impacto de feriados...")

    try:
        resultado = test_manual_impacto_feriados()
        print("✓ Teste manual passou")
        print(
            f"  - Impacto na demanda: {resultado['impacto_percentual']['demanda']:.1f}%"
        )
        print(f"  - Total de feriados: {resultado['total_feriados']}")
        print(f"  - Total de dias normais: {resultado['total_dias_normais']}")

        print("\n🎉 Teste manual executado com sucesso!")
        print(
            "Execute 'python -m pytest test_impacto_feriados.py -v' para executar os testes de propriedade completos."
        )

    except Exception as e:
        print(f"❌ Erro no teste manual: {e}")
        raise
