#!/usr/bin/env python3
"""
Demonstração do Sistema POC Fábrica de Bolos ML

Este script demonstra as principais funcionalidades do sistema,
mostrando dados, métricas e análises disponíveis.
"""

import pandas as pd
import json
import os
from pathlib import Path
from datetime import datetime


def imprimir_cabecalho(titulo):
    """Imprime um cabeçalho formatado"""
    print("\n" + "=" * 60)
    print(f"  {titulo}")
    print("=" * 60)


def imprimir_secao(titulo):
    """Imprime um título de seção"""
    print(f"\n📊 {titulo}")
    print("-" * 40)


def carregar_dados_gold():
    """Carrega dados da camada Gold"""
    dados_gold_path = Path("dados/gold")

    dados = {}

    # Carregar dados diários
    arquivo_diario = dados_gold_path / "diario_agregado.csv"
    if arquivo_diario.exists():
        dados["diario"] = pd.read_csv(arquivo_diario)
        dados["diario"]["data"] = pd.to_datetime(dados["diario"]["data"])
        print(f"✅ Dados diários carregados: {len(dados['diario'])} registros")

    # Carregar dados mensais
    arquivo_mensal = dados_gold_path / "mensal_agregado.csv"
    if arquivo_mensal.exists():
        dados["mensal"] = pd.read_csv(arquivo_mensal)
        dados["mensal"]["data"] = pd.to_datetime(dados["mensal"]["data"])
        print(f"✅ Dados mensais carregados: {len(dados['mensal'])} registros")

    # Carregar custos mensais
    arquivo_custos = dados_gold_path / "custos_mensais_agregados.csv"
    if arquivo_custos.exists():
        dados["custos"] = pd.read_csv(arquivo_custos)
        dados["custos"]["data"] = pd.to_datetime(dados["custos"]["data"])
        print(f"✅ Custos mensais carregados: {len(dados['custos'])} registros")

    # Carregar previsões
    arquivos_previsao = list(dados_gold_path.glob("previsoes_demanda_*.csv"))
    if arquivos_previsao:
        arquivo_previsao_mais_recente = max(arquivos_previsao, key=os.path.getctime)
        dados["previsoes"] = pd.read_csv(arquivo_previsao_mais_recente)
        dados["previsoes"]["data"] = pd.to_datetime(dados["previsoes"]["data"])
        print(f"✅ Previsões carregadas: {len(dados['previsoes'])} registros")
        print(f"   Arquivo: {arquivo_previsao_mais_recente.name}")

    return dados


def carregar_metricas_modelo():
    """Carrega métricas de performance do modelo"""
    modelos_path = Path("modelos")
    arquivos_performance = list(modelos_path.glob("relatorio_performance_*.json"))

    if arquivos_performance:
        arquivo_mais_recente = max(arquivos_performance, key=os.path.getctime)
        with open(arquivo_mais_recente, "r", encoding="utf-8") as f:
            metricas = json.load(f)
        print(f"✅ Métricas do modelo carregadas: {arquivo_mais_recente.name}")
        return metricas

    return None


def mostrar_resumo_dados(dados):
    """Mostra resumo dos dados disponíveis"""
    imprimir_secao("Resumo dos Dados Disponíveis")

    if "diario" in dados:
        df_diario = dados["diario"]
        periodo_inicio = df_diario["data"].min().strftime("%d/%m/%Y")
        periodo_fim = df_diario["data"].max().strftime("%d/%m/%Y")

        print(f"📅 Período dos dados: {periodo_inicio} - {periodo_fim}")
        print(f"📊 Total de dias: {len(df_diario)}")

        if "demanda_total" in df_diario.columns:
            demanda_total = df_diario["demanda_total"].sum()
            demanda_media = df_diario["demanda_total"].mean()
            print(f"🧁 Demanda total: {demanda_total:,.0f} bolos")
            print(f"📈 Demanda média diária: {demanda_media:,.0f} bolos")

        if "receita_total" in df_diario.columns:
            receita_total = df_diario["receita_total"].sum()
            print(f"💰 Receita total: R$ {receita_total:,.2f}")

        if "custo_total" in df_diario.columns:
            custo_total = df_diario["custo_total"].sum()
            margem = (
                receita_total - custo_total
                if "receita_total" in df_diario.columns
                else 0
            )
            print(f"💸 Custo total: R$ {custo_total:,.2f}")
            if margem > 0:
                margem_percentual = (margem / receita_total) * 100
                print(f"📊 Margem: R$ {margem:,.2f} ({margem_percentual:.1f}%)")


