#!/usr/bin/env python3
"""
Teste simples para verificar se o dashboard de custos funciona corretamente
"""

import sys

sys.path.append(".")

from app.dashboard_streamlit import DashboardFabricaBolos
import pandas as pd
from pathlib import Path


def test_dashboard_custos():
    """Testa as funcionalidades de visualização de custos do dashboard"""
    print("🧪 Iniciando teste do dashboard de custos...")

    # Criar instância do dashboard
    dashboard = DashboardFabricaBolos()
    print("✅ Dashboard instanciado com sucesso")

    # Verificar se os dados de custos existem
    custos_mensais_file = Path("dados/gold/custos_mensais_agregados.csv")
    if not custos_mensais_file.exists():
        print("❌ Arquivo de custos mensais não encontrado")
        return False

    # Carregar dados de custos
    dashboard.custos_mensais = pd.read_csv(custos_mensais_file)
    dashboard.custos_mensais["data"] = pd.to_datetime(dashboard.custos_mensais["data"])
    dashboard.dados_carregados = True
    print(f"✅ Dados de custos carregados: {len(dashboard.custos_mensais)} registros")

    # Testar métodos de visualização
    custos_filtrados = dashboard.custos_mensais.head(12)

    try:
        # Teste 1: Gráfico de custos por categoria
        fig1 = dashboard._criar_grafico_custos_categoria(custos_filtrados, None, False)
        assert fig1 is not None, "Gráfico de custos por categoria não foi criado"
        print("✅ Gráfico de custos por categoria: OK")

        # Teste 2: Gráfico de pizza
        fig2 = dashboard._criar_grafico_pizza_custos(custos_filtrados)
        assert fig2 is not None, "Gráfico de pizza não foi criado"
        print("✅ Gráfico de pizza: OK")

        # Teste 3: Gráfico de barras empilhadas
        fig3 = dashboard._criar_grafico_barras_custos(custos_filtrados)
        assert fig3 is not None, "Gráfico de barras não foi criado"
        print("✅ Gráfico de barras empilhadas: OK")

        # Teste 4: Gráfico de tendência
        fig4 = dashboard._criar_grafico_tendencia_custos_total(custos_filtrados)
        assert fig4 is not None, "Gráfico de tendência não foi criado"
        print("✅ Gráfico de tendência: OK")

        # Teste 5: Gráfico de participação
        fig5 = dashboard._criar_grafico_participacao_custos(custos_filtrados)
        assert fig5 is not None, "Gráfico de participação não foi criado"
        print("✅ Gráfico de participação: OK")

        # Teste 6: Tabela detalhada
        tabela = dashboard._criar_tabela_custos_detalhada(custos_filtrados)
        assert tabela is not None and len(tabela) > 0, "Tabela detalhada não foi criada"
        print(f"✅ Tabela detalhada: OK ({len(tabela)} linhas)")

        # Teste 7: Carregamento de estimativas (opcional)
        estimativas = dashboard._carregar_estimativas_custos_futuros()
        if estimativas:
            print("✅ Estimativas de custos carregadas: OK")
        else:
            print("⚠️ Estimativas de custos não disponíveis (opcional)")

        print("🎉 Todos os testes passaram com sucesso!")
        return True

    except Exception as e:
        print(f"❌ Erro durante os testes: {str(e)}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_dashboard_custos()
    sys.exit(0 if success else 1)
