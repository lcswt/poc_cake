"""
Teste de propriedade para detecção de picos sazonais.
**Feature: fabrica-bolos-ml, Property 24: Detecção de picos sazonais**
**Valida: Requisitos 7.1**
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

from analise_sazonal import detectar_picos_dezembro, executar_analise_sazonal_completa


@given(
    anos=st.lists(
        st.integers(min_value=2019, max_value=2025), min_size=2, max_size=5, unique=True
    ),
    demanda_base=st.integers(min_value=500, max_value=2000),
    multiplicador_dezembro=st.floats(
        min_value=2.0, max_value=4.0
    ),  # Garantir pico mais significativo
    variacao_outros_meses=st.floats(min_value=0.9, max_value=1.1),  # Reduzir variação
)
@settings(max_examples=100, deadline=None)
def test_property_deteccao_picos_sazonais(
    anos, demanda_base, multiplicador_dezembro, variacao_outros_meses
):
    """
    **Feature: fabrica-bolos-ml, Property 24: Detecção de picos sazonais**

    Propriedade: Para qualquer conjunto de dados com pico artificial em dezembro,
    o sistema deve detectar dezembro como período de alta demanda.

    Esta propriedade verifica que:
    1. Quando dezembro tem demanda significativamente maior que outros meses,
       o sistema identifica corretamente este pico sazonal
    2. O percentual de aumento é calculado corretamente
    3. Dezembro aparece como mês de maior demanda no ranking
    """
    # Gerar dados sintéticos com pico em dezembro
    dados_teste = []

    for ano in sorted(anos):
        for mes in range(1, 13):
            # Gerar alguns dias por mês para ter dados suficientes
            for dia in range(1, 16):  # 15 dias por mês
                try:
                    data = datetime(ano, mes, dia)
                except ValueError:
                    # Pular datas inválidas (como 31 de fevereiro)
                    continue

                # Aplicar pico em dezembro
                if mes == 12:
                    # Dezembro tem demanda consistentemente alta
                    demanda = int(demanda_base * multiplicador_dezembro)
                else:
                    # Outros meses têm demanda base com pequena variação
                    variacao_diaria = np.random.uniform(0.95, 1.05)
                    demanda = int(
                        demanda_base * variacao_outros_meses * variacao_diaria
                    )

                receita = demanda * 20.0
                custo = demanda * 0.8

                dados_teste.append(
                    {
                        "data": data,
                        "demanda_total": demanda,
                        "receita_total": receita,
                        "custo_total": custo,
                    }
                )

    # Criar DataFrame
    df_teste = pd.DataFrame(dados_teste)

    # Executar análise de picos em dezembro
    resultado = detectar_picos_dezembro(df_teste)

    # Propriedade 1: Com multiplicador >= 2.0, sempre deve detectar pico
    assert resultado["pico_dezembro_detectado"] == True, (
        f"Pico em dezembro não foi detectado. "
        f"Multiplicador: {multiplicador_dezembro:.2f}, "
        f"Detectado: {resultado['dezembro_vs_media_geral']['aumento_demanda_percentual']:.1f}%"
    )

    # Propriedade 2: O aumento deve ser pelo menos 50% (já que multiplicador >= 2.0)
    aumento_calculado = resultado["dezembro_vs_media_geral"][
        "aumento_demanda_percentual"
    ]
    assert aumento_calculado >= 50, (
        f"Aumento insuficiente detectado. "
        f"Esperado: >= 50%, "
        f"Calculado: {aumento_calculado:.1f}%"
    )

    # Propriedade 3: Dezembro deve ter a maior demanda média mensal
    medias_mensais = resultado["medias_mensais"]
    demanda_dezembro = medias_mensais[12]["demanda_total"]

    # Verificar que dezembro tem a maior demanda
    maior_demanda_outros_meses = max(
        medias_mensais[mes]["demanda_total"] for mes in range(1, 12)
    )

    assert demanda_dezembro > maior_demanda_outros_meses, (
        f"Dezembro não tem a maior demanda. "
        f"Dezembro: {demanda_dezembro}, "
        f"Maior outros meses: {maior_demanda_outros_meses}"
    )

    # Propriedade 4: A diferença entre dezembro e outros meses deve ser significativa
    diferenca_relativa = (demanda_dezembro / maior_demanda_outros_meses) - 1
    assert diferenca_relativa >= 0.5, (  # Pelo menos 50% maior
        f"Diferença insuficiente entre dezembro e outros meses. "
        f"Diferença relativa: {diferenca_relativa:.2f}"
    )

    # Propriedade 5: A estrutura do resultado deve estar completa
    assert "pico_dezembro_detectado" in resultado
    assert "medias_mensais" in resultado
    assert "dezembro_vs_media_geral" in resultado
    assert "dezembro_por_ano" in resultado

    # Propriedade 6: Todas as médias mensais devem ser positivas
    for mes in range(1, 13):
        assert medias_mensais[mes]["demanda_total"] > 0
        assert medias_mensais[mes]["receita_total"] > 0
        assert medias_mensais[mes]["custo_total"] > 0


@given(
    anos=st.lists(
        st.integers(min_value=2019, max_value=2025), min_size=2, max_size=4, unique=True
    ),
    demanda_base=st.integers(min_value=800, max_value=1500),
    variacao_uniforme=st.floats(min_value=0.9, max_value=1.1),
)
@settings(max_examples=50, deadline=None)
def test_property_sem_picos_sazonais(anos, demanda_base, variacao_uniforme):
    """
    Propriedade complementar: Para dados sem picos sazonais significativos,
    o sistema não deve detectar picos em dezembro.
    """
    # Gerar dados sintéticos sem pico em dezembro
    dados_teste = []

    for ano in sorted(anos):
        for mes in range(1, 13):
            for dia in range(1, 16):  # 15 dias por mês
                try:
                    data = datetime(ano, mes, dia)
                except ValueError:
                    continue

                # Variação uniforme para todos os meses
                variacao = np.random.uniform(
                    variacao_uniforme * 0.95, variacao_uniforme * 1.05
                )
                demanda = int(demanda_base * variacao)
                receita = demanda * 20.0
                custo = demanda * 0.8

                dados_teste.append(
                    {
                        "data": data,
                        "demanda_total": demanda,
                        "receita_total": receita,
                        "custo_total": custo,
                    }
                )

    # Criar DataFrame
    df_teste = pd.DataFrame(dados_teste)

    # Executar análise
    resultado = detectar_picos_dezembro(df_teste)

    # Propriedade: Sem pico artificial, não deve detectar pico significativo
    aumento_percentual = abs(
        resultado["dezembro_vs_media_geral"]["aumento_demanda_percentual"]
    )

    # Com variação uniforme, o aumento não deve ser maior que 20%
    assert aumento_percentual < 20, (
        f"Pico falso detectado em dados uniformes. "
        f"Aumento: {aumento_percentual:.1f}%"
    )


def test_manual_deteccao_picos():
    """Teste manual para verificar a detecção de picos sazonais."""
    # Criar dados de teste com pico em dezembro
    dados_teste = []
    for ano in [2020, 2021, 2022]:
        for mes in range(1, 13):
            for dia in range(1, 16):
                try:
                    data = datetime(ano, mes, dia)
                except ValueError:
                    continue

                if mes == 12:
                    demanda = 2500  # Pico em dezembro
                else:
                    demanda = 1000  # Demanda normal

                receita = demanda * 20.0
                custo = demanda * 0.8

                dados_teste.append(
                    {
                        "data": data,
                        "demanda_total": demanda,
                        "receita_total": receita,
                        "custo_total": custo,
                    }
                )

    df_teste = pd.DataFrame(dados_teste)
    resultado = detectar_picos_dezembro(df_teste)

    # Verificar se o pico foi detectado
    assert resultado["pico_dezembro_detectado"] == True
    assert resultado["dezembro_vs_media_geral"]["aumento_demanda_percentual"] > 100

    return resultado


if __name__ == "__main__":
    # Executar teste manual
    print("Executando teste manual para detecção de picos sazonais...")

    try:
        resultado = test_manual_deteccao_picos()
        print("✓ Teste manual passou")
        print(f"  - Pico detectado: {resultado['pico_dezembro_detectado']}")
        print(
            f"  - Aumento em dezembro: {resultado['dezembro_vs_media_geral']['aumento_demanda_percentual']:.1f}%"
        )

        print("\n🎉 Teste manual executado com sucesso!")
        print(
            "Execute 'python -m pytest test_deteccao_picos_sazonais.py -v' para executar os testes de propriedade completos."
        )

    except Exception as e:
        print(f"❌ Erro no teste manual: {e}")
        raise