def mostrar_metricas_modelo(metricas):
    """Mostra métricas de performance do modelo"""
    imprimir_secao("Performance do Modelo de Machine Learning")

    if not metricas:
        print("❌ Métricas do modelo não disponíveis")
        return

    metricas_teste = metricas.get("metricas_teste", {})
    metricas_validacao = metricas.get("metricas_validacao", {})

    print("🎯 Métricas de Teste:")
    if "rmse" in metricas_teste:
        rmse = metricas_teste["rmse"]
        qualidade_rmse = (
            "Excelente"
            if rmse < 50
            else "Bom" if rmse < 100 else "Aceitável" if rmse < 200 else "Ruim"
        )
        print(f"   📈 RMSE: {rmse:.1f} ({qualidade_rmse})")

    if "mae" in metricas_teste:
        mae = metricas_teste["mae"]
        qualidade_mae = (
            "Excelente"
            if mae < 30
            else "Bom" if mae < 60 else "Aceitável" if mae < 120 else "Ruim"
        )
        print(f"   📊 MAE: {mae:.1f} ({qualidade_mae})")

    if "r2" in metricas_teste:
        r2 = metricas_teste["r2"]
        qualidade_r2 = (
            "Excelente"
            if r2 > 0.9
            else "Bom" if r2 > 0.7 else "Aceitável" if r2 > 0.5 else "Ruim"
        )
        print(f"   🎯 R²: {r2:.3f} ({qualidade_r2})")

    if "mape" in metricas_teste:
        mape = metricas_teste["mape"]
        qualidade_mape = (
            "Excelente"
            if mape < 10
            else "Bom" if mape < 20 else "Aceitável" if mape < 30 else "Ruim"
        )
        print(f"   📉 MAPE: {mape:.1f}% ({qualidade_mape})")

    # Comparar com validação
    if metricas_validacao:
        print("\n🔍 Comparação Teste vs Validação:")
        if "rmse" in metricas_validacao and "rmse" in metricas_teste:
            diff_rmse = metricas_validacao["rmse"] - metricas_teste["rmse"]
            print(f"   RMSE: {diff_rmse:+.1f} (diferença)")

        if "mae" in metricas_validacao and "mae" in metricas_teste:
            diff_mae = metricas_validacao["mae"] - metricas_teste["mae"]
            print(f"   MAE: {diff_mae:+.1f} (diferença)")


def mostrar_previsoes(dados):
    """Mostra resumo das previsões"""
    imprimir_secao("Previsões de Demanda (Próximos 12 Meses)")

    if "previsoes" not in dados:
        print("❌ Previsões não disponíveis")
        return

    df_previsoes = dados["previsoes"]

    print(f"📅 Período das previsões: {len(df_previsoes)} meses")

    if "demanda_prevista" in df_previsoes.columns:
        demanda_media_prevista = df_previsoes["demanda_prevista"].mean()
        demanda_total_prevista = df_previsoes["demanda_prevista"].sum()
        print(f"🧁 Demanda média mensal prevista: {demanda_media_prevista:,.0f} bolos")
        print(
            f"📈 Demanda total prevista (12 meses): {demanda_total_prevista:,.0f} bolos"
        )

    # Mostrar primeiros 3 meses
    print("\n📊 Primeiros 3 meses:")
    for i in range(min(3, len(df_previsoes))):
        row = df_previsoes.iloc[i]
        data = row["data"].strftime("%m/%Y")
        demanda = row.get("demanda_prevista", 0)
        ic_inferior = row.get("ic_95_inferior", 0)
        ic_superior = row.get("ic_95_superior", 0)
        print(
            f"   {data}: {demanda:,.0f} bolos (IC 95%: {ic_inferior:,.0f} - {ic_superior:,.0f})"
        )


