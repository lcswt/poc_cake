#!/usr/bin/env python3
"""
Gerador de Dados de Teste para Validação - POC Fábrica de Bolos ML

Este script gera dados mínimos para permitir a validação do sistema.
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import CAMINHOS


def gerar_dados_teste_bronze():
    """Gera dados de teste para a camada Bronze."""
    print("🔄 Gerando dados de teste para camada Bronze...")

    # Criar diretórios se não existirem
    os.makedirs(CAMINHOS["dados_bronze"], exist_ok=True)

    # Gerar dados de vendas (30 dias de teste)
    data_inicio = datetime(2023, 1, 1)
    datas = [data_inicio + timedelta(days=i) for i in range(30)]

    vendas_data = []
    for data in datas:
        for tipo_bolo in ["chocolate", "baunilha", "morango"]:
            vendas_data.append(
                {
                    "data": data.strftime("%Y-%m-%d"),
                    "tipo_bolo": tipo_bolo,
                    "quantidade_vendida": np.random.randint(50, 200),
                    "preco_unitario": np.random.uniform(15.0, 25.0),
                }
            )

    df_vendas = pd.DataFrame(vendas_data)
    caminho_vendas = os.path.join(CAMINHOS["dados_bronze"], "vendas_diarias.csv")
    df_vendas.to_csv(caminho_vendas, index=False)
    print(f"✅ Vendas: {len(df_vendas)} registros salvos em {caminho_vendas}")

    # Gerar dados de custos
    custos_data = []
    for data in datas:
        custos_data.append(
            {
                "data": data.strftime("%Y-%m-%d"),
                "custo_ingredientes": np.random.uniform(500, 1000),
                "custo_mao_obra": np.random.uniform(300, 600),
                "custo_energia": np.random.uniform(100, 200),
                "custo_logistica": np.random.uniform(50, 150),
            }
        )

    df_custos = pd.DataFrame(custos_data)
    caminho_custos = os.path.join(CAMINHOS["dados_bronze"], "custos_producao.csv")
    df_custos.to_csv(caminho_custos, index=False)
    print(f"✅ Custos: {len(df_custos)} registros salvos em {caminho_custos}")

    return caminho_vendas, caminho_custos


def gerar_dados_teste_silver():
    """Gera dados de teste para a camada Silver."""
    print("🔄 Gerando dados de teste para camada Silver...")

    # Criar diretórios se não existirem
    os.makedirs(CAMINHOS["dados_silver"], exist_ok=True)

    # Carregar dados bronze
    vendas_bronze = pd.read_csv(
        os.path.join(CAMINHOS["dados_bronze"], "vendas_diarias.csv")
    )
    custos_bronze = pd.read_csv(
        os.path.join(CAMINHOS["dados_bronze"], "custos_producao.csv")
    )

    # Enriquecer vendas
    vendas_bronze["data"] = pd.to_datetime(vendas_bronze["data"])
    vendas_bronze["receita_total"] = (
        vendas_bronze["quantidade_vendida"] * vendas_bronze["preco_unitario"]
    )
    vendas_bronze["dia_semana"] = vendas_bronze["data"].dt.dayofweek
    vendas_bronze["mes"] = vendas_bronze["data"].dt.month
    vendas_bronze["ano"] = vendas_bronze["data"].dt.year
    vendas_bronze["eh_feriado"] = False  # Simplificado para teste
    vendas_bronze["eh_fim_semana"] = vendas_bronze["dia_semana"].isin([5, 6])

    caminho_vendas_silver = os.path.join(
        CAMINHOS["dados_silver"], "vendas_enriquecidas.csv"
    )
    vendas_bronze.to_csv(caminho_vendas_silver, index=False)
    print(f"✅ Vendas enriquecidas: {len(vendas_bronze)} registros salvos")

    # Enriquecer custos
    custos_bronze["data"] = pd.to_datetime(custos_bronze["data"])
    custos_bronze["custo_total"] = (
        custos_bronze["custo_ingredientes"]
        + custos_bronze["custo_mao_obra"]
        + custos_bronze["custo_energia"]
        + custos_bronze["custo_logistica"]
    )
    custos_bronze["dia_semana"] = custos_bronze["data"].dt.dayofweek
    custos_bronze["mes"] = custos_bronze["data"].dt.month
    custos_bronze["ano"] = custos_bronze["data"].dt.year

    caminho_custos_silver = os.path.join(
        CAMINHOS["dados_silver"], "custos_enriquecidos.csv"
    )
    custos_bronze.to_csv(caminho_custos_silver, index=False)
    print(f"✅ Custos enriquecidos: {len(custos_bronze)} registros salvos")

    return caminho_vendas_silver, caminho_custos_silver


def gerar_dados_teste_gold():
    """Gera dados de teste para a camada Gold."""
    print("🔄 Gerando dados de teste para camada Gold...")

    # Criar diretórios se não existirem
    os.makedirs(CAMINHOS["dados_gold"], exist_ok=True)

    # Carregar dados silver
    vendas_silver = pd.read_csv(
        os.path.join(CAMINHOS["dados_silver"], "vendas_enriquecidas.csv")
    )
    custos_silver = pd.read_csv(
        os.path.join(CAMINHOS["dados_silver"], "custos_enriquecidos.csv")
    )

    # Converter datas
    vendas_silver["data"] = pd.to_datetime(vendas_silver["data"])
    custos_silver["data"] = pd.to_datetime(custos_silver["data"])

    # Agregação diária
    vendas_diario = (
        vendas_silver.groupby("data")
        .agg({"quantidade_vendida": "sum", "receita_total": "sum"})
        .reset_index()
    )
    vendas_diario.rename(columns={"quantidade_vendida": "demanda_total"}, inplace=True)

    custos_diario = (
        custos_silver.groupby("data").agg({"custo_total": "sum"}).reset_index()
    )

    # Juntar vendas e custos
    diario_agregado = pd.merge(vendas_diario, custos_diario, on="data", how="outer")
    diario_agregado["margem"] = (
        diario_agregado["receita_total"] - diario_agregado["custo_total"]
    )

    caminho_diario = os.path.join(CAMINHOS["dados_gold"], "diario_agregado.csv")
    diario_agregado.to_csv(caminho_diario, index=False)
    print(f"✅ Dados diários: {len(diario_agregado)} registros salvos")

    # Agregação mensal
    diario_agregado["mes_ano"] = diario_agregado["data"].dt.to_period("M")
    mensal_agregado = (
        diario_agregado.groupby("mes_ano")
        .agg(
            {
                "demanda_total": "sum",
                "receita_total": "sum",
                "custo_total": "sum",
                "margem": "sum",
            }
        )
        .reset_index()
    )
    mensal_agregado["data"] = mensal_agregado["mes_ano"].dt.start_time
    mensal_agregado.drop("mes_ano", axis=1, inplace=True)

    caminho_mensal = os.path.join(CAMINHOS["dados_gold"], "mensal_agregado.csv")
    mensal_agregado.to_csv(caminho_mensal, index=False)
    print(f"✅ Dados mensais: {len(mensal_agregado)} registros salvos")

    # Features para ML
    ml_features = diario_agregado.copy()
    ml_features["dia_semana"] = ml_features["data"].dt.dayofweek
    ml_features["mes"] = ml_features["data"].dt.month
    ml_features["dia_ano"] = ml_features["data"].dt.dayofyear
    ml_features["eh_fim_semana"] = ml_features["dia_semana"].isin([5, 6])

    caminho_ml = os.path.join(
        CAMINHOS["dados_gold"], "ml_features_completo_agregado.csv"
    )
    ml_features.to_csv(caminho_ml, index=False)
    print(f"✅ Features ML: {len(ml_features)} registros salvos")

    # Custos mensais agregados
    custos_mensais = custos_silver.copy()
    custos_mensais["mes_ano"] = custos_mensais["data"].dt.to_period("M")
    custos_mensais_agg = (
        custos_mensais.groupby("mes_ano")
        .agg(
            {
                "custo_ingredientes": "sum",
                "custo_mao_obra": "sum",
                "custo_energia": "sum",
                "custo_logistica": "sum",
                "custo_total": "sum",
            }
        )
        .reset_index()
    )
    custos_mensais_agg["data"] = custos_mensais_agg["mes_ano"].dt.start_time
    custos_mensais_agg.drop("mes_ano", axis=1, inplace=True)

    caminho_custos_mensais = os.path.join(
        CAMINHOS["dados_gold"], "custos_mensais_agregados.csv"
    )
    custos_mensais_agg.to_csv(caminho_custos_mensais, index=False)
    print(f"✅ Custos mensais: {len(custos_mensais_agg)} registros salvos")

    return caminho_diario, caminho_mensal, caminho_ml, caminho_custos_mensais


def main():
    """Função principal."""
    print("🚀 GERANDO DADOS DE TESTE PARA VALIDAÇÃO")
    print("=" * 50)

    try:
        # Gerar dados Bronze
        gerar_dados_teste_bronze()

        # Gerar dados Silver
        gerar_dados_teste_silver()

        # Gerar dados Gold
        gerar_dados_teste_gold()

        print("\n✅ DADOS DE TESTE GERADOS COM SUCESSO!")
        print("Agora você pode executar a validação do sistema.")

    except Exception as e:
        print(f"\n❌ Erro ao gerar dados de teste: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
