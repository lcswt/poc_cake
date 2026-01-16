"""
Testes para o módulo de análise de padrões semanais.
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import json
from hypothesis import given, strategies as st, settings

from scripts.analise_padroes_semanais import (
    detectar_diferencas_fim_semana_dias_uteis,
    analisar_padroes_por_dia_semana,
    executar_analise_padroes_semanais_completa,
    converter_para_json_serializavel,
    salvar_analise_padroes_semanais,
)


@pytest.fixture
def dados_teste():
    """
    Cria dados de teste para análise de padrões semanais.
    """
    # Criar 4 semanas de dados (28 dias)
    datas = pd.date_range(start="2023-01-01", periods=28, freq="D")

    dados = []
    for i, data in enumerate(datas):
        dia_semana = data.weekday()  # 0=Segunda, 6=Domingo
        eh_fim_semana = dia_semana >= 5  # Sábado e Domingo

        # Simular maior demanda nos fins de semana
        if eh_fim_semana:
            demanda_base = 3000
            receita_base = 60000
            custo_base = 2500
        else:
            demanda_base = 2000
            receita_base = 40000
            custo_base = 2000

        # Adicionar variação aleatória
        np.random.seed(i)  # Para resultados reproduzíveis
        demanda = demanda_base + np.random.randint(-200, 200)
        receita = receita_base + np.random.randint(-5000, 5000)
        custo = custo_base + np.random.randint(-200, 200)
        margem = receita - custo

        dados.append(
            {
                "data": data,
                "demanda_total": demanda,
                "receita_total": receita,
                "custo_total": custo,
                "margem": margem,
                "margem_percentual": (margem / receita) * 100,
                "dia_semana": dia_semana,
                "eh_fim_semana": eh_fim_semana,
                "mes": data.month,
                "ano": data.year,
            }
        )

    return pd.DataFrame(dados)


def test_detectar_diferencas_fim_semana_dias_uteis(dados_teste):
    """
    Testa a detecção de diferenças entre fins de semana e dias úteis.
    """
    resultado = detectar_diferencas_fim_semana_dias_uteis(dados_teste)

    # Verificar estrutura do resultado
    assert "estatisticas_fim_semana" in resultado
    assert "estatisticas_dias_uteis" in resultado
    assert "diferencas_percentuais" in resultado
    assert "significancia_estatistica" in resultado
    assert "interpretacao" in resultado
    assert "timestamp_analise" in resultado

    # Verificar estatísticas básicas
    stats_fim_semana = resultado["estatisticas_fim_semana"]
    stats_dias_uteis = resultado["estatisticas_dias_uteis"]

    assert stats_fim_semana["demanda_media"] > 0
    assert stats_dias_uteis["demanda_media"] > 0
    assert stats_fim_semana["total_registros"] > 0
    assert stats_dias_uteis["total_registros"] > 0

    # Verificar diferenças percentuais
    diferencas = resultado["diferencas_percentuais"]
    assert "demanda" in diferencas
    assert "receita" in diferencas
    assert "custo" in diferencas
    assert "margem" in diferencas

    # Com os dados de teste, fim de semana deve ter maior demanda
    assert diferencas["demanda"] > 0  # Fim de semana tem mais demanda

    # Verificar significância estatística
    significancia = resultado["significancia_estatistica"]
    assert "demanda" in significancia
    assert "t_statistic" in significancia["demanda"]
    assert "p_value" in significancia["demanda"]
    assert "significativo" in significancia["demanda"]

    # Verificar interpretação
    interpretacao = resultado["interpretacao"]
    assert "fim_semana_maior_demanda" in interpretacao
    assert "diferenca_significativa" in interpretacao
    assert "magnitude_diferenca" in interpretacao
    assert interpretacao["fim_semana_maior_demanda"] == True


def test_analisar_padroes_por_dia_semana(dados_teste):
    """
    Testa a análise de padrões por dia da semana.
    """
    resultado = analisar_padroes_por_dia_semana(dados_teste)

    # Verificar estrutura do resultado
    assert "estatisticas_por_dia" in resultado
    assert "ranking_dias_por_demanda" in resultado
    assert "dia_maior_demanda" in resultado
    assert "dia_menor_demanda" in resultado
    assert "coeficiente_variacao_por_dia" in resultado
    assert "sazonalidade_semanal_percentual" in resultado
    assert "padroes_especificos" in resultado
    assert "timestamp_analise" in resultado

    # Verificar estatísticas por dia
    stats_por_dia = resultado["estatisticas_por_dia"]
    nomes_dias_esperados = [
        "Segunda-feira",
        "Terça-feira",
        "Quarta-feira",
        "Quinta-feira",
        "Sexta-feira",
        "Sábado",
        "Domingo",
    ]

    # Verificar se pelo menos alguns dias estão presentes
    dias_presentes = list(stats_por_dia.keys())
    assert len(dias_presentes) > 0

    # Verificar ranking
    ranking = resultado["ranking_dias_por_demanda"]
    assert len(ranking) > 0
    assert all(isinstance(v, (int, float)) for v in ranking.values())

    # Verificar padrões específicos
    padroes = resultado["padroes_especificos"]
    assert "demanda_media_fim_semana" in padroes
    assert "demanda_media_dias_uteis" in padroes
    assert "diferenca_fim_semana_dias_uteis_pct" in padroes
    assert "dias_acima_media_geral" in padroes
    assert "dias_abaixo_media_geral" in padroes

    # Com os dados de teste, fim de semana deve ter maior demanda
    assert padroes["demanda_media_fim_semana"] > padroes["demanda_media_dias_uteis"]
    assert padroes["diferenca_fim_semana_dias_uteis_pct"] > 0


def test_converter_para_json_serializavel():
    """
    Testa a conversão de objetos para tipos serializáveis em JSON.
    """
    # Testar diferentes tipos de dados
    dados_teste = {
        "int_numpy": np.int64(42),
        "float_numpy": np.float64(3.14),
        "bool_numpy": np.bool_(True),
        "dict_aninhado": {
            "lista": [np.int64(1), np.float64(2.5), np.bool_(False)],
            "valor": np.int64(100),
        },
        "string_normal": "teste",
        "int_normal": 123,
        "float_normal": 45.67,
        "bool_normal": True,
    }

    resultado = converter_para_json_serializavel(dados_teste)

    # Verificar se todos os tipos foram convertidos corretamente
    assert isinstance(resultado["int_numpy"], int)
    assert isinstance(resultado["float_numpy"], float)
    assert isinstance(resultado["bool_numpy"], bool)
    assert isinstance(resultado["dict_aninhado"]["lista"][0], int)
    assert isinstance(resultado["dict_aninhado"]["lista"][1], float)
    assert isinstance(resultado["dict_aninhado"]["lista"][2], bool)
    assert isinstance(resultado["dict_aninhado"]["valor"], int)

    # Verificar se pode ser serializado em JSON
    json_str = json.dumps(resultado)
    assert len(json_str) > 0


def test_salvar_analise_padroes_semanais(dados_teste, tmp_path):
    """
    Testa o salvamento da análise de padrões semanais.
    """
    # Executar análise
    resultado_analise = {
        "teste": "dados",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "valores_numpy": {"int": np.int64(42), "float": np.float64(3.14)},
    }

    # Salvar em arquivo temporário
    caminho_arquivo = tmp_path / "teste_analise_padroes_semanais.json"
    caminho_salvo = salvar_analise_padroes_semanais(
        resultado_analise, str(caminho_arquivo)
    )

    # Verificar se arquivo foi criado
    assert os.path.exists(caminho_salvo)
    assert caminho_salvo == str(caminho_arquivo)

    # Verificar conteúdo do arquivo
    with open(caminho_salvo, "r", encoding="utf-8") as f:
        dados_carregados = json.load(f)

    assert dados_carregados["teste"] == "dados"
    assert "timestamp" in dados_carregados
    assert isinstance(dados_carregados["valores_numpy"]["int"], int)
    assert isinstance(dados_carregados["valores_numpy"]["float"], float)


def test_executar_analise_padroes_semanais_completa():
    """
    Testa a execução completa da análise de padrões semanais com dados reais.
    """
    # Verificar se arquivo de dados existe
    caminho_dados = "dados/gold/diario_agregado.csv"
    if not os.path.exists(caminho_dados):
        pytest.skip(f"Arquivo de dados não encontrado: {caminho_dados}")

    # Executar análise completa
    resultado = executar_analise_padroes_semanais_completa(caminho_dados)

    # Verificar estrutura do resultado
    assert "analise_fim_semana_vs_dias_uteis" in resultado
    assert "padroes_por_dia_semana" in resultado
    assert "visualizacao" in resultado
    assert "resumo_executivo" in resultado
    assert "timestamp_analise" in resultado

    # Verificar resumo executivo
    resumo = resultado["resumo_executivo"]
    campos_esperados = [
        "diferenca_fim_semana_dias_uteis_pct",
        "diferenca_significativa",
        "dia_maior_demanda",
        "dia_menor_demanda",
        "fim_semana_maior_demanda",
        "magnitude_diferenca",
        "dias_acima_media",
        "dias_abaixo_media",
    ]

    for campo in campos_esperados:
        assert campo in resumo

    # Verificar tipos de dados
    assert isinstance(resumo["diferenca_fim_semana_dias_uteis_pct"], (int, float))
    assert isinstance(resumo["diferenca_significativa"], (bool, np.bool_))
    assert isinstance(resumo["dia_maior_demanda"], str)
    assert isinstance(resumo["dia_menor_demanda"], str)
    assert isinstance(resumo["fim_semana_maior_demanda"], (bool, np.bool_))
    assert isinstance(resumo["magnitude_diferenca"], str)
    assert isinstance(resumo["dias_acima_media"], list)
    assert isinstance(resumo["dias_abaixo_media"], list)

    # Verificar visualização
    visualizacao = resultado["visualizacao"]
    assert "criada" in visualizacao
    assert isinstance(visualizacao["criada"], bool)

    if visualizacao["criada"]:
        assert "caminho_arquivo" in visualizacao
        assert visualizacao["caminho_arquivo"] is not None


@given(
    semanas=st.integers(min_value=4, max_value=15),
    demanda_base_dias_uteis=st.integers(min_value=1500, max_value=2500),
    multiplicador_fim_semana=st.floats(min_value=1.4, max_value=2.0),
    variacao_aleatoria=st.floats(min_value=0.05, max_value=0.15),
)
@settings(max_examples=100, deadline=None)
def test_property_padroes_semanais(
    semanas, demanda_base_dias_uteis, multiplicador_fim_semana, variacao_aleatoria
):
    """
    **Feature: fabrica-bolos-ml, Property 26: Padrões semanais**

    Propriedade: Para qualquer análise de padrões, diferenças entre fins de semana
    e dias úteis devem ser detectadas.

    Esta propriedade verifica que:
    1. Quando há diferença artificial entre fins de semana e dias úteis,
       o sistema detecta corretamente esta diferença
    2. A diferença percentual é calculada corretamente
    3. A interpretação identifica corretamente qual período tem maior demanda
    """
    # Gerar dados sintéticos com diferença entre fins de semana e dias úteis
    dados_teste = []

    # Começar numa segunda-feira para ter semanas completas
    data_inicio = datetime(2023, 1, 2)  # Segunda-feira

    for semana in range(semanas):
        for dia_semana in range(7):  # 0=Segunda, 6=Domingo
            data_atual = data_inicio + timedelta(days=semana * 7 + dia_semana)
            eh_fim_semana = dia_semana >= 5  # Sábado (5) e Domingo (6)

            # Aplicar diferença entre fins de semana e dias úteis
            if eh_fim_semana:
                demanda_base = demanda_base_dias_uteis * multiplicador_fim_semana
            else:
                demanda_base = demanda_base_dias_uteis

            # Adicionar variação aleatória controlada
            np.random.seed(semana * 7 + dia_semana)  # Para reproduzibilidade
            variacao = np.random.uniform(1 - variacao_aleatoria, 1 + variacao_aleatoria)
            demanda = int(demanda_base * variacao)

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
                    "margem_percentual": (margem / receita) * 100,
                    "dia_semana": dia_semana,
                    "eh_fim_semana": eh_fim_semana,
                    "mes": data_atual.month,
                    "ano": data_atual.year,
                }
            )

    df_teste = pd.DataFrame(dados_teste)

    # Executar análise de diferenças entre fins de semana e dias úteis
    resultado = detectar_diferencas_fim_semana_dias_uteis(df_teste)

    # Propriedade 1: Deve detectar diferença positiva (fins de semana maiores)
    diferenca_pct = resultado["diferencas_percentuais"]["demanda"]

    assert diferenca_pct > 10, (
        f"Diferença insuficiente detectada. "
        f"Multiplicador: {multiplicador_fim_semana:.2f}, "
        f"Detectado: {diferenca_pct:.1f}%"
    )

    # Propriedade 2: A interpretação deve estar correta
    assert resultado["interpretacao"]["fim_semana_maior_demanda"] == True, (
        f"Interpretação incorreta. "
        f"Multiplicador: {multiplicador_fim_semana:.2f}, "
        f"Diferença: {diferenca_pct:.1f}%"
    )

    # Propriedade 3: Estatísticas devem ser consistentes
    stats_fim_semana = resultado["estatisticas_fim_semana"]
    stats_dias_uteis = resultado["estatisticas_dias_uteis"]

    assert stats_fim_semana["demanda_media"] > stats_dias_uteis["demanda_media"], (
        f"Fins de semana não têm maior demanda média. "
        f"Fim de semana: {stats_fim_semana['demanda_media']}, "
        f"Dias úteis: {stats_dias_uteis['demanda_media']}"
    )

    # Propriedade 4: A estrutura do resultado deve estar completa
    campos_obrigatorios = [
        "estatisticas_fim_semana",
        "estatisticas_dias_uteis",
        "diferencas_percentuais",
        "significancia_estatistica",
        "interpretacao",
        "timestamp_analise",
    ]

    for campo in campos_obrigatorios:
        assert campo in resultado, f"Campo obrigatório ausente: {campo}"

    # Propriedade 5: Verificar análise por dia da semana também detecta padrões
    resultado_dias = analisar_padroes_por_dia_semana(df_teste)

    # Deve detectar diferença nos padrões específicos
    padroes = resultado_dias["padroes_especificos"]
    diferenca_calculada = padroes["diferenca_fim_semana_dias_uteis_pct"]

    # A diferença deve ser positiva (fins de semana maiores)
    assert diferenca_calculada > 5, (
        f"Análise por dia da semana não detectou diferença suficiente. "
        f"Diferença: {diferenca_calculada:.1f}%"
    )


def test_manual_padroes_semanais():
    """Teste manual para verificar a detecção de padrões semanais."""
    # Criar dados de teste com diferença clara entre fins de semana e dias úteis
    dados_teste = []
    data_inicio = datetime(2023, 1, 2)  # Segunda-feira

    for semana in range(8):  # 8 semanas
        for dia_semana in range(7):
            data_atual = data_inicio + timedelta(days=semana * 7 + dia_semana)
            eh_fim_semana = dia_semana >= 5

            if eh_fim_semana:
                demanda = 3000  # Fins de semana com alta demanda
            else:
                demanda = 2000  # Dias úteis com demanda normal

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
                    "margem_percentual": (margem / receita) * 100,
                    "dia_semana": dia_semana,
                    "eh_fim_semana": eh_fim_semana,
                    "mes": data_atual.month,
                    "ano": data_atual.year,
                }
            )

    df_teste = pd.DataFrame(dados_teste)
    resultado = detectar_diferencas_fim_semana_dias_uteis(df_teste)

    # Verificar se o padrão foi detectado
    assert resultado["interpretacao"]["fim_semana_maior_demanda"] == True
    assert resultado["diferencas_percentuais"]["demanda"] == 50.0  # 3000 vs 2000 = 50%
    assert resultado["significancia_estatistica"]["demanda"]["significativo"] == True

    return resultado


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