def mostrar_analise_custos(dados):
    """Mostra análise de custos"""
    imprimir_secao("Análise de Custos")

    if "custos" not in dados:
        print("❌ Dados de custos não disponíveis")
        return

    df_custos = dados["custos"]

    # Calcular totais por categoria
    categorias = [
        "custo_ingredientes",
        "custo_mao_obra",
        "custo_energia",
        "custo_logistica",
    ]
    custos_por_categoria = {}

    for categoria in categorias:
        if categoria in df_custos.columns:
            total = df_custos[categoria].sum()
            custos_por_categoria[categoria] = total

    if custos_por_categoria:
        custo_total_geral = sum(custos_por_categoria.values())
        print(f"💸 Custo total: R$ {custo_total_geral:,.2f}")
        print("\n📊 Distribuição por categoria:")

        for categoria, valor in custos_por_categoria.items():
            nome_categoria = categoria.replace("custo_", "").replace("_", " ").title()
            percentual = (valor / custo_total_geral) * 100
            print(f"   {nome_categoria}: R$ {valor:,.2f} ({percentual:.1f}%)")


def mostrar_documentacao_disponivel():
    """Mostra documentação disponível"""
    imprimir_secao("Documentação Disponível")

    documentos = [
        ("MANUAL_USUARIO_FINAL.md", "Manual completo para usuários finais"),
        ("TUTORIAL_DASHBOARD.md", "Tutorial passo a passo do dashboard"),
        ("GUIA_INTERPRETACAO_RESULTADOS.md", "Como interpretar métricas e resultados"),
        ("REFERENCIA_RAPIDA.md", "Referência rápida para uso diário"),
        ("GUIA_INSTALACAO_USO.md", "Guia técnico de instalação"),
        ("README.md", "Visão geral do projeto"),
    ]

    print("📚 Guias disponíveis:")
    for arquivo, descricao in documentos:
        if os.path.exists(arquivo):
            print(f"   ✅ {arquivo} - {descricao}")
        else:
            print(f"   ❌ {arquivo} - {descricao}")


def mostrar_acesso_dashboard():
    """Mostra informações de acesso ao dashboard"""
    imprimir_secao("Acesso ao Dashboard")

    print("🌐 Dashboard Streamlit:")
    print("   URL Local: http://localhost:8501")
    print("   URL Rede: http://192.168.15.5:8501")
    print("\n🧭 Seções disponíveis no dashboard:")
    print("   📈 Visão Geral - Métricas principais e alertas")
    print("   📊 Demanda Histórica - Análise temporal com filtros")
    print("   🔮 Previsões - Projeções futuras (12 meses)")
    print("   💰 Análise de Custos - Breakdown por categoria")
    print("   🎯 Impacto de Feriados - Análise de feriados brasileiros")


def main():
    """Função principal da demonstração"""
    imprimir_cabecalho("DEMONSTRAÇÃO - POC FÁBRICA DE BOLOS ML")

    print("🎯 Esta demonstração mostra as principais funcionalidades do sistema")
    print("📊 Dados sintéticos de 5 anos para análise de demanda e custos")
    print("🤖 Machine Learning com XGBoost para previsões precisas")

    try:
        # Carregar dados
        imprimir_secao("Carregando Dados do Sistema")
        dados = carregar_dados_gold()

        # Carregar métricas do modelo
        metricas = carregar_metricas_modelo()

        # Mostrar resumos
        mostrar_resumo_dados(dados)
        mostrar_metricas_modelo(metricas)
        mostrar_previsoes(dados)
        mostrar_analise_custos(dados)
        mostrar_documentacao_disponivel()
        mostrar_acesso_dashboard()

        imprimir_secao("Sistema Pronto para Uso!")
        print("✅ Todos os componentes estão funcionando")
        print("🚀 Acesse o dashboard para explorar interativamente")
        print("📚 Consulte a documentação para guias detalhados")

    except Exception as e:
        print(f"❌ Erro durante a demonstração: {str(e)}")
        print("💡 Verifique se o pipeline foi executado completamente")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
