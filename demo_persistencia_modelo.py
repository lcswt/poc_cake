"""
Demonstração das funcionalidades de persistência de modelos.

Este script demonstra como usar o novo sistema de versionamento
e validação de integridade para modelos.
"""

import os
import sys
import tempfile
import shutil
from datetime import datetime

# Adicionar scripts ao path
sys.path.append("scripts")

from persistencia_modelo import GerenciadorPersistenciaModelo
from treinamento_modelo import TreinadorModeloXGBoost


def demonstrar_persistencia_basica():
    """Demonstra funcionalidades básicas de persistência."""
    print("=== DEMONSTRAÇÃO DE PERSISTÊNCIA DE MODELOS ===\n")

    # Criar diretório temporário para demonstração
    temp_dir = tempfile.mkdtemp()
    print(f"Usando diretório temporário: {temp_dir}")

    try:
        # Criar gerenciador de persistência
        gerenciador = GerenciadorPersistenciaModelo(temp_dir)

        # Simular dados de um modelo treinado (com modelo real para demonstração)
        import xgboost as xgb
        import numpy as np

        # Criar modelo simples para demonstração
        X_demo = np.random.rand(50, 3)
        y_demo = np.random.rand(50)
        modelo_demo = xgb.XGBRegressor(n_estimators=10, random_state=42)
        modelo_demo.fit(X_demo, y_demo)

        dados_modelo_exemplo = {
            "modelo": modelo_demo,
            "features_utilizadas": ["feature_1", "feature_2", "feature_3"],
            "hiperparametros": {
                "n_estimators": 10,
                "learning_rate": 0.3,
                "random_state": 42,
            },
            "metricas_avaliacao": {"rmse_test": 0.45, "mae_test": 0.32},
            "data_treinamento": datetime.now().isoformat(),
        }

        print("1. Salvando modelo com versionamento...")
        caminho_modelo, id_versao = gerenciador.salvar_modelo_versionado(
            dados_modelo_exemplo, descricao="Modelo de demonstração"
        )
        print(f"   ✓ Modelo salvo: versão {id_versao}")
        print(f"   ✓ Arquivo: {os.path.basename(caminho_modelo)}")

        print("\n2. Listando versões disponíveis...")
        versoes = gerenciador.listar_todas_versoes()
        for versao in versoes:
            print(f"   - {versao['id_versao']}")
            print(f"     Data: {versao.get('data_criacao', 'N/A')}")
            print(f"     Validação: {'✓' if versao.get('validacao_passou') else '✗'}")

        print("\n3. Carregando modelo por versão...")
        dados_carregados = gerenciador.carregar_modelo_por_versao(id_versao)
        print(
            f"   ✓ Modelo carregado: {len(dados_carregados.get('features_utilizadas', []))} features"
        )
        print(
            f"   ✓ RMSE: {dados_carregados.get('metricas_avaliacao', {}).get('rmse_test', 'N/A')}"
        )

        print("\n4. Validando integridade de todas as versões...")
        resultado_validacao = gerenciador.validar_integridade_todas_versoes()
        print(f"   ✓ Total de versões: {resultado_validacao['total_versoes']}")
        print(f"   ✓ Versões válidas: {resultado_validacao['versoes_validas']}")
        print(f"   ✓ Versões inválidas: {resultado_validacao['versoes_invalidas']}")

        print("\n5. Salvando segunda versão...")
        # Criar segundo modelo para demonstração
        modelo_demo_v2 = xgb.XGBRegressor(n_estimators=15, random_state=42)
        modelo_demo_v2.fit(X_demo, y_demo)

        dados_modelo_v2 = {
            "modelo": modelo_demo_v2,
            "features_utilizadas": ["feature_1", "feature_2", "feature_3"],
            "hiperparametros": {
                "n_estimators": 15,
                "learning_rate": 0.3,
                "random_state": 42,
            },
            "metricas_avaliacao": {"rmse_test": 0.40, "mae_test": 0.28},
            "data_treinamento": datetime.now().isoformat(),
        }

        _, id_versao_v2 = gerenciador.salvar_modelo_versionado(
            dados_modelo_v2, descricao="Versão melhorada"
        )
        print(f"   ✓ Segunda versão salva: {id_versao_v2}")

        print("\n6. Carregando modelo mais recente...")
        dados_mais_recente = gerenciador.carregar_modelo_mais_recente()
        rmse_mais_recente = dados_mais_recente.get("metricas_avaliacao", {}).get(
            "rmse_test", "N/A"
        )
        print(f"   ✓ RMSE da versão mais recente: {rmse_mais_recente}")

        print("\n7. Exportando para produção...")
        caminho_producao = os.path.join(temp_dir, "modelo_producao.pkl")
        caminho_exportado = gerenciador.exportar_modelo_para_producao(
            id_versao_v2, caminho_producao
        )
        print(f"   ✓ Modelo exportado para: {os.path.basename(caminho_exportado)}")

        print("\n8. Limpando versões antigas...")
        removidas = gerenciador.limpar_versoes_antigas(manter_ultimas=1)
        print(f"   ✓ {removidas} versões antigas removidas")

        print("\n=== DEMONSTRAÇÃO CONCLUÍDA COM SUCESSO ===")

    except Exception as e:
        print(f"❌ Erro durante demonstração: {str(e)}")
        raise

    finally:
        # Limpar diretório temporário
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
            print(f"\nDiretório temporário removido: {temp_dir}")


