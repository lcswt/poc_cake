"""
Testes de propriedade para marcação temporal.

**Feature: fabrica-bolos-ml, Property 3: Marcação temporal correta**
**Valida: Requisitos 1.3**
"""

import pytest
from datetime import date, datetime, timedelta
from hypothesis import given, strategies as st, settings
from utils.feriados_brasileiros import FeriadosBrasileiros


class TestMarcacaoTemporal:
    """Testes para validar a marcação temporal correta."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.feriados = FeriadosBrasileiros()

    @given(st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)))
    @settings(max_examples=100)
    def test_propriedade_marcacao_temporal_correta(self, data_teste):
        """
        **Feature: fabrica-bolos-ml, Property 3: Marcação temporal correta**

        Para qualquer data gerada, se for sábado ou domingo deve ser marcada como fim de semana,
        e feriados brasileiros conhecidos devem ser identificados corretamente.

        **Valida: Requisitos 1.3**
        """
        # Verificar marcação de fim de semana
        eh_fim_semana_calculado = self.feriados.eh_fim_de_semana(data_teste)
        eh_fim_semana_esperado = data_teste.weekday() >= 5  # 5=sábado, 6=domingo

        assert eh_fim_semana_calculado == eh_fim_semana_esperado, (
            f"Marcação de fim de semana incorreta para {data_teste}: "
            f"calculado={eh_fim_semana_calculado}, esperado={eh_fim_semana_esperado}"
        )

        # Verificar marcação de feriados brasileiros conhecidos
        eh_feriado_calculado = self.feriados.eh_feriado(data_teste)

        # Verificar feriados fixos conhecidos
        feriados_fixos_esperados = {
            (1, 1): "Confraternização Universal",
            (4, 21): "Tiradentes",
            (5, 1): "Dia do Trabalhador",
            (9, 7): "Independência do Brasil",
            (10, 12): "Nossa Senhora Aparecida",
            (11, 2): "Finados",
            (11, 15): "Proclamação da República",
            (12, 25): "Natal",
        }

        eh_feriado_fixo = (data_teste.month, data_teste.day) in feriados_fixos_esperados

        # Se é um feriado fixo conhecido, deve ser marcado como feriado
        if eh_feriado_fixo:
            assert eh_feriado_calculado, (
                f"Feriado fixo não identificado: {data_teste} "
                f"({feriados_fixos_esperados[(data_teste.month, data_teste.day)]})"
            )

    @given(st.integers(min_value=2020, max_value=2030))
    @settings(max_examples=20)
    def test_propriedade_feriados_moveis_corretos(self, ano):
        """
        **Feature: fabrica-bolos-ml, Property 3: Marcação temporal correta**

        Para qualquer ano, feriados móveis como Páscoa e Carnaval devem ser calculados
        e marcados corretamente.

        **Valida: Requisitos 1.3**
        """
        # Obter feriados móveis do ano
        feriados_moveis = self.feriados.obter_feriados_moveis(ano)

        # Verificar se todos os feriados móveis são identificados corretamente
        for data_feriado, nome_feriado in feriados_moveis.items():
            eh_feriado = self.feriados.eh_feriado(data_feriado)
            assert (
                eh_feriado
            ), f"Feriado móvel não identificado: {data_feriado} ({nome_feriado}) em {ano}"

    @given(st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)))
    @settings(max_examples=100)
    def test_propriedade_dezembro_identificado_corretamente(self, data_teste):
        """
        **Feature: fabrica-bolos-ml, Property 3: Marcação temporal correta**

        Para qualquer data, se estiver em dezembro deve ser marcada corretamente
        como período sazonal importante.

        **Valida: Requisitos 1.3**
        """
        eh_dezembro_calculado = self.feriados.eh_dezembro(data_teste)
        eh_dezembro_esperado = data_teste.month == 12

        assert eh_dezembro_calculado == eh_dezembro_esperado, (
            f"Marcação de dezembro incorreta para {data_teste}: "
            f"calculado={eh_dezembro_calculado}, esperado={eh_dezembro_esperado}"
        )

    def test_propriedade_calendario_completo_consistente(self):
        """
        **Feature: fabrica-bolos-ml, Property 3: Marcação temporal correta**

        Para qualquer período de calendário gerado, todas as marcações temporais
        devem ser consistentes entre si.

        **Valida: Requisitos 1.3**
        """
        # Criar calendário de teste para um ano
        data_inicio = date(2024, 1, 1)
        data_fim = date(2024, 12, 31)

        calendario = self.feriados.criar_calendario_feriados(data_inicio, data_fim)

        # Verificar consistência das marcações para cada linha
        for _, linha in calendario.iterrows():
            data_linha = linha["data"]

            # Verificar consistência de fim de semana
            assert linha["eh_fim_semana"] == (linha["dia_semana"] >= 5), (
                f"Inconsistência fim de semana em {data_linha}: "
                f"eh_fim_semana={linha['eh_fim_semana']}, dia_semana={linha['dia_semana']}"
            )

            # Verificar consistência de dezembro
            assert linha["eh_dezembro"] == (linha["mes"] == 12), (
                f"Inconsistência dezembro em {data_linha}: "
                f"eh_dezembro={linha['eh_dezembro']}, mes={linha['mes']}"
            )

            # Se é feriado, deve ter nome do feriado
            if linha["eh_feriado"]:
                assert (
                    linha["nome_feriado"] is not None
                ), f"Feriado sem nome em {data_linha}"
            else:
                assert (
                    linha["nome_feriado"] is None
                ), f"Nome de feriado em data não-feriado {data_linha}: {linha['nome_feriado']}"

    @given(
        st.lists(
            st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
            min_size=1,
            max_size=50,
        )
    )
    @settings(max_examples=50)
    def test_propriedade_identificacao_feriados_lista(self, lista_datas):
        """
        **Feature: fabrica-bolos-ml, Property 3: Marcação temporal correta**

        Para qualquer lista de datas, a função utilitária de identificação de feriados
        deve retornar resultados consistentes com verificações individuais.

        **Valida: Requisitos 1.3**
        """
        from utils.feriados_brasileiros import identificar_feriados_brasileiros

        # Usar função utilitária
        resultado_lista = identificar_feriados_brasileiros(lista_datas)

        # Verificar individualmente
        resultado_individual = [self.feriados.eh_feriado(data) for data in lista_datas]

        assert resultado_lista == resultado_individual, (
            f"Inconsistência entre identificação em lista e individual: "
            f"lista={resultado_lista}, individual={resultado_individual}"
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
