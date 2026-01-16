"""
Testes para o módulo de análise sazonal.
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import sys

# Adicionar o diretório scripts ao path
sys.path.append("scripts")

from analise_sazonal import (
    detectar_picos_dezembro,
    identificar_padroes_mensais,
    identificar_padroes_trimestrais,
    comparar_com_medias_historicas,
    executar_analise_sazonal_completa,
)


def test_detectar_picos_dezembro():
    """Testa a detecção de picos de demanda em dezembro."""
    # Criar dados de teste com pico em dezembro
    dados_teste = []
    for ano in [2019, 2020, 2021]:
        for mes in range(1, 13):
            for dia in range(1, 29):  # Usar 28 dias para simplificar
                data = datetime(ano, mes, dia)
                # Demanda normal: 1000, dezembro: 3000 (300% de aumento)
                demanda = 3000 if mes == 12 else 1000
                receita = demanda * 20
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
    assert resultado["medias_mensais"][12]["demanda_total"] == 3000
    assert resultado["medias_mensais"][1]["demanda_total"] == 1000


def test_identificar_padroes_mensais():
    """Testa a identificação de padrões mensais."""
    # Criar dados de teste com padrões mensais
    dados_teste = []
    for ano in [2019, 2020]:
        for mes in range(1, 13):
            for dia in range(1, 29):
                data = datetime(ano, mes, dia)
                # Padrão: demanda cresce ao longo do ano
                demanda = 1000 + (mes * 100)
                receita = demanda * 20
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
    resultado = identificar_padroes_mensais(df_teste)

    # Verificar padrões
    assert len(resultado["ranking_meses_por_demanda"]) == 12
    assert (
        resultado["ranking_meses_por_demanda"][12]
        > resultado["ranking_meses_por_demanda"][1]
    )
    assert 12 in resultado["meses_alta_demanda"]
    assert 1 in resultado["meses_baixa_demanda"]


def test_identificar_padroes_trimestrais():
    """Testa a identificação de padrões trimestrais."""
    # Criar dados de teste
    dados_teste = []
    for ano in [2019, 2020]:
        for mes in range(1, 13):
            for dia in range(1, 29):
                data = datetime(ano, mes, dia)
                # Q4 tem demanda maior
                trimestre = (mes - 1) // 3 + 1
                demanda = 2000 if trimestre == 4 else 1000
                receita = demanda * 20
                custo = demanda * 0.8

                dados_teste.append(
                    {
                        "data": data,
                        "demanda_total": demanda,
                        "receita_total": receita,
                        "custo_total": custo,
                        "margem": receita - custo,
                    }
                )

    df_teste = pd.DataFrame(dados_teste)
    resultado = identificar_padroes_trimestrais(df_teste)

    # Verificar que Q4 é o trimestre de pico
    assert resultado["trimestre_pico_demanda"] == 4
    assert (
        resultado["demanda_media_por_trimestre"][4]
        > resultado["demanda_media_por_trimestre"][1]
    )


def test_comparar_com_medias_historicas():
    """Testa a comparação com médias históricas."""
    # Criar dados de teste com tendência crescente
    dados_teste = []
    for ano in [2019, 2020, 2021]:
        for mes in range(1, 13):
            for dia in range(1, 29):
                data = datetime(ano, mes, dia)
                # Demanda cresce 10% por ano
                demanda = 1000 * (1.1 ** (ano - 2019))
                receita = demanda * 20
                custo = demanda * 0.8
                margem = receita - custo

                dados_teste.append(
                    {
                        "data": data,
                        "demanda_total": demanda,
                        "receita_total": receita,
                        "custo_total": custo,
                        "margem": margem,
                    }
                )

    df_teste = pd.DataFrame(dados_teste)
    resultado = comparar_com_medias_historicas(df_teste)

    # Verificar tendência crescente
    assert resultado["tendencia_temporal"]["tendencia"] == "crescente"
    assert resultado["tendencia_temporal"]["correlacao_demanda_tempo"] > 0.5
    assert len(resultado["medias_anuais"]) == 3


def test_executar_analise_sazonal_completa():
    """Testa a execução da análise sazonal completa com dados reais."""
    # Verificar se o arquivo de dados existe
    caminho_dados = "dados/gold/diario_agregado.csv"
    if not os.path.exists(caminho_dados):
        pytest.skip("Arquivo de dados não encontrado")

    resultado = executar_analise_sazonal_completa(caminho_dados)

    # Verificar estrutura do resultado
    assert "analise_picos_dezembro" in resultado
    assert "padroes_mensais" in resultado
    assert "padroes_trimestrais" in resultado
    assert "comparacao_historica" in resultado
    assert "resumo_executivo" in resultado

    # Verificar resumo executivo
    resumo = resultado["resumo_executivo"]
    assert "pico_dezembro_confirmado" in resumo
    assert "aumento_demanda_dezembro" in resumo
    assert "mes_maior_demanda" in resumo
    assert "trimestre_pico" in resumo
    assert "tendencia_geral" in resumo
    assert "correlacao_tempo" in resumo


if __name__ == "__main__":
    # Executar testes
    print("Executando testes do módulo de análise sazonal...")

    try:
        test_detectar_picos_dezembro()
        print("✓ Teste de detecção de picos em dezembro passou")

        test_identificar_padroes_mensais()
        print("✓ Teste de padrões mensais passou")

        test_identificar_padroes_trimestrais()
        print("✓ Teste de padrões trimestrais passou")

        test_comparar_com_medias_historicas()
        print("✓ Teste de comparação histórica passou")

        test_executar_analise_sazonal_completa()
        print("✓ Teste de análise completa passou")

        print("\n🎉 Todos os testes passaram!")

    except Exception as e:
        print(f"❌ Erro nos testes: {e}")
        raise