def demonstrar_integracao_treinamento():
    """Demonstra integração com o módulo de treinamento."""
    print("\n=== DEMONSTRAÇÃO DE INTEGRAÇÃO COM TREINAMENTO ===\n")

    # Verificar se há dados para treinar
    if not os.path.exists("dados/gold/ml_features_completo.csv"):
        print("⚠ Dados de treinamento não encontrados.")
        print("   Execute o pipeline de processamento de dados primeiro.")
        return

    try:
        # Criar treinador
        treinador = TreinadorModeloXGBoost()

        print("1. Listando versões de modelos existentes...")
        versoes = treinador.listar_versoes_modelo()
        print(f"   ✓ {len(versoes)} versões encontradas")

        if versoes:
            print("\n2. Carregando modelo mais recente...")
            dados_modelo = treinador.carregar_modelo_versionado()
            print(
                f"   ✓ Modelo carregado com {len(dados_modelo.get('features_utilizadas', []))} features"
            )

            print("\n3. Validando integridade dos modelos...")
            resultado = treinador.validar_integridade_modelos()
            print(
                f"   ✓ {resultado['versoes_validas']}/{resultado['total_versoes']} versões válidas"
            )
        else:
            print("   ℹ Nenhuma versão encontrada. Execute o treinamento primeiro.")

        print("\n=== INTEGRAÇÃO DEMONSTRADA COM SUCESSO ===")

    except Exception as e:
        print(f"❌ Erro durante demonstração de integração: {str(e)}")


def main():
    """
    Função principal para demonstrar o sistema de persistência de modelos.

    Executa demonstrações básicas e de integração do sistema de persistência,
    mostrando como salvar, carregar e gerenciar modelos de machine learning.
    """
    print("DEMONSTRAÇÃO DO SISTEMA DE PERSISTÊNCIA DE MODELOS")
    print("=" * 60)

    # Demonstração básica
    demonstrar_persistencia_basica()

    # Demonstração de integração
    demonstrar_integracao_treinamento()

    print("\n" + "=" * 60)
    print("TODAS AS DEMONSTRAÇÕES CONCLUÍDAS!")
    print("\nFuncionalidades implementadas:")
    print("✓ Versionamento automático de modelos")
    print("✓ Validação de integridade (checksum + funcional)")
    print("✓ Listagem e gerenciamento de versões")
    print("✓ Exportação para produção")
    print("✓ Limpeza de versões antigas")
    print("✓ Integração com módulo de treinamento")
    print("✓ Integração com gerador de previsões")


if __name__ == "__main__":
    main()
