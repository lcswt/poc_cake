"""
Dashboard Streamlit - POC Fábrica de Bolos ML

Este módulo implementa o dashboard principal para visualização dos dados
e resultados da análise de demanda e custos da fábrica de bolos.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import numpy as np

# Configuração da página
st.set_page_config(
    page_title="Fábrica de Bolos - Dashboard ML",
    page_icon="🧁",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Configuração de caminhos
DADOS_GOLD_PATH = Path("dados/gold")
MODELOS_PATH = Path("modelos")


class DashboardFabricaBolos:
    """Classe principal do dashboard da fábrica de bolos"""

    def __init__(self):
        """Inicializa o dashboard"""
        self.dados_carregados = False
        self.dados_diarios = None
        self.dados_mensais = None
        self.previsoes = None
        self.custos_mensais = None
        self.analise_sazonal = None
        self.analise_feriados = None
        self.analise_padroes_semanais = None

    def carregar_dados_gold(self):
        """
        Carrega todos os dados necessários da camada Gold

        Returns:
            bool: True se todos os dados foram carregados com sucesso
        """
        try:
            # Carrega dados diários agregados
            arquivo_diario = DADOS_GOLD_PATH / "diario_agregado.csv"
            if arquivo_diario.exists():
                self.dados_diarios = pd.read_csv(arquivo_diario)
                self.dados_diarios["data"] = pd.to_datetime(self.dados_diarios["data"])
                st.sidebar.success("✅ Dados diários carregados")
            else:
                st.sidebar.warning("⚠️ Dados diários não encontrados")

            # Carrega dados mensais agregados
            arquivo_mensal = DADOS_GOLD_PATH / "mensal_agregado.csv"
            if arquivo_mensal.exists():
                self.dados_mensais = pd.read_csv(arquivo_mensal)
                self.dados_mensais["data"] = pd.to_datetime(self.dados_mensais["data"])
                st.sidebar.success("✅ Dados mensais carregados")
            else:
                st.sidebar.warning("⚠️ Dados mensais não encontrados")

            # Carrega custos mensais
            arquivo_custos = DADOS_GOLD_PATH / "custos_mensais_agregados.csv"
            if arquivo_custos.exists():
                self.custos_mensais = pd.read_csv(arquivo_custos)
                self.custos_mensais["data"] = pd.to_datetime(
                    self.custos_mensais["data"]
                )
                st.sidebar.success("✅ Custos mensais carregados")
            else:
                st.sidebar.warning("⚠️ Custos mensais não encontrados")

            # Carrega previsões mais recentes
            arquivos_previsao = list(DADOS_GOLD_PATH.glob("previsoes_demanda_*.csv"))
            if arquivos_previsao:
                arquivo_previsao_mais_recente = max(
                    arquivos_previsao, key=os.path.getctime
                )
                self.previsoes = pd.read_csv(arquivo_previsao_mais_recente)
                self.previsoes["data"] = pd.to_datetime(self.previsoes["data"])
                st.sidebar.success(
                    f"✅ Previsões carregadas ({arquivo_previsao_mais_recente.name})"
                )
            else:
                st.sidebar.warning("⚠️ Previsões não encontradas")

            # Carrega análises JSON
            self._carregar_analises_json()

            self.dados_carregados = True
            return True

        except Exception as e:
            st.sidebar.error(f"❌ Erro ao carregar dados: {str(e)}")
            return False

    def _carregar_analises_json(self):
        """Carrega arquivos de análise em formato JSON"""
        try:
            # Análise sazonal
            arquivos_sazonal = list(DADOS_GOLD_PATH.glob("analise_sazonal_*.json"))
            if arquivos_sazonal:
                arquivo_sazonal_mais_recente = max(
                    arquivos_sazonal, key=os.path.getctime
                )
                with open(arquivo_sazonal_mais_recente, "r", encoding="utf-8") as f:
                    self.analise_sazonal = json.load(f)
                st.sidebar.success("✅ Análise sazonal carregada")

            # Análise de feriados
            arquivos_feriados = list(
                DADOS_GOLD_PATH.glob("analise_impacto_feriados_*.json")
            )
            if arquivos_feriados:
                arquivo_feriados_mais_recente = max(
                    arquivos_feriados, key=os.path.getctime
                )
                with open(arquivo_feriados_mais_recente, "r", encoding="utf-8") as f:
                    self.analise_feriados = json.load(f)
                st.sidebar.success("✅ Análise de feriados carregada")

            # Análise de padrões semanais
            arquivos_semanais = list(
                DADOS_GOLD_PATH.glob("analise_padroes_semanais_*.json")
            )
            if arquivos_semanais:
                arquivo_semanal_mais_recente = max(
                    arquivos_semanais, key=os.path.getctime
                )
                with open(arquivo_semanal_mais_recente, "r", encoding="utf-8") as f:
                    self.analise_padroes_semanais = json.load(f)
                st.sidebar.success("✅ Análise de padrões semanais carregada")

        except Exception as e:
            st.sidebar.warning(f"⚠️ Erro ao carregar análises JSON: {str(e)}")

    def _carregar_metricas_modelo(self):
        """Carrega as métricas de performance do modelo mais recente"""
        try:
            arquivos_performance = list(
                MODELOS_PATH.glob("relatorio_performance_*.json")
            )
            if arquivos_performance:
                arquivo_mais_recente = max(arquivos_performance, key=os.path.getctime)
                with open(arquivo_mais_recente, "r", encoding="utf-8") as f:
                    metricas = json.load(f)
                return metricas
            else:
                return None
        except Exception as e:
            st.sidebar.warning(f"⚠️ Erro ao carregar métricas do modelo: {str(e)}")
            return None

    def _carregar_relatorio_validacao(self):
        """Carrega o relatório de validação mais recente"""
        try:
            arquivo_validacao = DADOS_GOLD_PATH / "relatorio_validacao.json"
            if arquivo_validacao.exists():
                with open(arquivo_validacao, "r", encoding="utf-8") as f:
                    relatorio = json.load(f)
                return relatorio
            else:
                return None
        except Exception as e:
            st.sidebar.warning(f"⚠️ Erro ao carregar relatório de validação: {str(e)}")
            return None

    def _mostrar_alertas_anomalias(self, relatorio_validacao):
        """Mostra alertas de anomalias detectadas baseado no relatório de validação"""
        if not relatorio_validacao:
            return

        # Verificar se há erros ou avisos
        resumo_erros = relatorio_validacao.get("resumo_erros", {})
        total_erros = resumo_erros.get("total_erros", 0)
        total_avisos = resumo_erros.get("total_avisos", 0)

        if total_erros > 0 or total_avisos > 0:
            st.subheader("⚠️ Alertas de Qualidade dos Dados")

            # Mostrar erros críticos
            if total_erros > 0:
                st.error(f"🚨 **{total_erros} erro(s) crítico(s) detectado(s)!**")

                # Mostrar detalhes dos erros por etapa
                erros_por_etapa = resumo_erros.get("erros_por_etapa", {})
                for etapa, num_erros in erros_por_etapa.items():
                    if num_erros > 0:
                        st.error(f"- **{etapa.title()}**: {num_erros} erro(s)")

            # Mostrar avisos
            if total_avisos > 0:
                with st.expander(
                    f"⚠️ {total_avisos} aviso(s) de qualidade detectado(s)",
                    expanded=False,
                ):

                    # Avisos da validação de entrada
                    validacao_entrada = relatorio_validacao.get("validacao_entrada", {})
                    avisos_entrada = validacao_entrada.get("avisos", [])
                    if avisos_entrada:
                        st.markdown("**📥 Dados de Entrada:**")
                        for aviso in avisos_entrada:
                            st.warning(f"• {aviso}")

                    # Avisos da validação de agregados
                    validacao_agregados = relatorio_validacao.get(
                        "validacao_agregados", {}
                    )
                    avisos_agregados = validacao_agregados.get("avisos", [])
                    if avisos_agregados:
                        st.markdown("**📊 Dados Agregados:**")
                        for aviso in avisos_agregados:
                            st.warning(f"• {aviso}")

                    # Avisos da validação de ML
                    validacao_ml = relatorio_validacao.get("validacao_ml", {})
                    avisos_ml = validacao_ml.get("avisos", [])
                    if avisos_ml:
                        st.markdown("**🤖 Features de ML:**")
                        for aviso in avisos_ml:
                            st.warning(f"• {aviso}")

            # Mostrar recomendações se disponíveis
            recomendacoes = relatorio_validacao.get("recomendacoes", [])
            if recomendacoes:
                with st.expander("💡 Recomendações de Melhoria", expanded=False):
                    for recomendacao in recomendacoes:
                        st.info(f"• {recomendacao}")

            st.markdown("---")

        # Verificar anomalias específicas nos dados
        self._verificar_anomalias_especificas(relatorio_validacao)

    def _verificar_anomalias_especificas(self, relatorio_validacao):
        """Verifica anomalias específicas nos dados e mostra alertas personalizados"""
        if not relatorio_validacao:
            return

        anomalias_detectadas = []

        # Verificar valores ausentes excessivos
        validacao_entrada = relatorio_validacao.get("validacao_entrada", {})
        estatisticas = validacao_entrada.get("estatisticas", {})

        vendas_stats = estatisticas.get("vendas", {})
        custos_stats = estatisticas.get("custos", {})

        # Anomalia: muitos valores ausentes (excluindo nome_feriado que é esperado)
        if vendas_stats.get("valores_ausentes"):
            valores_ausentes_vendas = int(vendas_stats["valores_ausentes"])
            total_registros_vendas = vendas_stats.get("total_registros", 0)

            # Ajustar para excluir nome_feriado (que é esperado ter valores ausentes)
            # Assumindo que a maioria dos dias não são feriados, cerca de 95% dos valores serão ausentes
            valores_ausentes_ajustados = max(
                0, valores_ausentes_vendas - int(total_registros_vendas * 0.95)
            )

            if total_registros_vendas > 0:
                percentual_ausentes = (
                    valores_ausentes_ajustados / total_registros_vendas
                ) * 100
                if percentual_ausentes > 5:  # Mais de 5% de valores ausentes reais
                    anomalias_detectadas.append(
                        {
                            "tipo": "dados_ausentes",
                            "severidade": "alta",
                            "mensagem": f"Alto percentual de dados ausentes em vendas: {percentual_ausentes:.1f}%",
                        }
                    )

        # Verificar se há dados de ML com problemas (excluindo nome_feriado)
        validacao_agregados = relatorio_validacao.get("validacao_agregados", {})
        estatisticas_agregados = validacao_agregados.get("estatisticas", {})
        ml_features_stats = estatisticas_agregados.get("ml_features", {})

        if ml_features_stats.get("valores_ausentes"):
            valores_ausentes_ml = int(ml_features_stats["valores_ausentes"])
            total_registros_ml = ml_features_stats.get("total_registros", 0)

            # Ajustar para excluir nome_feriado (assumindo ~95% dos valores ausentes são desta coluna)
            valores_ausentes_ml_ajustados = max(
                0, valores_ausentes_ml - int(total_registros_ml * 0.95)
            )

            if (
                valores_ausentes_ml_ajustados > 100
            ):  # Mais de 100 valores ausentes reais em features de ML
                anomalias_detectadas.append(
                    {
                        "tipo": "ml_features",
                        "severidade": "media",
                        "mensagem": f"Features de ML com {valores_ausentes_ml_ajustados:,} valores ausentes",
                    }
                )

        # Verificar cobertura temporal
        semanal_stats = estatisticas_agregados.get("semanal", {})
        if (
            semanal_stats.get("total_registros", 0) < 260
        ):  # Menos de 5 anos de dados semanais
            anomalias_detectadas.append(
                {
                    "tipo": "cobertura_temporal",
                    "severidade": "media",
                    "mensagem": f"Cobertura temporal incompleta: apenas {semanal_stats.get('total_registros', 0)} semanas",
                }
            )

        # Verificar anomalias nos dados carregados
        if self.dados_diarios is not None:
            anomalias_dados = self._detectar_anomalias_dados()
            anomalias_detectadas.extend(anomalias_dados)

        # Verificar anomalias no modelo
        if hasattr(self, "_carregar_metricas_modelo"):
            metricas_modelo = self._carregar_metricas_modelo()
            if metricas_modelo:
                anomalias_modelo = self._detectar_anomalias_modelo(metricas_modelo)
                anomalias_detectadas.extend(anomalias_modelo)

        # Mostrar anomalias detectadas
        if anomalias_detectadas:
            st.subheader("🔍 Anomalias Detectadas")

            for anomalia in anomalias_detectadas:
                if anomalia["severidade"] == "alta":
                    st.error(f"🚨 **{anomalia['mensagem']}**")
                elif anomalia["severidade"] == "media":
                    st.warning(f"⚠️ {anomalia['mensagem']}")
                else:
                    st.info(f"ℹ️ {anomalia['mensagem']}")

            st.markdown("---")

    def _detectar_anomalias_dados(self):
        """Detecta anomalias nos dados carregados usando métodos estatísticos"""
        anomalias = []

        if self.dados_diarios is None:
            return anomalias

        try:
            # Detectar outliers na demanda usando IQR
            demanda = self.dados_diarios["demanda_total"]
            q1 = demanda.quantile(0.25)
            q3 = demanda.quantile(0.75)
            iqr = q3 - q1
            limite_inferior = q1 - 1.5 * iqr
            limite_superior = q3 + 1.5 * iqr

            outliers_demanda = demanda[
                (demanda < limite_inferior) | (demanda > limite_superior)
            ]
            if len(outliers_demanda) > len(demanda) * 0.05:  # Mais de 5% de outliers
                anomalias.append(
                    {
                        "tipo": "outliers_demanda",
                        "severidade": "media",
                        "mensagem": f"Detectados {len(outliers_demanda)} outliers na demanda ({len(outliers_demanda)/len(demanda)*100:.1f}% dos dados)",
                    }
                )

            # Detectar quedas bruscas na demanda (mais de 70% em relação ao dia anterior)
            demanda_diff = demanda.pct_change()
            quedas_bruscas = demanda_diff[demanda_diff < -0.7]
            if len(quedas_bruscas) > 5:  # Só alertar se houver muitas quedas bruscas
                anomalias.append(
                    {
                        "tipo": "quedas_bruscas",
                        "severidade": "media",
                        "mensagem": f"Detectadas {len(quedas_bruscas)} quedas bruscas na demanda (>70% em um dia)",
                    }
                )

            # Verificar consistência entre receita e demanda
            if "receita_total" in self.dados_diarios.columns:
                receita_por_unidade = (
                    self.dados_diarios["receita_total"]
                    / self.dados_diarios["demanda_total"]
                )
                receita_por_unidade = receita_por_unidade.replace(
                    [np.inf, -np.inf], np.nan
                ).dropna()

                if len(receita_por_unidade) > 0:
                    cv_receita_unidade = (
                        receita_por_unidade.std() / receita_por_unidade.mean()
                    ) * 100
                    if (
                        cv_receita_unidade > 50
                    ):  # Alta variabilidade no preço por unidade
                        anomalias.append(
                            {
                                "tipo": "variabilidade_preco",
                                "severidade": "media",
                                "mensagem": f"Alta variabilidade no preço por unidade: {cv_receita_unidade:.1f}% CV",
                            }
                        )

            # Verificar lacunas temporais
            datas = pd.to_datetime(self.dados_diarios["data"]).sort_values()
            diferencas_dias = datas.diff().dt.days
            lacunas_grandes = diferencas_dias[
                diferencas_dias > 7
            ]  # Lacunas maiores que 7 dias
            if len(lacunas_grandes) > 0:
                anomalias.append(
                    {
                        "tipo": "lacunas_temporais",
                        "severidade": "media",
                        "mensagem": f"Detectadas {len(lacunas_grandes)} lacunas temporais maiores que 7 dias",
                    }
                )

        except Exception as e:
            anomalias.append(
                {
                    "tipo": "erro_deteccao",
                    "severidade": "baixa",
                    "mensagem": f"Erro na detecção de anomalias nos dados: {str(e)}",
                }
            )

        return anomalias

    def _detectar_anomalias_modelo(self, metricas_modelo):
        """Detecta anomalias nas métricas do modelo"""
        anomalias = []

        try:
            metricas_teste = metricas_modelo.get("metricas_teste", {})
            metricas_validacao = metricas_modelo.get("metricas_validacao", {})

            # Verificar overfitting (grande diferença entre treino e validação)
            rmse_teste = metricas_teste.get("rmse", 0)
            rmse_validacao = metricas_validacao.get("rmse", 0)

            if rmse_teste > 0 and rmse_validacao > 0:
                diferenca_rmse = abs(rmse_validacao - rmse_teste) / rmse_teste
                if diferenca_rmse > 0.2:  # Mais de 20% de diferença
                    anomalias.append(
                        {
                            "tipo": "overfitting",
                            "severidade": "alta",
                            "mensagem": f"Possível overfitting: RMSE validação {diferenca_rmse*100:.1f}% diferente do teste",
                        }
                    )

            # Verificar performance muito baixa
            r2_teste = metricas_teste.get("r2", 0)
            if r2_teste < 0.5:  # R² muito baixo
                anomalias.append(
                    {
                        "tipo": "performance_baixa",
                        "severidade": "alta",
                        "mensagem": f"Performance do modelo baixa: R² = {r2_teste:.3f} (< 0.5)",
                    }
                )

            # Verificar erro muito alto
            mape_teste = metricas_teste.get("mape", 0)
            if mape_teste > 30:  # MAPE muito alto
                anomalias.append(
                    {
                        "tipo": "erro_alto",
                        "severidade": "media",
                        "mensagem": f"Erro de previsão alto: MAPE = {mape_teste:.1f}% (> 30%)",
                    }
                )

        except Exception as e:
            anomalias.append(
                {
                    "tipo": "erro_deteccao_modelo",
                    "severidade": "baixa",
                    "mensagem": f"Erro na detecção de anomalias do modelo: {str(e)}",
                }
            )

        return anomalias

    def _mostrar_painel_monitoramento(self):
        """Mostra painel de monitoramento com alertas e status do sistema"""
        col1, col2, col3 = st.columns(3)

        # Status geral do sistema
        with col1:
            st.markdown("**🟢 Status do Sistema**")

            # Verificar se todos os dados essenciais estão carregados
            dados_essenciais = [
                self.dados_diarios is not None,
                self.dados_mensais is not None,
                self.custos_mensais is not None,
            ]

            if all(dados_essenciais):
                st.success("✅ Sistema Operacional")
                st.metric("📊 Integridade dos Dados", "100%")
            elif sum(dados_essenciais) >= 2:
                st.warning("⚠️ Sistema Parcial")
                integridade = (sum(dados_essenciais) / len(dados_essenciais)) * 100
                st.metric("📊 Integridade dos Dados", f"{integridade:.0f}%")
            else:
                st.error("❌ Sistema com Problemas")
                st.metric("📊 Integridade dos Dados", "< 50%")

        # Alertas de performance
        with col2:
            st.markdown("**⚡ Performance do Modelo**")

            metricas_modelo = self._carregar_metricas_modelo()
            if metricas_modelo:
                metricas_teste = metricas_modelo.get("metricas_teste", {})
                r2_teste = metricas_teste.get("r2", 0)
                mape_teste = metricas_teste.get("mape", 100)

                if r2_teste >= 0.8 and mape_teste <= 15:
                    st.success("🎯 Performance Excelente")
                    status_performance = "Ótima"
                elif r2_teste >= 0.6 and mape_teste <= 25:
                    st.warning("📊 Performance Boa")
                    status_performance = "Boa"
                else:
                    st.error("📉 Performance Baixa")
                    status_performance = "Baixa"

                st.metric("🎯 Status do Modelo", status_performance)
            else:
                st.error("❌ Modelo Indisponível")
                st.metric("🎯 Status do Modelo", "N/A")

        # Alertas de dados
        with col3:
            st.markdown("**📊 Qualidade dos Dados**")

            if self.dados_diarios is not None:
                # Verificar dados recentes (últimos 30 dias)
                try:
                    data_mais_recente = self.dados_diarios["data"].max()
                    dias_desde_ultimo = (pd.Timestamp.now() - data_mais_recente).days
                except Exception as e:
                    # Fallback se houver problema com timestamp
                    data_mais_recente = pd.to_datetime(self.dados_diarios["data"].max())
                    dias_desde_ultimo = (pd.Timestamp.now() - data_mais_recente).days

                if dias_desde_ultimo <= 7:
                    st.success("🔄 Dados Atualizados")
                    status_dados = "Atual"
                elif dias_desde_ultimo <= 30:
                    st.warning("⏰ Dados Desatualizados")
                    status_dados = f"{dias_desde_ultimo}d atrás"
                else:
                    st.error("🚨 Dados Muito Antigos")
                    status_dados = f"{dias_desde_ultimo}d atrás"

                st.metric("📅 Última Atualização", status_dados)
            else:
                st.error("❌ Sem Dados")
                st.metric("📅 Última Atualização", "N/A")

        # Resumo de alertas críticos
        st.markdown("**🚨 Alertas Críticos Ativos**")

        alertas_criticos = self._obter_alertas_criticos()
        if alertas_criticos:
            for alerta in alertas_criticos:
                if alerta["severidade"] == "alta":
                    st.error(f"🚨 {alerta['mensagem']}")
                elif alerta["severidade"] == "media":
                    st.warning(f"⚠️ {alerta['mensagem']}")
        else:
            st.success("✅ Nenhum alerta crítico ativo")

    def _obter_alertas_criticos(self):
        """Obtém lista de alertas críticos do sistema"""
        alertas = []

        try:
            # Verificar se há anomalias nos dados
            if self.dados_diarios is not None:
                anomalias_dados = self._detectar_anomalias_dados()
                alertas.extend(
                    [a for a in anomalias_dados if a["severidade"] in ["alta", "media"]]
                )

            # Verificar performance do modelo
            metricas_modelo = self._carregar_metricas_modelo()
            if metricas_modelo:
                anomalias_modelo = self._detectar_anomalias_modelo(metricas_modelo)
                alertas.extend(
                    [
                        a
                        for a in anomalias_modelo
                        if a["severidade"] in ["alta", "media"]
                    ]
                )

            # Verificar integridade dos dados
            if self.dados_diarios is None:
                alertas.append(
                    {
                        "tipo": "dados_ausentes",
                        "severidade": "alta",
                        "mensagem": "Dados diários não carregados",
                    }
                )

            if self.custos_mensais is None:
                alertas.append(
                    {
                        "tipo": "custos_ausentes",
                        "severidade": "media",
                        "mensagem": "Dados de custos não disponíveis",
                    }
                )

        except Exception as e:
            alertas.append(
                {
                    "tipo": "erro_sistema",
                    "severidade": "alta",
                    "mensagem": f"Erro no sistema de monitoramento: {str(e)}",
                }
            )

        return alertas[:5]  # Limitar a 5 alertas mais importantes

    def criar_sidebar_navegacao(self):
        """
        Cria a barra lateral com navegação entre seções

        Returns:
            str: Seção selecionada pelo usuário
        """
        st.sidebar.title("🧁 Fábrica de Bolos ML")
        st.sidebar.markdown("---")

        # Status dos dados
        st.sidebar.subheader("📊 Status dos Dados")
        if not self.dados_carregados:
            if st.sidebar.button("🔄 Carregar Dados", type="primary"):
                with st.spinner("Carregando dados da camada Gold..."):
                    self.carregar_dados_gold()
        else:
            st.sidebar.success("✅ Dados carregados com sucesso!")
            if st.sidebar.button("🔄 Recarregar Dados"):
                with st.spinner("Recarregando dados..."):
                    self.carregar_dados_gold()

        st.sidebar.markdown("---")

        # Menu de navegação
        st.sidebar.subheader("🧭 Navegação")
        secoes = [
            "📈 Visão Geral",
            "📊 Demanda Histórica",
            "🔮 Previsões",
            "💰 Análise de Custos",
            "🎯 Impacto de Feriados",
            # "📅 Padrões Semanais",
            # "🌊 Sazonalidade",
            # "⚙️ Configurações",
        ]

        secao_selecionada = st.sidebar.radio("Selecione uma seção:", secoes, index=0)

        st.sidebar.markdown("---")

        # Informações do sistema
        st.sidebar.subheader("ℹ️ Informações")
        if self.dados_diarios is not None:
            periodo_inicio = self.dados_diarios["data"].min().strftime("%d/%m/%Y")
            periodo_fim = self.dados_diarios["data"].max().strftime("%d/%m/%Y")
            st.sidebar.info(f"📅 Período: {periodo_inicio} - {periodo_fim}")
            st.sidebar.info(f"📊 Total de registros: {len(self.dados_diarios):,}")

        return secao_selecionada

    def mostrar_visao_geral(self):
        """Exibe a seção de visão geral com métricas principais"""
        st.title("📈 Visão Geral - Fábrica de Bolos")

        if not self.dados_carregados:
            st.warning("⚠️ Carregue os dados primeiro usando a barra lateral.")
            return

        # Carregar métricas de performance do modelo e relatórios de validação
        metricas_modelo = self._carregar_metricas_modelo()
        relatorio_validacao = self._carregar_relatorio_validacao()

        # Alertas de anomalias (se houver)
        self._mostrar_alertas_anomalias(relatorio_validacao)

        # Métricas principais
        st.subheader("📊 Métricas Principais")
        col1, col2, col3, col4 = st.columns(4)

        if self.dados_diarios is not None:
            # Demanda média anual
            demanda_total = self.dados_diarios["demanda_total"].sum()
            demanda_media_diaria = self.dados_diarios["demanda_total"].mean()
            # Calcular número de anos no período
            anos_periodo = (
                self.dados_diarios["data"].max() - self.dados_diarios["data"].min()
            ).days / 365.25
            demanda_media_anual = demanda_total / anos_periodo
            with col1:
                st.metric(
                    label="🧁 Demanda Média Anual",
                    value=f"{demanda_media_anual:,.0f}".replace(",", "."),
                    delta=f"Média diária: {demanda_media_diaria:,.0f}".replace(",", ".")
                    + " bolos",
                    help="Média anual de bolos vendidos no período (2019-2023)",
                )

            # Receita média anual
            receita_total = self.dados_diarios["receita_total"].sum()
            receita_media_anual = receita_total / anos_periodo
            with col2:
                st.metric(
                    label="💰 Receita Média Anual",
                    value=f"R$ {receita_media_anual:,.2f}".replace(",", "X")
                    .replace(".", ",")
                    .replace("X", "."),
                    help="Receita média anual gerada no período (2019-2023)",
                )

            # Custo médio anual
            custo_total = self.dados_diarios["custo_total"].sum()
            custo_medio_anual = custo_total / anos_periodo
            with col3:
                st.metric(
                    label="💸 Custo Médio Anual",
                    value=f"R$ {custo_medio_anual:,.2f}".replace(",", "X")
                    .replace(".", ",")
                    .replace("X", "."),
                    help="Custo médio anual de produção no período (2019-2023)",
                )

            # Margem média anual
            margem_total = receita_total - custo_total
            margem_media_anual = margem_total / anos_periodo
            with col4:
                st.metric(
                    label="📊 Margem Média Anual",
                    value=f"R$ {margem_media_anual:,.2f}".replace(",", "X")
                    .replace(".", ",")
                    .replace("X", "."),
                    help="Margem de lucro média anual (2019-2023)",
                )

        # Indicadores de Performance do Modelo
        st.subheader("🤖 Performance do Modelo de ML")
        col1, col2, col3, col4 = st.columns(4)

        if metricas_modelo:
            metricas_teste = metricas_modelo.get("metricas_teste", {})
            metricas_validacao = metricas_modelo.get("metricas_validacao", {})

            with col1:
                rmse_teste = metricas_teste.get("rmse", 0)
                rmse_validacao = metricas_validacao.get("rmse", 0)
                delta_rmse = rmse_validacao - rmse_teste if rmse_teste > 0 else 0
                st.metric(
                    label="📈 RMSE",
                    value=f"{rmse_teste:.1f}",
                    delta=f"Val: {delta_rmse:+.1f}",
                    delta_color="inverse",
                    help="Root Mean Square Error - menor é melhor. Delta mostra diferença entre validação e teste",
                )

            with col2:
                mae_teste = metricas_teste.get("mae", 0)
                mae_validacao = metricas_validacao.get("mae", 0)
                delta_mae = mae_validacao - mae_teste if mae_teste > 0 else 0
                st.metric(
                    label="📊 MAE",
                    value=f"{mae_teste:.1f}",
                    delta=f"Val: {delta_mae:+.1f}",
                    delta_color="inverse",
                    help="Mean Absolute Error - menor é melhor. Delta mostra diferença entre validação e teste",
                )

            with col3:
                r2_teste = metricas_teste.get("r2", 0)
                st.metric(
                    label="🎯 R²",
                    value=f"{r2_teste:.3f}",
                    help="Coeficiente de determinação - mais próximo de 1.0 é melhor",
                )

            with col4:
                mape_teste = metricas_teste.get("mape", 0)
                st.metric(
                    label="📉 MAPE",
                    value=f"{mape_teste:.1f}%",
                    help="Mean Absolute Percentage Error - menor é melhor",
                )
        else:
            with col1:
                st.metric("📈 RMSE", "N/A", help="Métricas do modelo não disponíveis")
            with col2:
                st.metric("📊 MAE", "N/A", help="Métricas do modelo não disponíveis")
            with col3:
                st.metric("🎯 R²", "N/A", help="Métricas do modelo não disponíveis")
            with col4:
                st.metric("📉 MAPE", "N/A", help="Métricas do modelo não disponíveis")

        # KPIs Adicionais de Negócio
        st.subheader("📊 KPIs de Negócio")
        col1, col2, col3, col4 = st.columns(4)

        if self.dados_diarios is not None:
            # Crescimento da demanda (comparando últimos 30 dias com 30 dias anteriores)
            dados_recentes = self.dados_diarios.tail(60)
            if len(dados_recentes) >= 60:
                demanda_ultimos_30 = dados_recentes.tail(30)["demanda_total"].mean()
                demanda_30_anteriores = dados_recentes.head(30)["demanda_total"].mean()
                crescimento_demanda = (
                    (demanda_ultimos_30 - demanda_30_anteriores) / demanda_30_anteriores
                ) * 100

                with col1:
                    st.metric(
                        label="📈 Crescimento Demanda",
                        value=f"{demanda_ultimos_30:,.0f}",
                        delta=f"{crescimento_demanda:+.1f}%",
                        help="Demanda média dos últimos 30 dias vs 30 dias anteriores",
                    )
            else:
                with col1:
                    st.metric(
                        "📈 Crescimento Demanda", "N/A", help="Dados insuficientes"
                    )

            # Eficiência de produção (receita por custo)
            if custo_total > 0:
                eficiencia_producao = receita_total / custo_total
                with col2:
                    st.metric(
                        label="⚡ Eficiência Produção",
                        value=f"{eficiencia_producao:.2f}x",
                        help="Receita gerada por real investido em custos",
                    )
            else:
                with col2:
                    st.metric("⚡ Eficiência Produção", "N/A")

            # Volatilidade da demanda (coeficiente de variação)
            cv_demanda = (
                self.dados_diarios["demanda_total"].std()
                / self.dados_diarios["demanda_total"].mean()
            ) * 100
            with col3:
                cor_delta = "inverse" if cv_demanda > 30 else "normal"
                st.metric(
                    label="📊 Volatilidade Demanda",
                    value=f"{cv_demanda:.1f}%",
                    delta="Alta" if cv_demanda > 30 else "Normal",
                    delta_color=cor_delta,
                    help="Coeficiente de variação da demanda - menor indica mais estabilidade",
                )

            # Dias com demanda acima da média
            demanda_media_geral = self.dados_diarios["demanda_total"].mean()
            dias_acima_media = (
                self.dados_diarios["demanda_total"] > demanda_media_geral
            ).sum()
            percentual_dias_acima = (dias_acima_media / len(self.dados_diarios)) * 100

            with col4:
                st.metric(
                    label="🎯 Dias Acima da Média",
                    value=f"{dias_acima_media}",
                    delta=f"{percentual_dias_acima:.1f}%",
                    help="Número e percentual de dias com demanda acima da média histórica",
                )

        st.markdown("---")

        # Painel de Monitoramento em Tempo Real
        st.subheader("🚨 Painel de Monitoramento")
        self._mostrar_painel_monitoramento()

        st.markdown("---")

        # Resumo dos dados disponíveis
        st.subheader("📋 Resumo dos Dados Disponíveis")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**📊 Dados Carregados:**")
            dados_status = []
            if self.dados_diarios is not None:
                dados_status.append("✅ Dados diários agregados")
            if self.dados_mensais is not None:
                dados_status.append("✅ Dados mensais agregados")
            if self.custos_mensais is not None:
                dados_status.append("✅ Custos mensais")
            if self.previsoes is not None:
                dados_status.append("✅ Previsões de demanda")

            for status in dados_status:
                st.markdown(status)

        with col2:
            st.markdown("**🔍 Análises Disponíveis:**")
            analises_status = []
            if self.analise_sazonal is not None:
                analises_status.append("✅ Análise sazonal")
            if self.analise_feriados is not None:
                analises_status.append("✅ Impacto de feriados")
            if self.analise_padroes_semanais is not None:
                analises_status.append("✅ Padrões semanais")

            for status in analises_status:
                st.markdown(status)

    def mostrar_demanda_historica(self):
        """Exibe visualizações de demanda histórica com filtros e destacamento de eventos especiais"""
        st.title("📊 Demanda Histórica")

        if not self.dados_carregados:
            st.warning("⚠️ Carregue os dados primeiro usando a barra lateral.")
            return

        if self.dados_diarios is None:
            st.error("❌ Dados diários não disponíveis.")
            return

        # Carregar dados detalhados por tipo de bolo da camada Silver
        dados_por_tipo = self._carregar_dados_por_tipo_bolo()

        # Filtros na sidebar
        st.sidebar.markdown("---")
        st.sidebar.subheader("🔍 Filtros de Demanda")

        # Filtro de período
        try:
            data_min = self.dados_diarios["data"].min().date()
            data_max = self.dados_diarios["data"].max().date()
        except Exception as e:
            # Fallback se houver problema com as datas
            data_min = pd.to_datetime(self.dados_diarios["data"].min()).date()
            data_max = pd.to_datetime(self.dados_diarios["data"].max()).date()

        col1, col2 = st.sidebar.columns(2)
        with col1:
            data_inicio = st.date_input(
                "Data Início",
                value=data_min,
                min_value=data_min,
                max_value=data_max,
                key="demanda_data_inicio",
            )
        with col2:
            data_fim = st.date_input(
                "Data Fim",
                value=data_max,
                min_value=data_min,
                max_value=data_max,
                key="demanda_data_fim",
            )

        # Filtro por tipo de bolo
        if dados_por_tipo is not None:
            tipos_bolo_disponiveis = sorted(dados_por_tipo["tipo_bolo"].unique())
            tipos_selecionados = st.sidebar.multiselect(
                "Tipos de Bolo",
                options=tipos_bolo_disponiveis,
                default=tipos_bolo_disponiveis,
                key="demanda_tipos_bolo",
            )
        else:
            tipos_selecionados = []

        # Opções de visualização
        st.sidebar.markdown("---")
        st.sidebar.subheader("⚙️ Opções de Visualização")

        destacar_feriados = st.sidebar.checkbox(
            "🎯 Destacar Feriados", value=True, key="demanda_destacar_feriados"
        )
        destacar_fins_semana = st.sidebar.checkbox(
            "📅 Destacar Fins de Semana", value=True, key="demanda_destacar_fins_semana"
        )
        mostrar_media_movel = st.sidebar.checkbox(
            "📈 Mostrar Média Móvel (7 dias)", value=True, key="demanda_media_movel"
        )

        # Filtrar dados pelo período selecionado
        dados_filtrados = self.dados_diarios[
            (self.dados_diarios["data"].dt.date >= data_inicio)
            & (self.dados_diarios["data"].dt.date <= data_fim)
        ].copy()

        if len(dados_filtrados) == 0:
            st.warning("⚠️ Nenhum dado encontrado para o período selecionado.")
            return

        # Métricas do período selecionado
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            demanda_periodo = dados_filtrados["demanda_total"].sum()
            st.metric(
                "🧁 Demanda no Período",
                f"{demanda_periodo:,.0f}",
                help="Total de bolos vendidos no período selecionado",
            )

        with col2:
            demanda_media_diaria = dados_filtrados["demanda_total"].mean()
            st.metric(
                "📊 Média Diária",
                f"{demanda_media_diaria:,.0f}",
                help="Média de bolos vendidos por dia no período",
            )

        with col3:
            dias_feriado = dados_filtrados["eh_feriado"].sum()
            st.metric(
                "🎯 Feriados no Período",
                f"{dias_feriado}",
                help="Número de feriados no período selecionado",
            )

        with col4:
            dias_fim_semana = dados_filtrados["eh_fim_semana"].sum()
            st.metric(
                "📅 Fins de Semana",
                f"{dias_fim_semana}",
                help="Número de dias de fim de semana no período",
            )

        st.markdown("---")

        # Gráfico principal de demanda total ao longo do tempo
        st.subheader("📈 Demanda Total ao Longo do Tempo")

        fig_demanda_total = self._criar_grafico_demanda_total(
            dados_filtrados,
            destacar_feriados,
            destacar_fins_semana,
            mostrar_media_movel,
        )
        st.plotly_chart(fig_demanda_total, width="stretch")

        # Gráfico por tipo de bolo (se dados disponíveis)
        if dados_por_tipo is not None and tipos_selecionados:
            st.subheader("🧁 Demanda por Tipo de Bolo")

            # Filtrar dados por tipo e período
            dados_tipo_filtrados = dados_por_tipo[
                (dados_por_tipo["data"].dt.date >= data_inicio)
                & (dados_por_tipo["data"].dt.date <= data_fim)
                & (dados_por_tipo["tipo_bolo"].isin(tipos_selecionados))
            ].copy()

            if len(dados_tipo_filtrados) > 0:
                fig_por_tipo = self._criar_grafico_por_tipo_bolo(
                    dados_tipo_filtrados, destacar_feriados, destacar_fins_semana
                )
                st.plotly_chart(fig_por_tipo, width="stretch")

                # Tabela resumo por tipo
                st.subheader("📋 Resumo por Tipo de Bolo")
                resumo_tipos = self._criar_resumo_tipos_bolo(dados_tipo_filtrados)
                st.dataframe(resumo_tipos, width="stretch")

        # Análise de padrões
        st.subheader("🔍 Análise de Padrões")

        col1, col2 = st.columns(2)

        with col1:
            # Gráfico de demanda por dia da semana
            fig_dia_semana = self._criar_grafico_dia_semana(dados_filtrados)
            st.plotly_chart(fig_dia_semana, width="stretch")

        with col2:
            # Gráfico de demanda por mês
            fig_mensal = self._criar_grafico_mensal(dados_filtrados)
            st.plotly_chart(fig_mensal, width="stretch")

    def _carregar_dados_por_tipo_bolo(self):
        """Carrega dados detalhados por tipo de bolo da camada Silver"""
        try:
            arquivo_vendas_silver = Path("dados/silver/vendas_enriquecidas.csv")
            if arquivo_vendas_silver.exists():
                dados_vendas = pd.read_csv(arquivo_vendas_silver)
                dados_vendas["data"] = pd.to_datetime(dados_vendas["data"])
                return dados_vendas
            else:
                return None
        except Exception as e:
            st.sidebar.warning(f"⚠️ Erro ao carregar dados por tipo: {str(e)}")
            return None

    def _criar_grafico_demanda_total(
        self, dados, destacar_feriados, destacar_fins_semana, mostrar_media_movel
    ):
        """Cria gráfico de linha da demanda mensal agregada"""
        fig = go.Figure()

        # Agregar dados por mês
        dados_mensais = dados.copy()
        dados_mensais["ano_mes"] = dados_mensais["data"].dt.to_period("M")

        # Agrupar por mês e somar a demanda
        demanda_mensal = (
            dados_mensais.groupby("ano_mes")
            .agg(
                {
                    "demanda_total": "sum",
                    "eh_feriado": "sum",  # Conta quantos feriados no mês
                    "eh_fim_semana": "sum",  # Conta quantos fins de semana no mês
                }
            )
            .reset_index()
        )

        # Converter ano_mes de volta para datetime (primeiro dia do mês)
        demanda_mensal["data"] = demanda_mensal["ano_mes"].dt.to_timestamp()

        # Linha principal de demanda mensal
        fig.add_trace(
            go.Scatter(
                x=demanda_mensal["data"],
                y=demanda_mensal["demanda_total"],
                mode="lines+markers",
                name="Demanda Mensal",
                line=dict(color="#1f77b4", width=3),
                marker=dict(size=8),
                hovertemplate="<b>%{x|%B/%Y}</b><br>Demanda: %{y:,.0f} bolos<extra></extra>",
            )
        )

        # Destacar meses com feriados (se solicitado)
        if destacar_feriados:
            meses_com_feriados = demanda_mensal[demanda_mensal["eh_feriado"] > 0]
            if len(meses_com_feriados) > 0:
                fig.add_trace(
                    go.Scatter(
                        x=meses_com_feriados["data"],
                        y=meses_com_feriados["demanda_total"],
                        mode="markers",
                        name="Meses com Feriados",
                        marker=dict(color="red", size=12, symbol="star"),
                        hovertemplate="<b>%{x|%B/%Y}</b><br>Demanda: %{y:,.0f} bolos<br>Feriados: %{text}<extra></extra>",
                        text=meses_com_feriados["eh_feriado"].astype(int).astype(str),
                    )
                )

        fig.update_layout(
            title="Demanda Mensal de Bolos",
            xaxis_title="Data",
            yaxis_title="Quantidade de Bolos",
            hovermode="x unified",
            showlegend=True,
            height=500,
        )

        return fig

    def _criar_grafico_por_tipo_bolo(
        self, dados, destacar_feriados, destacar_fins_semana
    ):
        """Cria gráfico de linhas por tipo de bolo com agregação mensal"""
        # Adicionar coluna de ano_mes
        dados_com_mes = dados.copy()
        dados_com_mes["ano_mes"] = dados_com_mes["data"].dt.to_period("M")

        # Agregar por mês e tipo
        dados_agrupados = (
            dados_com_mes.groupby(["ano_mes", "tipo_bolo"])
            .agg(
                {
                    "quantidade_vendida": "sum",
                    "eh_feriado": "sum",  # Conta quantos feriados no mês
                }
            )
            .reset_index()
        )

        # Converter ano_mes de volta para datetime
        dados_agrupados["data"] = dados_agrupados["ano_mes"].dt.to_timestamp()

        fig = go.Figure()

        # Cores para diferentes tipos de bolo
        cores = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b"]

        for i, tipo in enumerate(sorted(dados_agrupados["tipo_bolo"].unique())):
            dados_tipo = dados_agrupados[dados_agrupados["tipo_bolo"] == tipo]

            fig.add_trace(
                go.Scatter(
                    x=dados_tipo["data"],
                    y=dados_tipo["quantidade_vendida"],
                    mode="lines+markers",
                    name=f"Bolo de {tipo.title()}",
                    line=dict(color=cores[i % len(cores)], width=2),
                    marker=dict(size=6),
                    hovertemplate=f"<b>%{{x|%B/%Y}}</b><br>Bolo de {tipo.title()}: %{{y:,.0f}}<extra></extra>",
                )
            )

        # Adicionar marcadores para meses com feriados se solicitado
        if destacar_feriados:
            for i, tipo in enumerate(sorted(dados_agrupados["tipo_bolo"].unique())):
                dados_tipo = dados_agrupados[dados_agrupados["tipo_bolo"] == tipo]
                meses_com_feriados = dados_tipo[dados_tipo["eh_feriado"] > 0]

                if len(meses_com_feriados) > 0:
                    fig.add_trace(
                        go.Scatter(
                            x=meses_com_feriados["data"],
                            y=meses_com_feriados["quantidade_vendida"],
                            mode="markers",
                            name=f"Meses com Feriados - {tipo.title()}",
                            marker=dict(color="red", size=10, symbol="star"),
                            showlegend=False,
                            hovertemplate=f"<b>%{{x|%B/%Y}}</b><br>Bolo de {tipo.title()}: %{{y:,.0f}}<br>Feriados: %{{text}}<extra></extra>",
                            text=meses_com_feriados["eh_feriado"]
                            .astype(int)
                            .astype(str),
                        )
                    )

        fig.update_layout(
            title="Demanda Mensal por Tipo de Bolo",
            xaxis_title="Data",
            yaxis_title="Quantidade Vendida",
            hovermode="x unified",
            showlegend=True,
            height=500,
        )

        return fig

    def _criar_resumo_tipos_bolo(self, dados):
        """Cria tabela resumo por tipo de bolo"""
        resumo = (
            dados.groupby("tipo_bolo")
            .agg(
                {
                    "quantidade_vendida": ["sum", "mean", "std"],
                    "receita_total": ["sum", "mean"],
                    "data": "count",
                }
            )
            .round(2)
        )

        # Achatar colunas multi-nível
        resumo.columns = [
            "Total Vendido",
            "Média Diária",
            "Desvio Padrão",
            "Receita Total",
            "Receita Média",
            "Dias com Vendas",
        ]

        # Formatar valores
        resumo["Total Vendido"] = resumo["Total Vendido"].astype(int)
        resumo["Média Diária"] = resumo["Média Diária"].round(1)
        resumo["Desvio Padrão"] = resumo["Desvio Padrão"].round(1)
        resumo["Receita Total"] = resumo["Receita Total"].apply(
            lambda x: f"R$ {x:,.2f}"
        )
        resumo["Receita Média"] = resumo["Receita Média"].apply(
            lambda x: f"R$ {x:,.2f}"
        )

        # Resetar índice para mostrar tipo de bolo como coluna
        resumo = resumo.reset_index()
        resumo["tipo_bolo"] = resumo["tipo_bolo"].str.title()

        return resumo

    def _criar_grafico_dia_semana(self, dados):
        """Cria gráfico de barras da demanda por dia da semana"""
        # Mapear números dos dias para nomes
        nomes_dias = {
            0: "Segunda",
            1: "Terça",
            2: "Quarta",
            3: "Quinta",
            4: "Sexta",
            5: "Sábado",
            6: "Domingo",
        }

        demanda_por_dia = (
            dados.groupby("dia_semana")["demanda_total"].mean().reset_index()
        )
        demanda_por_dia["nome_dia"] = demanda_por_dia["dia_semana"].map(nomes_dias)

        # Ordenar pelos dias da semana
        demanda_por_dia = demanda_por_dia.sort_values("dia_semana")

        fig = px.bar(
            demanda_por_dia,
            x="nome_dia",
            y="demanda_total",
            title="Demanda Média por Dia da Semana",
            labels={"nome_dia": "Dia da Semana", "demanda_total": "Demanda Média"},
            color="demanda_total",
            color_continuous_scale="Blues",
        )

        fig.update_layout(
            showlegend=False,
            height=400,
            xaxis_title="Dia da Semana",
            yaxis_title="Demanda Média (bolos)",
        )

        return fig

    def _criar_grafico_mensal(self, dados):
        """Cria gráfico de barras da demanda por mês"""
        # Mapear números dos meses para nomes
        nomes_meses = {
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

        demanda_por_mes = dados.groupby("mes")["demanda_total"].mean().reset_index()
        demanda_por_mes["nome_mes"] = demanda_por_mes["mes"].map(nomes_meses)

        # Ordenar pelos meses
        demanda_por_mes = demanda_por_mes.sort_values("mes")

        fig = px.bar(
            demanda_por_mes,
            x="nome_mes",
            y="demanda_total",
            title="Demanda Média por Mês",
            labels={"nome_mes": "Mês", "demanda_total": "Demanda Média"},
            color="demanda_total",
            color_continuous_scale="Oranges",
        )

        fig.update_layout(
            showlegend=False,
            height=400,
            xaxis_title="Mês",
            yaxis_title="Demanda Média (bolos)",
        )

        return fig

    def mostrar_previsoes(self):
        """Exibe visualizações de previsões futuras com intervalos de confiança"""
        st.title("🔮 Previsões de Demanda")

        if not self.dados_carregados:
            st.warning("⚠️ Carregue os dados primeiro usando a barra lateral.")
            return

        if self.previsoes is None:
            st.error("❌ Dados de previsões não disponíveis.")
            st.info(
                "💡 Execute o script de treinamento do modelo para gerar previsões."
            )
            return

        if self.dados_mensais is None:
            st.error("❌ Dados históricos mensais não disponíveis.")
            return

        # Carregar metadados das previsões
        metadados_previsoes = self._carregar_metadados_previsoes()

        # Filtros na sidebar
        st.sidebar.markdown("---")
        st.sidebar.subheader("🔍 Filtros de Previsões")

        # Opções de visualização
        mostrar_intervalos_95 = st.sidebar.checkbox(
            "📊 Intervalos de Confiança 95%", value=True, key="previsoes_ic_95"
        )
        mostrar_intervalos_80 = st.sidebar.checkbox(
            "📈 Intervalos de Confiança 80%", value=True, key="previsoes_ic_80"
        )
        mostrar_historico_comparacao = st.sidebar.checkbox(
            "📅 Mostrar Histórico para Comparação",
            value=True,
            key="previsoes_historico",
        )

        # Período histórico para comparação
        if mostrar_historico_comparacao:
            meses_historico = st.sidebar.slider(
                "Meses Históricos para Comparação",
                min_value=6,
                max_value=24,
                value=12,
                key="previsoes_meses_historico",
            )

        # Métricas das previsões
        st.subheader("📊 Informações das Previsões")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            num_meses_previstos = len(self.previsoes)
            st.metric(
                "📅 Meses Previstos",
                f"{num_meses_previstos}",
                help="Número de meses com previsões disponíveis",
            )

        with col2:
            if metadados_previsoes:
                data_geracao = metadados_previsoes.get("metadados", {}).get(
                    "data_geracao", "N/A"
                )
                if data_geracao != "N/A":
                    data_geracao = pd.to_datetime(data_geracao).strftime(
                        "%d/%m/%Y %H:%M"
                    )
                st.metric(
                    "🕒 Gerado em",
                    data_geracao,
                    help="Data e hora de geração das previsões",
                )
            else:
                st.metric("🕒 Gerado em", "N/A")

        with col3:
            demanda_prevista_total = self.previsoes["previsao_demanda"].sum()
            st.metric(
                "🧁 Demanda Prevista Total",
                f"{demanda_prevista_total:,.0f}",
                help="Total de bolos previstos para o período",
            )

        with col4:
            demanda_prevista_media = self.previsoes["previsao_demanda"].mean()
            st.metric(
                "📊 Demanda Média Mensal",
                f"{demanda_prevista_media:,.0f}",
                help="Média mensal de bolos previstos",
            )

        st.markdown("---")

        # Gráficos separados: Histórico e Previsões
        if mostrar_historico_comparacao:
            st.subheader("📊 Demanda Histórica Recente")
            fig_historico = self._criar_grafico_historico_apenas(meses_historico)
            st.plotly_chart(fig_historico, use_container_width=True)

            st.markdown("---")

        st.subheader("🔮 Previsões Futuras")
        fig_previsoes = self._criar_grafico_previsoes_apenas(
            mostrar_intervalos_95,
            mostrar_intervalos_80,
        )
        st.plotly_chart(fig_previsoes, use_container_width=True)

        # Análise de confiança das previsões
        st.subheader("🎯 Análise de Confiança das Previsões")

        col1, col2 = st.columns(2)

        with col1:
            # Gráfico de largura dos intervalos de confiança
            fig_confianca = self._criar_grafico_intervalos_confianca()
            st.plotly_chart(fig_confianca, width="stretch")

        with col2:
            # Métricas de confiança
            self._mostrar_metricas_confianca()

        # Tabela detalhada das previsões
        st.subheader("📋 Detalhes das Previsões")

        # Preparar dados para exibição
        previsoes_formatadas = self._formatar_tabela_previsoes()
        st.dataframe(previsoes_formatadas, width="stretch")

        # Comparação com padrões históricos
        if mostrar_historico_comparacao:
            st.subheader("🔍 Comparação com Padrões Históricos")
            self._mostrar_comparacao_padroes_historicos()

        # Informações técnicas do modelo
        if metadados_previsoes:
            st.subheader("⚙️ Informações Técnicas do Modelo")
            self._mostrar_informacoes_tecnicas(metadados_previsoes)

    def _carregar_metadados_previsoes(self):
        """Carrega metadados das previsões mais recentes"""
        try:
            arquivos_metadados = list(
                DADOS_GOLD_PATH.glob("previsoes_demanda_*_metadados.json")
            )
            if arquivos_metadados:
                arquivo_metadados_mais_recente = max(
                    arquivos_metadados, key=os.path.getctime
                )
                with open(arquivo_metadados_mais_recente, "r", encoding="utf-8") as f:
                    return json.load(f)
            return None
        except Exception as e:
            st.sidebar.warning(f"⚠️ Erro ao carregar metadados: {str(e)}")
            return None

    def _criar_grafico_historico_apenas(self, meses_historico):
        """Cria gráfico apenas com dados históricos"""
        fig = go.Figure()

        if self.dados_mensais is not None:
            # Filtrar últimos N meses históricos
            dados_historicos = self.dados_mensais.tail(meses_historico).copy()

            fig.add_trace(
                go.Scatter(
                    x=dados_historicos["data"],
                    y=dados_historicos["demanda_total"],
                    mode="lines+markers",
                    name="Demanda Histórica",
                    line=dict(color="#1f77b4", width=3),
                    marker=dict(size=8),
                    hovertemplate="<b>%{x|%b/%Y}</b><br>Demanda: %{y:,.0f} bolos<extra></extra>",
                )
            )

        fig.update_layout(
            title=f"Demanda Histórica - Últimos {meses_historico} Meses",
            xaxis_title="Data",
            yaxis_title="Demanda (bolos)",
            hovermode="x unified",
            showlegend=True,
            height=500,
        )

        return fig

    def _criar_grafico_previsoes_apenas(self, mostrar_ic_95, mostrar_ic_80):
        """Cria gráfico apenas com previsões futuras"""
        fig = go.Figure()

        # Linha de previsão principal
        fig.add_trace(
            go.Scatter(
                x=self.previsoes["data"],
                y=self.previsoes["previsao_demanda"],
                mode="lines+markers",
                name="Previsão de Demanda",
                line=dict(color="#ff7f0e", width=3),
                marker=dict(size=10, symbol="diamond"),
                hovertemplate="<b>%{x|%b/%Y}</b><br>Previsão: %{y:,.0f} bolos<extra></extra>",
            )
        )

        # Intervalos de confiança 95%
        if mostrar_ic_95 and "limite_inferior_95" in self.previsoes.columns:
            fig.add_trace(
                go.Scatter(
                    x=self.previsoes["data"],
                    y=self.previsoes["limite_superior_95"],
                    mode="lines",
                    line=dict(width=0),
                    showlegend=False,
                    hoverinfo="skip",
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=self.previsoes["data"],
                    y=self.previsoes["limite_inferior_95"],
                    mode="lines",
                    line=dict(width=0),
                    name="Intervalo 95%",
                    fill="tonexty",
                    fillcolor="rgba(255, 127, 14, 0.2)",
                    hovertemplate="<b>%{x|%b/%Y}</b><br>IC 95%: %{y:,.0f} - "
                    + "%{customdata:,.0f} bolos<extra></extra>",
                    customdata=self.previsoes["limite_superior_95"],
                )
            )

        # Intervalos de confiança 80%
        if mostrar_ic_80 and "limite_inferior_80" in self.previsoes.columns:
            fig.add_trace(
                go.Scatter(
                    x=self.previsoes["data"],
                    y=self.previsoes["limite_superior_80"],
                    mode="lines",
                    line=dict(width=0),
                    showlegend=False,
                    hoverinfo="skip",
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=self.previsoes["data"],
                    y=self.previsoes["limite_inferior_80"],
                    mode="lines",
                    line=dict(width=0),
                    name="Intervalo 80%",
                    fill="tonexty",
                    fillcolor="rgba(255, 127, 14, 0.4)",
                    hovertemplate="<b>%{x|%b/%Y}</b><br>IC 80%: %{y:,.0f} - "
                    + "%{customdata:,.0f} bolos<extra></extra>",
                    customdata=self.previsoes["limite_superior_80"],
                )
            )

        fig.update_layout(
            title="Previsões de Demanda Futura",
            xaxis_title="Data",
            yaxis_title="Demanda Prevista (bolos)",
            hovermode="x unified",
            showlegend=True,
            height=500,
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1
            ),
        )

        return fig

    def _criar_grafico_historico_previsoes(
        self, mostrar_ic_95, mostrar_ic_80, mostrar_historico, meses_historico
    ):
        """Cria gráfico combinando dados históricos e previsões"""
        fig = go.Figure()

        # Dados históricos (se solicitado)
        if mostrar_historico and self.dados_mensais is not None:
            # Filtrar últimos N meses históricos
            dados_historicos = self.dados_mensais.tail(meses_historico).copy()

            fig.add_trace(
                go.Scatter(
                    x=dados_historicos["data"],
                    y=dados_historicos["demanda_total"],
                    mode="lines+markers",
                    name="Demanda Histórica",
                    line=dict(color="#1f77b4", width=3),
                    marker=dict(size=6),
                    hovertemplate="<b>%{x}</b><br>Demanda Histórica: %{y:,.0f} bolos<extra></extra>",
                )
            )

        # Linha de previsão principal
        fig.add_trace(
            go.Scatter(
                x=self.previsoes["data"],
                y=self.previsoes["previsao_demanda"],
                mode="lines+markers",
                name="Previsão de Demanda",
                line=dict(color="#ff7f0e", width=3, dash="dash"),
                marker=dict(size=8, symbol="diamond"),
                hovertemplate="<b>%{x}</b><br>Previsão: %{y:,.0f} bolos<extra></extra>",
            )
        )

        # Intervalos de confiança 95%
        if mostrar_ic_95 and "limite_inferior_95" in self.previsoes.columns:
            fig.add_trace(
                go.Scatter(
                    x=self.previsoes["data"],
                    y=self.previsoes["limite_superior_95"],
                    mode="lines",
                    line=dict(width=0),
                    showlegend=False,
                    hoverinfo="skip",
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=self.previsoes["data"],
                    y=self.previsoes["limite_inferior_95"],
                    mode="lines",
                    line=dict(width=0),
                    name="Intervalo 95%",
                    fill="tonexty",
                    fillcolor="rgba(255, 127, 14, 0.2)",
                    hovertemplate="<b>%{x}</b><br>IC 95%: %{y:,.0f} - "
                    + "%{customdata:,.0f} bolos<extra></extra>",
                    customdata=self.previsoes["limite_superior_95"],
                )
            )

        # Intervalos de confiança 80%
        if mostrar_ic_80 and "limite_inferior_80" in self.previsoes.columns:
            fig.add_trace(
                go.Scatter(
                    x=self.previsoes["data"],
                    y=self.previsoes["limite_superior_80"],
                    mode="lines",
                    line=dict(width=0),
                    showlegend=False,
                    hoverinfo="skip",
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=self.previsoes["data"],
                    y=self.previsoes["limite_inferior_80"],
                    mode="lines",
                    line=dict(width=0),
                    name="Intervalo 80%",
                    fill="tonexty",
                    fillcolor="rgba(255, 127, 14, 0.4)",
                    hovertemplate="<b>%{x}</b><br>IC 80%: %{y:,.0f} - "
                    + "%{customdata:,.0f} bolos<extra></extra>",
                    customdata=self.previsoes["limite_superior_80"],
                )
            )

        # Linha vertical separando histórico de previsões
        if mostrar_historico and self.dados_mensais is not None:
            try:
                ultima_data_historica = self.dados_mensais["data"].max()

                # Usar add_shape em vez de add_vline para maior compatibilidade
                fig.add_shape(
                    type="line",
                    x0=ultima_data_historica,
                    x1=ultima_data_historica,
                    y0=0,
                    y1=1,
                    yref="paper",
                    line=dict(color="gray", width=2, dash="dot"),
                )

                # Adicionar anotação separadamente
                fig.add_annotation(
                    x=ultima_data_historica,
                    y=1,
                    yref="paper",
                    text="Fim do Histórico",
                    showarrow=False,
                    yshift=10,
                    font=dict(size=10, color="gray"),
                )
            except Exception as e:
                # Se houver erro, não adicionar a linha vertical
                print(f"Aviso: Não foi possível adicionar linha vertical: {e}")
                pass
            except Exception as e:
                # Se houver erro, não adicionar a linha vertical
                print(f"Aviso: Não foi possível adicionar linha vertical: {e}")
                pass

        fig.update_layout(
            title="Demanda Histórica vs Previsões Futuras",
            xaxis_title="Data",
            yaxis_title="Demanda (bolos)",
            hovermode="x unified",
            showlegend=True,
            height=600,
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1
            ),
        )

        return fig

    def _criar_grafico_intervalos_confianca(self):
        """Cria gráfico mostrando a largura dos intervalos de confiança"""
        # Calcular larguras dos intervalos
        previsoes_com_larguras = self.previsoes.copy()

        if "limite_inferior_95" in previsoes_com_larguras.columns:
            previsoes_com_larguras["largura_ic_95"] = (
                previsoes_com_larguras["limite_superior_95"]
                - previsoes_com_larguras["limite_inferior_95"]
            )

            # DEBUG: Mostrar valores calculados
            st.write("DEBUG - Larguras IC 95% calculadas:")
            st.write(
                previsoes_com_larguras[
                    [
                        "data",
                        "limite_inferior_95",
                        "limite_superior_95",
                        "largura_ic_95",
                    ]
                ]
            )

        if "limite_inferior_80" in previsoes_com_larguras.columns:
            previsoes_com_larguras["largura_ic_80"] = (
                previsoes_com_larguras["limite_superior_80"]
                - previsoes_com_larguras["limite_inferior_80"]
            )

        fig = go.Figure()

        # Gráfico de barras para largura dos intervalos
        if "largura_ic_95" in previsoes_com_larguras.columns:
            fig.add_trace(
                go.Bar(
                    x=previsoes_com_larguras["data"],
                    y=previsoes_com_larguras["largura_ic_95"],
                    name="Largura IC 95%",
                    marker_color="rgba(255, 127, 14, 0.6)",
                    hovertemplate="<b>%{x}</b><br>Largura IC 95%: %{y:,.0f} bolos<extra></extra>",
                )
            )

        if "largura_ic_80" in previsoes_com_larguras.columns:
            fig.add_trace(
                go.Bar(
                    x=previsoes_com_larguras["data"],
                    y=previsoes_com_larguras["largura_ic_80"],
                    name="Largura IC 80%",
                    marker_color="rgba(255, 127, 14, 0.8)",
                    hovertemplate="<b>%{x}</b><br>Largura IC 80%: %{y:,.0f} bolos<extra></extra>",
                )
            )

        fig.update_layout(
            title="Largura dos Intervalos de Confiança",
            xaxis_title="Data",
            yaxis_title="Largura do Intervalo (bolos)",
            showlegend=True,
            height=400,
            barmode="group",
        )

        return fig

    def _mostrar_metricas_confianca(self):
        """Mostra métricas de confiança das previsões"""
        st.markdown("**📊 Métricas de Confiança:**")

        if "limite_inferior_95" in self.previsoes.columns:
            # Largura média dos intervalos
            largura_media_95 = (
                self.previsoes["limite_superior_95"]
                - self.previsoes["limite_inferior_95"]
            ).mean()

            largura_media_80 = (
                (
                    self.previsoes["limite_superior_80"]
                    - self.previsoes["limite_inferior_80"]
                ).mean()
                if "limite_inferior_80" in self.previsoes.columns
                else 0
            )

            st.metric(
                "📏 Largura Média IC 95%",
                f"{largura_media_95:,.0f} bolos",
                help="Largura média dos intervalos de confiança de 95%",
            )

            if largura_media_80 > 0:
                st.metric(
                    "📏 Largura Média IC 80%",
                    f"{largura_media_80:,.0f} bolos",
                    help="Largura média dos intervalos de confiança de 80%",
                )

            # Coeficiente de variação das previsões
            cv_previsoes = (
                self.previsoes["previsao_demanda"].std()
                / self.previsoes["previsao_demanda"].mean()
            ) * 100

            st.metric(
                "📊 Coeficiente de Variação",
                f"{cv_previsoes:.1f}%",
                help="Variabilidade relativa das previsões",
            )

            # Incerteza relativa média
            incerteza_relativa = (
                largura_media_95 / self.previsoes["previsao_demanda"].mean()
            ) * 100

            st.metric(
                "🎯 Incerteza Relativa Média",
                f"{incerteza_relativa:.1f}%",
                help="Incerteza média como percentual da previsão",
            )

    def _formatar_tabela_previsoes(self):
        """Formata tabela de previsões para exibição"""
        previsoes_formatadas = self.previsoes.copy()

        # Formatar data
        previsoes_formatadas["Data"] = previsoes_formatadas["data"].dt.strftime("%b/%Y")

        # Formatar valores numéricos
        previsoes_formatadas["Previsão"] = previsoes_formatadas[
            "previsao_demanda"
        ].apply(lambda x: f"{x:,.0f}")

        if "limite_inferior_95" in previsoes_formatadas.columns:
            previsoes_formatadas["IC 95% Inferior"] = previsoes_formatadas[
                "limite_inferior_95"
            ].apply(lambda x: f"{x:,.0f}")
            previsoes_formatadas["IC 95% Superior"] = previsoes_formatadas[
                "limite_superior_95"
            ].apply(lambda x: f"{x:,.0f}")

        if "limite_inferior_80" in previsoes_formatadas.columns:
            previsoes_formatadas["IC 80% Inferior"] = previsoes_formatadas[
                "limite_inferior_80"
            ].apply(lambda x: f"{x:,.0f}")
            previsoes_formatadas["IC 80% Superior"] = previsoes_formatadas[
                "limite_superior_80"
            ].apply(lambda x: f"{x:,.0f}")

        # Selecionar colunas para exibição
        colunas_exibir = ["Data", "Previsão"]
        if "IC 95% Inferior" in previsoes_formatadas.columns:
            colunas_exibir.extend(["IC 95% Inferior", "IC 95% Superior"])
        if "IC 80% Inferior" in previsoes_formatadas.columns:
            colunas_exibir.extend(["IC 80% Inferior", "IC 80% Superior"])

        return previsoes_formatadas[colunas_exibir]

    def _mostrar_comparacao_padroes_historicos(self):
        """Mostra comparação das previsões com padrões históricos"""
        if self.dados_mensais is None:
            st.warning("⚠️ Dados históricos não disponíveis para comparação.")
            return

        # Calcular estatísticas históricas por mês
        estatisticas_mensais = (
            self.dados_mensais.groupby("mes")["demanda_total"]
            .agg(["mean", "std", "min", "max"])
            .reset_index()
        )

        # Adicionar previsões por mês
        previsoes_por_mes = self.previsoes.copy()
        previsoes_por_mes = previsoes_por_mes.merge(
            estatisticas_mensais, on="mes", how="left"
        )

        # Obter o último valor registrado para cada mês
        dados_mensais_com_ano = self.dados_mensais.copy()
        dados_mensais_com_ano["ano"] = dados_mensais_com_ano["data"].dt.year

        ultimo_valor_por_mes = (
            dados_mensais_com_ano.sort_values("ano")
            .groupby("mes")["demanda_total"]
            .last()
            .reset_index()
            .rename(columns={"demanda_total": "ultimo_valor_registrado"})
        )

        previsoes_por_mes = previsoes_por_mes.merge(
            ultimo_valor_por_mes, on="mes", how="left"
        )

        # Calcular o valor absoluto da previsão (incremento + último valor)
        previsoes_por_mes["previsao_valor_absoluto"] = (
            previsoes_por_mes["ultimo_valor_registrado"]
            + previsoes_por_mes["previsao_demanda"]
        )

        # Calcular desvios usando o valor absoluto da previsão vs média histórica
        previsoes_por_mes["desvio_absoluto"] = (
            previsoes_por_mes["previsao_valor_absoluto"] - previsoes_por_mes["mean"]
        )
        previsoes_por_mes["desvio_percentual"] = (
            previsoes_por_mes["desvio_absoluto"] / previsoes_por_mes["mean"]
        ) * 100

        # Mapear nomes dos meses para os gráficos
        nomes_meses = {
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
        previsoes_por_mes["mes_nome"] = previsoes_por_mes["mes"].map(nomes_meses)

        # Criar dois gráficos separados
        col1, col2 = st.columns(2)

        with col1:
            # Gráfico 1: Padrões Históricos
            fig_historico = go.Figure()

            fig_historico.add_trace(
                go.Scatter(
                    x=previsoes_por_mes["mes_nome"],
                    y=previsoes_por_mes["mean"],
                    mode="lines+markers",
                    name="Média Histórica",
                    line=dict(color="#1f77b4", width=3),
                    marker=dict(size=8),
                    hovertemplate="<b>%{x}</b><br>Média: %{y:,.0f} bolos<extra></extra>",
                )
            )

            # Faixa de variação histórica (min-max)
            fig_historico.add_trace(
                go.Scatter(
                    x=previsoes_por_mes["mes_nome"],
                    y=previsoes_por_mes["max"],
                    mode="lines",
                    line=dict(width=0),
                    showlegend=False,
                    hoverinfo="skip",
                )
            )
            fig_historico.add_trace(
                go.Scatter(
                    x=previsoes_por_mes["mes_nome"],
                    y=previsoes_por_mes["min"],
                    mode="lines",
                    line=dict(width=0),
                    name="Faixa (Min-Max)",
                    fill="tonexty",
                    fillcolor="rgba(31, 119, 180, 0.2)",
                    hovertemplate="<b>%{x}</b><br>Min: %{y:,.0f}<br>Max: %{customdata:,.0f} bolos<extra></extra>",
                    customdata=previsoes_por_mes["max"],
                )
            )

            fig_historico.update_layout(
                title="📊 Padrões Históricos por Mês",
                xaxis_title="Mês",
                yaxis_title="Demanda Histórica (bolos)",
                showlegend=True,
                height=450,
            )

            st.plotly_chart(fig_historico, use_container_width=True)

        with col2:
            # Gráfico 2: Previsões Futuras
            fig_previsoes = go.Figure()

            fig_previsoes.add_trace(
                go.Scatter(
                    x=previsoes_por_mes["mes_nome"],
                    y=previsoes_por_mes["previsao_demanda"],
                    mode="lines+markers",
                    name="Previsões",
                    line=dict(color="#ff7f0e", width=3),
                    marker=dict(size=10, symbol="diamond"),
                    hovertemplate="<b>%{x}</b><br>Previsão: %{y:,.0f} bolos<extra></extra>",
                )
            )

            fig_previsoes.update_layout(
                title="🔮 Previsões por Mês",
                xaxis_title="Mês",
                yaxis_title="Demanda Prevista (bolos)",
                showlegend=True,
                height=450,
            )

            st.plotly_chart(fig_previsoes, use_container_width=True)

        # Tabela de desvios
        st.markdown("**📊 Análise de Desvios:**")

        desvios_formatados = previsoes_por_mes[
            [
                "mes",
                "previsao_valor_absoluto",
                "mean",
                "desvio_absoluto",
                "desvio_percentual",
            ]
        ].copy()

        # Mapear nomes dos meses
        nomes_meses = {
            1: "Janeiro",
            2: "Fevereiro",
            3: "Março",
            4: "Abril",
            5: "Maio",
            6: "Junho",
            7: "Julho",
            8: "Agosto",
            9: "Setembro",
            10: "Outubro",
            11: "Novembro",
            12: "Dezembro",
        }

        desvios_formatados["Mês"] = desvios_formatados["mes"].map(nomes_meses)
        desvios_formatados["Previsão"] = desvios_formatados[
            "previsao_valor_absoluto"
        ].apply(lambda x: f"{x:,.0f}")
        desvios_formatados["Média Histórica"] = desvios_formatados["mean"].apply(
            lambda x: f"{x:,.0f}"
        )
        desvios_formatados["Desvio Absoluto"] = desvios_formatados[
            "desvio_absoluto"
        ].apply(lambda x: f"{x:+,.0f}")
        desvios_formatados["Desvio %"] = desvios_formatados["desvio_percentual"].apply(
            lambda x: f"{x:+.1f}%"
        )

        st.dataframe(
            desvios_formatados[
                ["Mês", "Previsão", "Média Histórica", "Desvio Absoluto", "Desvio %"]
            ],
            width="stretch",
        )

    def _mostrar_informacoes_tecnicas(self, metadados):
        """Mostra informações técnicas do modelo"""
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**🤖 Informações do Modelo:**")

            modelo_info = metadados.get("metadados", {})

            st.write(f"**Modelo:** {modelo_info.get('modelo_utilizado', 'N/A')}")
            st.write(
                f"**Features Utilizadas:** {modelo_info.get('features_utilizadas', 'N/A')}"
            )
            st.write(
                f"**Última Data Histórica:** {modelo_info.get('ultima_data_historica', 'N/A')}"
            )
            st.write(
                f"**Intervalos de Confiança:** {'Sim' if modelo_info.get('incluir_intervalos_confianca', False) else 'Não'}"
            )

        with col2:
            st.markdown("**📈 Métricas de Validação:**")

            validacao_info = metadados.get("validacao", {})

            if validacao_info:
                for metrica, valor in validacao_info.items():
                    if isinstance(valor, (int, float)):
                        st.write(f"**{metrica.upper()}:** {valor:.4f}")
                    else:
                        st.write(f"**{metrica}:** {valor}")
            else:
                st.write("Métricas de validação não disponíveis")

    def mostrar_analise_custos(self):
        """Exibe visualizações de custos mensais por categoria e comparações"""
        st.title("💰 Análise de Custos")

        if not self.dados_carregados:
            st.warning("⚠️ Carregue os dados primeiro usando a barra lateral.")
            return

        if self.custos_mensais is None:
            st.error("❌ Dados de custos mensais não disponíveis.")
            st.info(
                "💡 Execute o script de agregação de dados para gerar os custos mensais."
            )
            return

        # Carregar dados de estimativas de custos futuros
        estimativas_custos = self._carregar_estimativas_custos_futuros()

        # Filtros na sidebar
        st.sidebar.markdown("---")
        st.sidebar.subheader("🔍 Filtros de Custos")

        # Filtro de período
        try:
            data_min = self.custos_mensais["data"].min().date()
            data_max = self.custos_mensais["data"].max().date()
        except Exception as e:
            # Fallback se houver problema com as datas
            data_min = pd.to_datetime(self.custos_mensais["data"].min()).date()
            data_max = pd.to_datetime(self.custos_mensais["data"].max()).date()

        col1, col2 = st.sidebar.columns(2)
        with col1:
            data_inicio = st.date_input(
                "Data Início",
                value=data_min,
                min_value=data_min,
                max_value=data_max,
                key="custos_data_inicio",
            )
        with col2:
            data_fim = st.date_input(
                "Data Fim",
                value=data_max,
                min_value=data_min,
                max_value=data_max,
                key="custos_data_fim",
            )

        # Opções de visualização
        st.sidebar.markdown("---")
        st.sidebar.subheader("⚙️ Opções de Visualização")

        mostrar_projecoes = st.sidebar.checkbox(
            "📈 Mostrar Projeções Futuras", value=True, key="custos_mostrar_projecoes"
        )
        mostrar_breakdown = st.sidebar.checkbox(
            "🥧 Mostrar Breakdown por Categoria",
            value=True,
            key="custos_mostrar_breakdown",
        )
        mostrar_tendencias = st.sidebar.checkbox(
            "📊 Mostrar Tendências", value=True, key="custos_mostrar_tendencias"
        )

        # Filtrar dados pelo período selecionado
        custos_filtrados = self.custos_mensais[
            (self.custos_mensais["data"].dt.date >= data_inicio)
            & (self.custos_mensais["data"].dt.date <= data_fim)
        ].copy()

        if len(custos_filtrados) == 0:
            st.warning("⚠️ Nenhum dado de custo encontrado para o período selecionado.")
            return

        # Métricas principais de custos
        self._mostrar_metricas_custos(custos_filtrados, estimativas_custos)

        st.markdown("---")

        # Gráfico principal: Custos mensais por categoria
        st.subheader("📈 Custos Mensais por Categoria")

        fig_historico, fig_projecoes = self._criar_grafico_custos_categoria(
            custos_filtrados, estimativas_custos, mostrar_projecoes
        )

        if mostrar_projecoes and fig_projecoes is not None:
            # Mostrar ambos os gráficos lado a lado
            col1, col2 = st.columns(2)

            with col1:
                st.plotly_chart(fig_historico, use_container_width=True)

            with col2:
                st.plotly_chart(fig_projecoes, use_container_width=True)
        else:
            # Mostrar apenas o gráfico histórico em largura total
            st.plotly_chart(fig_historico, use_container_width=True)

        # Breakdown de custos
        if mostrar_breakdown:
            st.subheader("🥧 Breakdown de Custos por Categoria")

            col1, col2 = st.columns(2)

            with col1:
                # Gráfico de pizza para período selecionado
                fig_pizza = self._criar_grafico_pizza_custos(custos_filtrados)
                st.plotly_chart(fig_pizza, width="stretch")

            with col2:
                # Gráfico de barras empilhadas
                fig_barras = self._criar_grafico_barras_custos(custos_filtrados)
                st.plotly_chart(fig_barras, width="stretch")

        # Comparação histórico vs projetado
        if mostrar_projecoes and estimativas_custos is not None:
            st.subheader("📊 Comparação: Histórico vs Projetado")

            fig_historico, fig_projetado = self._criar_grafico_comparacao_custos(
                custos_filtrados, estimativas_custos
            )

            if fig_historico is not None and fig_projetado is not None:
                col1, col2 = st.columns(2)

                with col1:
                    st.plotly_chart(fig_historico, use_container_width=True)

                with col2:
                    st.plotly_chart(fig_projetado, use_container_width=True)

        # Análise de tendências
        if mostrar_tendencias:
            st.subheader("📈 Análise de Tendências")

            col1, col2 = st.columns(2)

            with col1:
                # Tendência de custos totais
                fig_tendencia_total = self._criar_grafico_tendencia_custos_total(
                    custos_filtrados
                )
                st.plotly_chart(fig_tendencia_total, width="stretch")

            with col2:
                # Participação percentual ao longo do tempo
                fig_participacao = self._criar_grafico_participacao_custos(
                    custos_filtrados
                )
                st.plotly_chart(fig_participacao, width="stretch")

        # Tabela detalhada de custos
        st.subheader("📋 Detalhamento de Custos")
        tabela_custos = self._criar_tabela_custos_detalhada(custos_filtrados)
        st.dataframe(tabela_custos, width="stretch")

    def _carregar_estimativas_custos_futuros(self):
        """Carrega as estimativas de custos futuros mais recentes"""
        try:
            arquivos_estimativas = list(
                DADOS_GOLD_PATH.glob("relatorio_estimativa_custos_futuros_*.json")
            )
            if arquivos_estimativas:
                arquivo_mais_recente = max(arquivos_estimativas, key=os.path.getctime)
                with open(arquivo_mais_recente, "r", encoding="utf-8") as f:
                    estimativas = json.load(f)
                st.sidebar.success(
                    f"✅ Estimativas de custos carregadas ({arquivo_mais_recente.name})"
                )
                return estimativas
            else:
                st.sidebar.warning("⚠️ Estimativas de custos futuros não encontradas")
                return None
        except Exception as e:
            st.sidebar.warning(f"⚠️ Erro ao carregar estimativas: {str(e)}")
            return None

    def _mostrar_metricas_custos(self, custos_filtrados, estimativas_custos):
        """Mostra métricas principais de custos"""
        col1, col2, col3, col4 = st.columns(4)

        # Custo total no período
        custo_total_periodo = custos_filtrados["custo_total_mensal"].sum()
        with col1:
            st.metric(
                "💰 Custo Total no Período",
                f"R$ {custo_total_periodo:,.2f}",
                help="Custo total de produção no período selecionado",
            )

        # Custo médio mensal
        custo_medio_mensal = custos_filtrados["custo_total_mensal"].mean()
        with col2:
            st.metric(
                "📊 Custo Médio Mensal",
                f"R$ {custo_medio_mensal:,.2f}",
                help="Custo médio mensal no período selecionado",
            )

        # Maior categoria de custo
        categorias_custo = {
            "Ingredientes": custos_filtrados["custo_ingredientes_mensal"].sum(),
            "Mão de Obra": custos_filtrados["custo_mao_obra_mensal"].sum(),
            "Energia": custos_filtrados["custo_energia_mensal"].sum(),
            "Logística": custos_filtrados["custo_logistica_mensal"].sum(),
        }
        maior_categoria = max(categorias_custo, key=categorias_custo.get)
        with col3:
            st.metric(
                "🏆 Maior Categoria",
                maior_categoria,
                f"R$ {categorias_custo[maior_categoria]:,.2f}",
                help="Categoria com maior custo no período",
            )

        # Projeção futura (se disponível)
        if estimativas_custos is not None:
            try:
                custos_projetados = estimativas_custos.get("projecoes_custos", {}).get(
                    "custos_projetados", []
                )
                if custos_projetados:
                    custo_futuro_total = sum(
                        item["custo_total_projetado"] for item in custos_projetados
                    )
                    with col4:
                        st.metric(
                            "🔮 Projeção Futura",
                            f"R$ {custo_futuro_total:,.2f}",
                            help="Custo total projetado para os próximos 12 meses",
                        )
                else:
                    with col4:
                        st.metric("🔮 Projeção Futura", "N/A")
            except Exception:
                with col4:
                    st.metric("🔮 Projeção Futura", "N/A")
        else:
            with col4:
                st.metric("🔮 Projeção Futura", "N/A")

    def _criar_grafico_custos_categoria(
        self, custos_filtrados, estimativas_custos, mostrar_projecoes
    ):
        """Cria gráficos separados dos custos mensais por categoria (histórico e projeções)"""
        # Cores para cada categoria
        cores = {
            "Ingredientes": "#1f77b4",
            "Mão de Obra": "#ff7f0e",
            "Energia": "#2ca02c",
            "Logística": "#d62728",
            "Total": "#9467bd",
        }

        # Gráfico 1: Dados históricos
        fig_historico = go.Figure()

        fig_historico.add_trace(
            go.Scatter(
                x=custos_filtrados["data"],
                y=custos_filtrados["custo_ingredientes_mensal"],
                mode="lines+markers",
                name="Ingredientes",
                line=dict(color=cores["Ingredientes"], width=2),
                hovertemplate="<b>%{x|%b/%Y}</b><br>Ingredientes: R$ %{y:,.2f}<extra></extra>",
            )
        )

        fig_historico.add_trace(
            go.Scatter(
                x=custos_filtrados["data"],
                y=custos_filtrados["custo_mao_obra_mensal"],
                mode="lines+markers",
                name="Mão de Obra",
                line=dict(color=cores["Mão de Obra"], width=2),
                hovertemplate="<b>%{x|%b/%Y}</b><br>Mão de Obra: R$ %{y:,.2f}<extra></extra>",
            )
        )

        fig_historico.add_trace(
            go.Scatter(
                x=custos_filtrados["data"],
                y=custos_filtrados["custo_energia_mensal"],
                mode="lines+markers",
                name="Energia",
                line=dict(color=cores["Energia"], width=2),
                hovertemplate="<b>%{x|%b/%Y}</b><br>Energia: R$ %{y:,.2f}<extra></extra>",
            )
        )

        fig_historico.add_trace(
            go.Scatter(
                x=custos_filtrados["data"],
                y=custos_filtrados["custo_logistica_mensal"],
                mode="lines+markers",
                name="Logística",
                line=dict(color=cores["Logística"], width=2),
                hovertemplate="<b>%{x|%b/%Y}</b><br>Logística: R$ %{y:,.2f}<extra></extra>",
            )
        )

        fig_historico.add_trace(
            go.Scatter(
                x=custos_filtrados["data"],
                y=custos_filtrados["custo_total_mensal"],
                mode="lines+markers",
                name="Total",
                line=dict(color=cores["Total"], width=3),
                hovertemplate="<b>%{x|%b/%Y}</b><br>Total: R$ %{y:,.2f}<extra></extra>",
            )
        )

        fig_historico.update_layout(
            title="📊 Custos Históricos por Categoria",
            xaxis_title="Data",
            yaxis_title="Custo (R$)",
            hovermode="x unified",
            showlegend=True,
            height=500,
        )

        # Gráfico 2: Projeções (se disponível)
        fig_projecoes = None
        if mostrar_projecoes and estimativas_custos is not None:
            try:
                custos_projetados = estimativas_custos.get("projecoes_custos", {}).get(
                    "custos_projetados", []
                )
                if custos_projetados:
                    fig_projecoes = go.Figure()

                    datas_projecao = [
                        pd.to_datetime(item["data"]) for item in custos_projetados
                    ]

                    # Projeções por categoria
                    fig_projecoes.add_trace(
                        go.Scatter(
                            x=datas_projecao,
                            y=[
                                item["custo_ingredientes_projetado"]
                                for item in custos_projetados
                            ],
                            mode="lines+markers",
                            name="Ingredientes",
                            line=dict(color=cores["Ingredientes"], width=2),
                            hovertemplate="<b>%{x|%b/%Y}</b><br>Ingredientes: R$ %{y:,.2f}<extra></extra>",
                        )
                    )

                    fig_projecoes.add_trace(
                        go.Scatter(
                            x=datas_projecao,
                            y=[
                                item["custo_mao_obra_projetado"]
                                for item in custos_projetados
                            ],
                            mode="lines+markers",
                            name="Mão de Obra",
                            line=dict(color=cores["Mão de Obra"], width=2),
                            hovertemplate="<b>%{x|%b/%Y}</b><br>Mão de Obra: R$ %{y:,.2f}<extra></extra>",
                        )
                    )

                    fig_projecoes.add_trace(
                        go.Scatter(
                            x=datas_projecao,
                            y=[
                                item["custo_energia_projetado"]
                                for item in custos_projetados
                            ],
                            mode="lines+markers",
                            name="Energia",
                            line=dict(color=cores["Energia"], width=2),
                            hovertemplate="<b>%{x|%b/%Y}</b><br>Energia: R$ %{y:,.2f}<extra></extra>",
                        )
                    )

                    fig_projecoes.add_trace(
                        go.Scatter(
                            x=datas_projecao,
                            y=[
                                item["custo_logistica_projetado"]
                                for item in custos_projetados
                            ],
                            mode="lines+markers",
                            name="Logística",
                            line=dict(color=cores["Logística"], width=2),
                            hovertemplate="<b>%{x|%b/%Y}</b><br>Logística: R$ %{y:,.2f}<extra></extra>",
                        )
                    )

                    fig_projecoes.add_trace(
                        go.Scatter(
                            x=datas_projecao,
                            y=[
                                item["custo_total_projetado"]
                                for item in custos_projetados
                            ],
                            mode="lines+markers",
                            name="Total",
                            line=dict(color=cores["Total"], width=3),
                            hovertemplate="<b>%{x|%b/%Y}</b><br>Total: R$ %{y:,.2f}<extra></extra>",
                        )
                    )

                    fig_projecoes.update_layout(
                        title="🔮 Projeções de Custos por Categoria",
                        xaxis_title="Data",
                        yaxis_title="Custo Projetado (R$)",
                        hovermode="x unified",
                        showlegend=True,
                        height=500,
                    )
            except Exception as e:
                st.sidebar.warning(f"⚠️ Erro ao criar projeções: {str(e)}")

        return fig_historico, fig_projecoes

    def _criar_grafico_pizza_custos(self, custos_filtrados):
        """Cria gráfico de pizza com breakdown de custos"""
        # Calcular totais por categoria no período
        totais_categoria = {
            "Ingredientes": custos_filtrados["custo_ingredientes_mensal"].sum(),
            "Mão de Obra": custos_filtrados["custo_mao_obra_mensal"].sum(),
            "Energia": custos_filtrados["custo_energia_mensal"].sum(),
            "Logística": custos_filtrados["custo_logistica_mensal"].sum(),
        }

        fig = px.pie(
            values=list(totais_categoria.values()),
            names=list(totais_categoria.keys()),
            title="Distribuição de Custos por Categoria",
            color_discrete_sequence=["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"],
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label",
            hovertemplate="<b>%{label}</b><br>Valor: R$ %{value:,.2f}<br>Percentual: %{percent}<extra></extra>",
        )

        fig.update_layout(height=400)

        return fig

    def _criar_grafico_barras_custos(self, custos_filtrados):
        """Cria gráfico de barras empilhadas dos custos mensais"""
        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=custos_filtrados["data"],
                y=custos_filtrados["custo_ingredientes_mensal"],
                name="Ingredientes",
                marker_color="#1f77b4",
                hovertemplate="<b>%{x}</b><br>Ingredientes: R$ %{y:,.2f}<extra></extra>",
            )
        )

        fig.add_trace(
            go.Bar(
                x=custos_filtrados["data"],
                y=custos_filtrados["custo_mao_obra_mensal"],
                name="Mão de Obra",
                marker_color="#ff7f0e",
                hovertemplate="<b>%{x}</b><br>Mão de Obra: R$ %{y:,.2f}<extra></extra>",
            )
        )

        fig.add_trace(
            go.Bar(
                x=custos_filtrados["data"],
                y=custos_filtrados["custo_energia_mensal"],
                name="Energia",
                marker_color="#2ca02c",
                hovertemplate="<b>%{x}</b><br>Energia: R$ %{y:,.2f}<extra></extra>",
            )
        )

        fig.add_trace(
            go.Bar(
                x=custos_filtrados["data"],
                y=custos_filtrados["custo_logistica_mensal"],
                name="Logística",
                marker_color="#d62728",
                hovertemplate="<b>%{x}</b><br>Logística: R$ %{y:,.2f}<extra></extra>",
            )
        )

        fig.update_layout(
            title="Custos Mensais Empilhados por Categoria",
            xaxis_title="Data",
            yaxis_title="Custo (R$)",
            barmode="stack",
            showlegend=True,
            height=400,
        )

        return fig

    def _criar_grafico_comparacao_custos(self, custos_filtrados, estimativas_custos):
        """Cria gráficos separados comparando custos históricos vs projetados"""
        try:
            custos_projetados = estimativas_custos.get("projecoes_custos", {}).get(
                "custos_projetados", []
            )
            if not custos_projetados:
                st.warning("⚠️ Dados de projeção não disponíveis para comparação.")
                return None, None

            # Dados históricos (últimos 12 meses)
            custos_recentes = custos_filtrados.tail(12).copy()

            # Dados projetados
            datas_projecao = [
                pd.to_datetime(item["data"]) for item in custos_projetados
            ]
            custos_projecao = [
                item["custo_total_projetado"] for item in custos_projetados
            ]

            # Gráfico 1: Custos Históricos
            fig_historico = go.Figure()

            fig_historico.add_trace(
                go.Bar(
                    x=custos_recentes["data"],
                    y=custos_recentes["custo_total_mensal"],
                    name="Histórico",
                    marker_color="#1f77b4",
                    opacity=0.8,
                    hovertemplate="<b>%{x|%b/%Y}</b><br>Custo: R$ %{y:,.2f}<extra></extra>",
                )
            )

            fig_historico.update_layout(
                title="💰 Custos Históricos (Últimos 12 Meses)",
                xaxis_title="Data",
                yaxis_title="Custo Total (R$)",
                showlegend=True,
                height=450,
            )

            # Gráfico 2: Custos Projetados
            fig_projetado = go.Figure()

            fig_projetado.add_trace(
                go.Bar(
                    x=datas_projecao,
                    y=custos_projecao,
                    name="Projetado",
                    marker_color="#ff7f0e",
                    opacity=0.8,
                    hovertemplate="<b>%{x|%b/%Y}</b><br>Projeção: R$ %{y:,.2f}<extra></extra>",
                )
            )

            fig_projetado.update_layout(
                title="🔮 Custos Projetados (Próximos Meses)",
                xaxis_title="Data",
                yaxis_title="Custo Projetado (R$)",
                showlegend=True,
                height=450,
            )

            return fig_historico, fig_projetado

        except Exception as e:
            st.warning(f"⚠️ Erro ao criar gráfico de comparação: {str(e)}")
            return None, None

    def _criar_grafico_tendencia_custos_total(self, custos_filtrados):
        """Cria gráfico de tendência dos custos totais"""
        fig = go.Figure()

        # Linha de custos totais
        fig.add_trace(
            go.Scatter(
                x=custos_filtrados["data"],
                y=custos_filtrados["custo_total_mensal"],
                mode="lines+markers",
                name="Custo Total",
                line=dict(color="#9467bd", width=3),
                hovertemplate="<b>%{x}</b><br>Custo Total: R$ %{y:,.2f}<extra></extra>",
            )
        )

        # Linha de tendência (regressão linear simples)
        x_numeric = np.arange(len(custos_filtrados))
        y_values = custos_filtrados["custo_total_mensal"].values

        # Calcular regressão linear
        z = np.polyfit(x_numeric, y_values, 1)
        p = np.poly1d(z)
        tendencia = p(x_numeric)

        fig.add_trace(
            go.Scatter(
                x=custos_filtrados["data"],
                y=tendencia,
                mode="lines",
                name="Tendência",
                line=dict(color="red", width=2, dash="dash"),
                hovertemplate="<b>%{x}</b><br>Tendência: R$ %{y:,.2f}<extra></extra>",
            )
        )

        fig.update_layout(
            title="Tendência dos Custos Totais",
            xaxis_title="Data",
            yaxis_title="Custo Total (R$)",
            showlegend=True,
            height=400,
        )

        return fig

    def _criar_grafico_participacao_custos(self, custos_filtrados):
        """Cria gráfico da participação percentual de cada categoria ao longo do tempo"""
        fig = go.Figure()

        # Calcular participações percentuais
        participacoes = custos_filtrados[
            [
                "data",
                "custo_ingredientes_participacao_percentual",
                "custo_mao_obra_participacao_percentual",
                "custo_energia_participacao_percentual",
                "custo_logistica_participacao_percentual",
            ]
        ].copy()

        cores = {
            "Ingredientes": "#1f77b4",
            "Mão de Obra": "#ff7f0e",
            "Energia": "#2ca02c",
            "Logística": "#d62728",
        }

        fig.add_trace(
            go.Scatter(
                x=participacoes["data"],
                y=participacoes["custo_ingredientes_participacao_percentual"],
                mode="lines+markers",
                name="Ingredientes",
                line=dict(color=cores["Ingredientes"], width=2),
                hovertemplate="<b>%{x}</b><br>Ingredientes: %{y:.1f}%<extra></extra>",
            )
        )

        fig.add_trace(
            go.Scatter(
                x=participacoes["data"],
                y=participacoes["custo_mao_obra_participacao_percentual"],
                mode="lines+markers",
                name="Mão de Obra",
                line=dict(color=cores["Mão de Obra"], width=2),
                hovertemplate="<b>%{x}</b><br>Mão de Obra: %{y:.1f}%<extra></extra>",
            )
        )

        fig.add_trace(
            go.Scatter(
                x=participacoes["data"],
                y=participacoes["custo_energia_participacao_percentual"],
                mode="lines+markers",
                name="Energia",
                line=dict(color=cores["Energia"], width=2),
                hovertemplate="<b>%{x}</b><br>Energia: %{y:.1f}%<extra></extra>",
            )
        )

        fig.add_trace(
            go.Scatter(
                x=participacoes["data"],
                y=participacoes["custo_logistica_participacao_percentual"],
                mode="lines+markers",
                name="Logística",
                line=dict(color=cores["Logística"], width=2),
                hovertemplate="<b>%{x}</b><br>Logística: %{y:.1f}%<extra></extra>",
            )
        )

        fig.update_layout(
            title="Participação Percentual por Categoria",
            xaxis_title="Data",
            yaxis_title="Participação (%)",
            showlegend=True,
            height=400,
        )

        return fig

    def _criar_tabela_custos_detalhada(self, custos_filtrados):
        """Cria tabela detalhada de custos formatada para exibição"""
        tabela = custos_filtrados[
            [
                "data",
                "custo_total_mensal",
                "custo_ingredientes_mensal",
                "custo_mao_obra_mensal",
                "custo_energia_mensal",
                "custo_logistica_mensal",
                "custo_medio_diario",
            ]
        ].copy()

        # Formatar data
        tabela["Data"] = tabela["data"].dt.strftime("%b/%Y")

        # Formatar valores monetários
        tabela["Custo Total"] = tabela["custo_total_mensal"].apply(
            lambda x: f"R$ {x:,.2f}"
        )
        tabela["Ingredientes"] = tabela["custo_ingredientes_mensal"].apply(
            lambda x: f"R$ {x:,.2f}"
        )
        tabela["Mão de Obra"] = tabela["custo_mao_obra_mensal"].apply(
            lambda x: f"R$ {x:,.2f}"
        )
        tabela["Energia"] = tabela["custo_energia_mensal"].apply(
            lambda x: f"R$ {x:,.2f}"
        )
        tabela["Logística"] = tabela["custo_logistica_mensal"].apply(
            lambda x: f"R$ {x:,.2f}"
        )
        tabela["Custo Médio Diário"] = tabela["custo_medio_diario"].apply(
            lambda x: f"R$ {x:,.2f}"
        )

        # Selecionar colunas para exibição
        colunas_exibir = [
            "Data",
            "Custo Total",
            "Ingredientes",
            "Mão de Obra",
            "Energia",
            "Logística",
            "Custo Médio Diário",
        ]

        return tabela[colunas_exibir].sort_values("Data", ascending=False)

    def mostrar_impacto_feriados(self):
        """Exibe análise completa do impacto de feriados brasileiros na demanda"""
        st.title("🎯 Impacto de Feriados Brasileiros")

        if not self.dados_carregados:
            st.warning("⚠️ Carregue os dados primeiro usando a barra lateral.")
            return

        if self.analise_feriados is None:
            st.error("❌ Dados de análise de feriados não disponíveis.")
            st.info(
                "💡 Execute o script de análise de impacto de feriados para gerar os dados."
            )
            return

        # Filtros na sidebar
        st.sidebar.markdown("---")
        st.sidebar.subheader("🔍 Filtros de Feriados")

        # Opções de visualização
        mostrar_comparacao_geral = st.sidebar.checkbox(
            "📊 Comparação Geral", value=True, key="feriados_comparacao_geral"
        )
        mostrar_ranking_feriados = st.sidebar.checkbox(
            "🏆 Ranking de Feriados", value=True, key="feriados_ranking"
        )
        mostrar_analise_temporal = st.sidebar.checkbox(
            "📅 Análise Temporal", value=True, key="feriados_analise_temporal"
        )
        mostrar_detalhes_estatisticos = st.sidebar.checkbox(
            "📈 Detalhes Estatísticos", value=False, key="feriados_estatisticas"
        )

        # Tipo de ranking
        if mostrar_ranking_feriados:
            tipo_ranking = st.sidebar.selectbox(
                "Tipo de Ranking",
                ["Impacto na Demanda", "Demanda Absoluta", "Receita Absoluta"],
                key="feriados_tipo_ranking",
            )

        # Métricas principais
        self._mostrar_metricas_impacto_feriados()

        st.markdown("---")

        # Comparação geral: Feriados vs Dias Normais
        if mostrar_comparacao_geral:
            st.subheader("📊 Comparação: Feriados vs Dias Normais")
            self._mostrar_comparacao_feriados_vs_normais()
            st.markdown("---")

        # Ranking de feriados
        if mostrar_ranking_feriados:
            st.subheader("🏆 Ranking de Feriados por Impacto")
            self._mostrar_ranking_feriados(tipo_ranking)
            st.markdown("---")

        # Análise temporal
        if mostrar_analise_temporal:
            st.subheader("📅 Análise Temporal dos Feriados")
            self._mostrar_analise_temporal_feriados()
            st.markdown("---")

        # Detalhes estatísticos
        if mostrar_detalhes_estatisticos:
            st.subheader("📈 Detalhes Estatísticos")
            self._mostrar_detalhes_estatisticos_feriados()

    def _mostrar_metricas_impacto_feriados(self):
        """Mostra métricas principais do impacto de feriados"""
        impacto_geral = self.analise_feriados.get("impacto_geral", {})

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            total_feriados = impacto_geral.get("total_feriados", 0)
            st.metric(
                "🎯 Total de Feriados",
                f"{total_feriados}",
                help="Número total de feriados analisados no período",
            )

        with col2:
            impacto_demanda = impacto_geral.get("impacto_percentual", {}).get(
                "demanda", 0
            )
            st.metric(
                "📈 Impacto na Demanda",
                f"{impacto_demanda:+.1f}%",
                help="Impacto percentual médio dos feriados na demanda",
            )

        with col3:
            impacto_receita = impacto_geral.get("impacto_percentual", {}).get(
                "receita", 0
            )
            st.metric(
                "💰 Impacto na Receita",
                f"{impacto_receita:+.1f}%",
                help="Impacto percentual médio dos feriados na receita",
            )

        with col4:
            impacto_custo = impacto_geral.get("impacto_percentual", {}).get("custo", 0)

            # Verificar qualidade dos dados de custo
            qualidade_custo = impacto_geral.get("qualidade_dados_custo", {})
            percentual_feriados_com_custo = qualidade_custo.get(
                "percentual_feriados_com_custo", 100
            )

            help_text = "Impacto percentual médio dos feriados nos custos"
            if percentual_feriados_com_custo < 50:
                help_text += f"\n⚠️ Atenção: Apenas {percentual_feriados_com_custo:.0f}% dos feriados têm custos registrados"

            st.metric(
                "💸 Impacto nos Custos",
                f"{impacto_custo:+.1f}%",
                help=help_text,
            )

        # Mostrar aviso se houver dados limitados de custos
        qualidade_custo = impacto_geral.get("qualidade_dados_custo", {})
        if qualidade_custo.get("aviso"):
            percentual_feriados = qualidade_custo.get(
                "percentual_feriados_com_custo", 0
            )
            percentual_normais = qualidade_custo.get(
                "percentual_dias_normais_com_custo", 0
            )

            st.info(
                f"ℹ️ **Dados de Custos Limitados:** O cálculo de impacto nos custos considera apenas dias com custos registrados "
                f"({percentual_feriados:.0f}% dos feriados e {percentual_normais:.0f}% dos dias normais têm custos). "
                f"Isso evita distorções causadas por dados ausentes."
            )

    def _mostrar_comparacao_feriados_vs_normais(self):
        """Mostra comparação visual entre feriados e dias normais"""
        impacto_geral = self.analise_feriados.get("impacto_geral", {})

        # Gráfico de barras comparativo
        fig_comparacao = self._criar_grafico_comparacao_feriados_normais(impacto_geral)
        st.plotly_chart(fig_comparacao, width="stretch")

        # Tabela comparativa
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**📊 Estatísticas dos Feriados:**")
            stats_feriados = impacto_geral.get("estatisticas_feriados", {})
            self._mostrar_tabela_estatisticas(stats_feriados, "Feriados")

        with col2:
            st.markdown("**📅 Estatísticas dos Dias Normais:**")
            stats_normais = impacto_geral.get("estatisticas_dias_normais", {})
            self._mostrar_tabela_estatisticas(stats_normais, "Dias Normais")

    def _criar_grafico_comparacao_feriados_normais(self, impacto_geral):
        """Cria gráfico de barras comparando feriados vs dias normais"""
        stats_feriados = impacto_geral.get("estatisticas_feriados", {})
        stats_normais = impacto_geral.get("estatisticas_dias_normais", {})

        categorias = ["Demanda Média", "Receita Média", "Custo Médio"]
        feriados_valores = [
            stats_feriados.get("demanda", {}).get("media", 0),
            stats_feriados.get("receita", {}).get("media", 0),
            stats_feriados.get("custo", {}).get("media", 0),
        ]
        normais_valores = [
            stats_normais.get("demanda", {}).get("media", 0),
            stats_normais.get("receita", {}).get("media", 0),
            stats_normais.get("custo", {}).get("media", 0),
        ]

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                name="Feriados",
                x=categorias,
                y=feriados_valores,
                marker_color="#ff7f0e",
                hovertemplate="<b>%{x}</b><br>Feriados: %{y:,.0f}<extra></extra>",
            )
        )

        fig.add_trace(
            go.Bar(
                name="Dias Normais",
                x=categorias,
                y=normais_valores,
                marker_color="#1f77b4",
                hovertemplate="<b>%{x}</b><br>Dias Normais: %{y:,.0f}<extra></extra>",
            )
        )

        fig.update_layout(
            title="Comparação: Feriados vs Dias Normais",
            xaxis_title="Métricas",
            yaxis_title="Valores",
            barmode="group",
            showlegend=True,
            height=400,
        )

        return fig

    def _mostrar_tabela_estatisticas(self, stats, tipo):
        """Mostra tabela com estatísticas formatadas"""
        if not stats:
            st.write("Dados não disponíveis")
            return

        dados_tabela = []
        for metrica, valores in stats.items():
            if isinstance(valores, dict):
                dados_tabela.append(
                    {
                        "Métrica": metrica.title(),
                        "Média": f"{valores.get('media', 0):,.0f}",
                        "Mediana": f"{valores.get('mediana', 0):,.0f}",
                        "Desvio Padrão": f"{valores.get('desvio_padrao', 0):,.0f}",
                        "Mínimo": f"{valores.get('minimo', 0):,.0f}",
                        "Máximo": f"{valores.get('maximo', 0):,.0f}",
                    }
                )

        if dados_tabela:
            df_stats = pd.DataFrame(dados_tabela)
            st.dataframe(df_stats, width="stretch", hide_index=True)

    def _mostrar_ranking_feriados(self, tipo_ranking):
        """Mostra ranking de feriados baseado no tipo selecionado"""
        ranking_feriados = self.analise_feriados.get("ranking_feriados", {})

        # Mapear tipo de ranking para chave no JSON
        mapeamento_ranking = {
            "Impacto na Demanda": "ranking_por_impacto_demanda",
            "Demanda Absoluta": "ranking_por_demanda_absoluta",
            "Receita Absoluta": "ranking_por_receita_absoluta",
        }

        chave_ranking = mapeamento_ranking.get(
            tipo_ranking, "ranking_por_impacto_demanda"
        )
        dados_ranking = ranking_feriados.get(chave_ranking, [])

        if not dados_ranking:
            st.warning("⚠️ Dados de ranking não disponíveis.")
            return

        # Gráfico de barras do ranking
        fig_ranking = self._criar_grafico_ranking_feriados(dados_ranking, tipo_ranking)
        st.plotly_chart(fig_ranking, width="stretch")

        # Tabela detalhada do ranking
        st.markdown("**📋 Detalhamento do Ranking:**")
        tabela_ranking = self._criar_tabela_ranking_feriados(dados_ranking)
        st.dataframe(tabela_ranking, width="stretch", hide_index=True)

        # Destacar top 3 feriados
        if len(dados_ranking) >= 3:
            st.markdown("**🏆 Top 3 Feriados:**")
            col1, col2, col3 = st.columns(3)

            for i, (col, feriado) in enumerate(
                zip([col1, col2, col3], dados_ranking[:3])
            ):
                with col:
                    posicao = ["🥇", "🥈", "🥉"][i]
                    st.markdown(f"**{posicao} {feriado['nome_feriado']}**")
                    st.write(f"Demanda: {feriado['demanda_media']:,.0f} bolos")
                    st.write(f"Impacto: {feriado['impacto_demanda_percentual']:+.1f}%")
                    st.write(f"Receita: R$ {feriado['receita_media']:,.2f}")

    def _criar_grafico_ranking_feriados(self, dados_ranking, tipo_ranking):
        """Cria gráfico de barras do ranking de feriados"""
        # Pegar apenas os top 10 para melhor visualização
        top_feriados = dados_ranking[:10]

        nomes = [f["nome_feriado"] for f in top_feriados]

        if tipo_ranking == "Impacto na Demanda":
            valores = [f["impacto_demanda_percentual"] for f in top_feriados]
            titulo_y = "Impacto na Demanda (%)"
            titulo = "Top 10 Feriados por Impacto na Demanda"
        elif tipo_ranking == "Demanda Absoluta":
            valores = [f["demanda_media"] for f in top_feriados]
            titulo_y = "Demanda Média (bolos)"
            titulo = "Top 10 Feriados por Demanda Absoluta"
        else:  # Receita Absoluta
            valores = [f["receita_media"] for f in top_feriados]
            titulo_y = "Receita Média (R$)"
            titulo = "Top 10 Feriados por Receita Absoluta"

        # Cores diferentes para impacto positivo e negativo
        cores = (
            ["#2ca02c" if v >= 0 else "#d62728" for v in valores]
            if tipo_ranking == "Impacto na Demanda"
            else ["#1f77b4"] * len(valores)
        )

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=nomes,
                y=valores,
                marker_color=cores,
                hovertemplate="<b>%{x}</b><br>"
                + titulo_y
                + ": %{y:,.1f}<extra></extra>",
            )
        )

        fig.update_layout(
            title=titulo,
            xaxis_title="Feriados",
            yaxis_title=titulo_y,
            showlegend=False,
            height=500,
            xaxis_tickangle=-45,
        )

        return fig

    def _criar_tabela_ranking_feriados(self, dados_ranking):
        """Cria tabela formatada do ranking de feriados"""
        dados_tabela = []

        for i, feriado in enumerate(dados_ranking, 1):
            dados_tabela.append(
                {
                    "Posição": f"{i}º",
                    "Feriado": feriado["nome_feriado"],
                    "Ocorrências": feriado["ocorrencias"],
                    "Demanda Média": f"{feriado['demanda_media']:,.0f}",
                    "Impacto Demanda": f"{feriado['impacto_demanda_percentual']:+.1f}%",
                    "Receita Média": f"R$ {feriado['receita_media']:,.2f}",
                    "Impacto Receita": f"{feriado['impacto_receita_percentual']:+.1f}%",
                    "Margem %": f"{feriado['margem_percentual']:.1f}%",
                }
            )

        return pd.DataFrame(dados_tabela)

    def _mostrar_analise_temporal_feriados(self):
        """Mostra análise temporal dos feriados (por mês e dia da semana)"""
        comparacao_detalhada = self.analise_feriados.get("comparacao_detalhada", {})

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**📅 Distribuição por Mês**")
            fig_mensal = self._criar_grafico_feriados_por_mes(comparacao_detalhada)
            st.plotly_chart(fig_mensal, width="stretch")

        with col2:
            st.markdown("**📊 Distribuição por Dia da Semana**")
            fig_semanal = self._criar_grafico_feriados_por_dia_semana(
                comparacao_detalhada
            )
            st.plotly_chart(fig_semanal, width="stretch")

        # Análise de variabilidade
        st.markdown("**📈 Análise de Variabilidade**")
        self._mostrar_analise_variabilidade_feriados(comparacao_detalhada)

    def _criar_grafico_feriados_por_mes(self, comparacao_detalhada):
        """Cria gráfico da distribuição de feriados por mês"""
        distribuicao_mensal = comparacao_detalhada.get(
            "distribuicao_feriados_por_mes", {}
        )

        if not distribuicao_mensal:
            return go.Figure()

        # Mapear números dos meses para nomes
        nomes_meses = {
            "1": "Jan",
            "2": "Fev",
            "3": "Mar",
            "4": "Abr",
            "5": "Mai",
            "6": "Jun",
            "7": "Jul",
            "8": "Ago",
            "9": "Set",
            "10": "Out",
            "11": "Nov",
            "12": "Dez",
        }

        meses = []
        demandas = []
        contagens = []

        for mes_num, dados in distribuicao_mensal.items():
            meses.append(nomes_meses.get(mes_num, mes_num))
            demandas.append(dados.get("demanda_total_mean", 0))
            contagens.append(dados.get("demanda_total_count", 0))

        fig = go.Figure()

        # Barras para demanda média
        fig.add_trace(
            go.Bar(
                x=meses,
                y=demandas,
                name="Demanda Média",
                marker_color="#1f77b4",
                yaxis="y",
                hovertemplate="<b>%{x}</b><br>Demanda Média: %{y:,.0f}<br>Feriados: %{text}<extra></extra>",
                text=contagens,
            )
        )

        # Linha para número de feriados
        fig.add_trace(
            go.Scatter(
                x=meses,
                y=contagens,
                mode="lines+markers",
                name="Número de Feriados",
                line=dict(color="#ff7f0e", width=3),
                marker=dict(size=8),
                yaxis="y2",
                hovertemplate="<b>%{x}</b><br>Feriados: %{y}<extra></extra>",
            )
        )

        fig.update_layout(
            title="Feriados por Mês: Demanda e Frequência",
            xaxis_title="Mês",
            yaxis=dict(title="Demanda Média (bolos)", side="left"),
            yaxis2=dict(title="Número de Feriados", side="right", overlaying="y"),
            showlegend=True,
            height=400,
        )

        return fig

    def _criar_grafico_feriados_por_dia_semana(self, comparacao_detalhada):
        """Cria gráfico da distribuição de feriados por dia da semana"""
        distribuicao_semanal = comparacao_detalhada.get(
            "distribuicao_feriados_por_dia_semana", {}
        )

        if not distribuicao_semanal:
            return go.Figure()

        # Mapear números dos dias para nomes
        nomes_dias = {
            "0": "Segunda",
            "1": "Terça",
            "2": "Quarta",
            "3": "Quinta",
            "4": "Sexta",
            "5": "Sábado",
            "6": "Domingo",
        }

        dias = []
        demandas = []
        contagens = []

        for dia_num, dados in distribuicao_semanal.items():
            dias.append(nomes_dias.get(dia_num, dia_num))
            demandas.append(dados.get("demanda_total_mean", 0))
            contagens.append(dados.get("demanda_total_count", 0))

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=dias,
                y=demandas,
                name="Demanda Média",
                marker_color="#2ca02c",
                hovertemplate="<b>%{x}</b><br>Demanda Média: %{y:,.0f}<br>Feriados: %{text}<extra></extra>",
                text=contagens,
            )
        )

        fig.update_layout(
            title="Feriados por Dia da Semana",
            xaxis_title="Dia da Semana",
            yaxis_title="Demanda Média (bolos)",
            showlegend=False,
            height=400,
        )

        return fig

    def _mostrar_analise_variabilidade_feriados(self, comparacao_detalhada):
        """Mostra análise de variabilidade entre feriados e dias normais"""
        cv_dados = comparacao_detalhada.get("coeficiente_variacao", {})

        if not cv_dados:
            st.warning("⚠️ Dados de variabilidade não disponíveis.")
            return

        cv_feriados = cv_dados.get("feriados", {})
        cv_normais = cv_dados.get("dias_normais", {})

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "📊 CV Demanda - Feriados",
                f"{cv_feriados.get('demanda', 0):.1f}%",
                help="Coeficiente de variação da demanda em feriados",
            )
            st.metric(
                "📅 CV Demanda - Dias Normais",
                f"{cv_normais.get('demanda', 0):.1f}%",
                help="Coeficiente de variação da demanda em dias normais",
            )

        with col2:
            st.metric(
                "💰 CV Receita - Feriados",
                f"{cv_feriados.get('receita', 0):.1f}%",
                help="Coeficiente de variação da receita em feriados",
            )
            st.metric(
                "💰 CV Receita - Dias Normais",
                f"{cv_normais.get('receita', 0):.1f}%",
                help="Coeficiente de variação da receita em dias normais",
            )

        with col3:
            st.metric(
                "💸 CV Custo - Feriados",
                f"{cv_feriados.get('custo', 0):.1f}%",
                help="Coeficiente de variação do custo em feriados (calculado apenas com dias que possuem custos registrados)",
            )
            st.metric(
                "💸 CV Custo - Dias Normais",
                f"{cv_normais.get('custo', 0):.1f}%",
                help="Coeficiente de variação do custo em dias normais (calculado apenas com dias que possuem custos registrados)",
            )

        # Aviso sobre qualidade dos dados de custo
        qualidade_cv_custo = comparacao_detalhada.get("qualidade_dados_cv_custo", {})
        if qualidade_cv_custo:
            perc_feriados = qualidade_cv_custo.get("percentual_feriados_com_custo", 0)
            perc_normais = qualidade_cv_custo.get(
                "percentual_dias_normais_com_custo", 0
            )

            if perc_feriados < 50 or perc_normais < 50:
                st.info(
                    f"ℹ️ **Dados de Custo Limitados**: CV calculado com base em "
                    f"{perc_feriados:.1f}% dos feriados e {perc_normais:.1f}% dos dias normais "
                    f"(dias sem custo registrado foram excluídos do cálculo)."
                )

        # Interpretação dos coeficientes de variação
        st.markdown("**💡 Interpretação:**")

        # Interpretação de demanda
        if cv_feriados.get("demanda", 0) < cv_normais.get("demanda", 0):
            st.info(
                "📊 A demanda em feriados é mais previsível (menor variabilidade) que em dias normais."
            )
        else:
            st.info(
                "📊 A demanda em feriados é mais volátil (maior variabilidade) que em dias normais."
            )

        # Interpretação de custos
        cv_custo_feriados = cv_feriados.get("custo", 0)
        cv_custo_normais = cv_normais.get("custo", 0)

        if cv_custo_feriados > 0 and cv_custo_normais > 0:
            if cv_custo_feriados < 15:
                interpretacao_feriados = "muito previsíveis"
            elif cv_custo_feriados < 30:
                interpretacao_feriados = "moderadamente previsíveis"
            else:
                interpretacao_feriados = "imprevisíveis"

            if cv_custo_normais < 15:
                interpretacao_normais = "muito previsíveis"
            elif cv_custo_normais < 30:
                interpretacao_normais = "moderadamente previsíveis"
            else:
                interpretacao_normais = "imprevisíveis"

            if cv_custo_feriados < cv_custo_normais:
                st.info(
                    f"💸 Os custos em feriados são **{interpretacao_feriados}** (CV={cv_custo_feriados:.1f}%), "
                    f"mais estáveis que em dias normais (CV={cv_custo_normais:.1f}%)."
                )
            else:
                st.info(
                    f"💸 Os custos em dias normais são **{interpretacao_normais}** (CV={cv_custo_normais:.1f}%), "
                    f"mais estáveis que em feriados (CV={cv_custo_feriados:.1f}%)."
                )

        else:
            st.info(
                "📊 A demanda em feriados é mais volátil (maior variabilidade) que em dias normais."
            )

    def _mostrar_detalhes_estatisticos_feriados(self):
        """Mostra detalhes estatísticos avançados dos feriados"""
        comparacao_detalhada = self.analise_feriados.get("comparacao_detalhada", {})

        # Percentis de demanda
        percentis = comparacao_detalhada.get("percentis_demanda", {})

        if percentis:
            st.markdown("**📊 Análise de Percentis da Demanda:**")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**🎯 Feriados:**")
                percentis_feriados = percentis.get("feriados", {})
                st.write(
                    f"Percentil 5%: {percentis_feriados.get('percentil_5', 0):,.0f} bolos"
                )
                st.write(
                    f"Percentil 95%: {percentis_feriados.get('percentil_95', 0):,.0f} bolos"
                )
                st.write(
                    f"Amplitude: {percentis_feriados.get('amplitude', 0):,.0f} bolos"
                )

            with col2:
                st.markdown("**📅 Dias Normais:**")
                percentis_normais = percentis.get("dias_normais", {})
                st.write(
                    f"Percentil 5%: {percentis_normais.get('percentil_5', 0):,.0f} bolos"
                )
                st.write(
                    f"Percentil 95%: {percentis_normais.get('percentil_95', 0):,.0f} bolos"
                )
                st.write(
                    f"Amplitude: {percentis_normais.get('amplitude', 0):,.0f} bolos"
                )

        # Resumo executivo
        resumo_executivo = self.analise_feriados.get("resumo_executivo", {})

        if resumo_executivo:
            st.markdown("**📋 Resumo Executivo:**")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**🏆 Destaques Positivos:**")
                st.write(
                    f"Feriado com maior impacto: {resumo_executivo.get('feriado_maior_impacto', 'N/A')}"
                )
                st.write(
                    f"Maior impacto percentual: {resumo_executivo.get('maior_impacto_percentual', 0):.1f}%"
                )

            with col2:
                st.markdown("**📊 Métricas Gerais:**")
                st.write(
                    f"Impacto médio na demanda: {resumo_executivo.get('impacto_demanda_percentual', 0):.1f}%"
                )
                st.write(
                    f"Impacto médio na receita: {resumo_executivo.get('impacto_receita_percentual', 0):.1f}%"
                )
                st.write(
                    f"Total de feriados analisados: {resumo_executivo.get('total_feriados', 0)}"
                )

    def mostrar_secao_placeholder(self, titulo, descricao):
        """
        Exibe uma seção placeholder para funcionalidades futuras

        Args:
            titulo (str): Título da seção
            descricao (str): Descrição da funcionalidade
        """
        st.title(titulo)
        st.info(f"🚧 Esta seção será implementada nas próximas tarefas: {descricao}")

        if not self.dados_carregados:
            st.warning("⚠️ Carregue os dados primeiro usando a barra lateral.")

    def executar(self):
        """Executa o dashboard principal"""
        # Cria a navegação na sidebar
        secao_selecionada = self.criar_sidebar_navegacao()

        # Exibe a seção selecionada
        if secao_selecionada == "📈 Visão Geral":
            self.mostrar_visao_geral()
        elif secao_selecionada == "📊 Demanda Histórica":
            self.mostrar_demanda_historica()
        elif secao_selecionada == "🔮 Previsões":
            self.mostrar_previsoes()
        elif secao_selecionada == "💰 Análise de Custos":
            self.mostrar_analise_custos()
        elif secao_selecionada == "🎯 Impacto de Feriados":
            self.mostrar_impacto_feriados()
        elif secao_selecionada == "📅 Padrões Semanais":
            self.mostrar_secao_placeholder(
                "📅 Padrões Semanais",
                "Análise de diferenças entre fins de semana e dias úteis",
            )
        elif secao_selecionada == "🌊 Sazonalidade":
            self.mostrar_secao_placeholder(
                "🌊 Análise de Sazonalidade",
                "Detecção de picos sazonais e padrões mensais/trimestrais",
            )
        elif secao_selecionada == "⚙️ Configurações":
            self.mostrar_secao_placeholder(
                "⚙️ Configurações", "Configurações do dashboard e parâmetros do sistema"
            )


def main():
    """Função principal do dashboard"""
    dashboard = DashboardFabricaBolos()
    dashboard.executar()


if __name__ == "__main__":
    main()
