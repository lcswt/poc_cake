"""
Arquivo de configuração centralizada para o sistema POC Fábrica de Bolos ML.

Este módulo contém todas as configurações do sistema organizadas por categoria:
- Configurações de dados sintéticos
- Parâmetros do modelo XGBoost
- Configurações do dashboard Streamlit
- Caminhos de arquivos e diretórios
- Configurações de logging

Todas as configurações podem ser modificadas aqui para personalizar o comportamento
do sistema sem necessidade de alterar o código fonte.

Exemplo de uso:
    from config import DADOS_CONFIG, MODELO_CONFIG

    # Acessar configurações de dados
    tipos_bolo = DADOS_CONFIG["tipos_bolo"]

    # Acessar parâmetros do modelo
    n_estimators = MODELO_CONFIG["n_estimators"]
"""

import os
from datetime import datetime, timedelta

# ============================================================================
# CONFIGURAÇÕES DE DADOS SINTÉTICOS
# ============================================================================

DADOS_CONFIG = {
    # Período de dados sintéticos (exatamente 5 anos)
    "data_inicio": datetime(2019, 1, 1),
    "data_fim": datetime(2023, 12, 31),
    # Tipos de bolos disponíveis na fábrica
    "tipos_bolo": ["chocolate", "baunilha", "morango", "cenoura", "coco", "limao"],
    # Faixas de preços unitários por tipo de bolo (em reais)
    # Formato: "tipo": (preço_mínimo, preço_máximo)
    "precos_unitarios": {
        "chocolate": (15.0, 25.0),  # Bolo premium
        "baunilha": (12.0, 20.0),  # Bolo clássico
        "morango": (18.0, 28.0),  # Bolo sazonal (mais caro)
        "cenoura": (10.0, 18.0),  # Bolo econômico
        "coco": (14.0, 22.0),  # Bolo tropical
        "limao": (13.0, 21.0),  # Bolo cítrico
    },
    # Faixas de quantidade vendida por dia (unidades)
    "quantidade_min": 50,  # Mínimo de bolos vendidos por dia
    "quantidade_max": 500,  # Máximo de bolos vendidos por dia
    # Multiplicadores sazonais para demanda
    "multiplicador_dezembro": 2.5,  # Aumento em dezembro (festas de fim de ano)
    "multiplicador_feriado": 1.8,  # Aumento em feriados brasileiros
    "multiplicador_fim_semana": 1.3,  # Aumento nos fins de semana
    # Distribuição de popularidade por tipo de bolo (soma deve ser 1.0)
    "distribuicao_tipos": {
        "chocolate": 0.30,  # 30% das vendas
        "baunilha": 0.25,  # 25% das vendas
        "morango": 0.15,  # 15% das vendas
        "cenoura": 0.15,  # 15% das vendas
        "coco": 0.10,  # 10% das vendas
        "limao": 0.05,  # 5% das vendas
    },
    # Configurações de ruído nos dados (para realismo)
    "ruido_quantidade": 0.1,  # 10% de variação aleatória na quantidade
    "ruido_preco": 0.05,  # 5% de variação aleatória no preço
}

# ============================================================================
# CONFIGURAÇÕES DE CUSTOS DE PRODUÇÃO
# ============================================================================

CUSTOS_CONFIG = {
    # Custos base por categoria (em reais por dia)
    "custos_base": {
        "ingredientes": 2000.0,  # Custo base de ingredientes
        "mao_obra": 1500.0,  # Custo base de mão de obra
        "energia": 800.0,  # Custo base de energia
        "logistica": 600.0,  # Custo base de logística
    },
    # Correlação entre demanda e custos (0.0 a 1.0)
    "correlacao_demanda": {
        "ingredientes": 0.8,  # Alta correlação com demanda
        "mao_obra": 0.6,  # Correlação moderada
        "energia": 0.4,  # Correlação baixa
        "logistica": 0.7,  # Correlação alta
    },
    # Variação sazonal nos custos (multiplicadores)
    "sazonalidade_custos": {
        "ingredientes": {
            "dezembro": 1.3,  # Ingredientes mais caros em dezembro
            "janeiro": 0.9,  # Ingredientes mais baratos em janeiro
        },
        "energia": {
            "verao": 1.2,  # Energia mais cara no verão (refrigeração)
            "inverno": 0.9,  # Energia mais barata no inverno
        },
    },
    # Variação aleatória nos custos (para realismo)
    "ruido_custos": 0.15,  # 15% de variação aleatória
}

# ============================================================================
# CONFIGURAÇÕES DO MODELO XGBOOST
# ============================================================================

MODELO_CONFIG = {
    # Hiperparâmetros do XGBoost
    "n_estimators": 100,  # Número de árvores
    "max_depth": 6,  # Profundidade máxima das árvores
    "learning_rate": 0.1,  # Taxa de aprendizado
    "subsample": 0.8,  # Fração de amostras para cada árvore
    "colsample_bytree": 0.8,  # Fração de features para cada árvore
    "random_state": 42,  # Semente para reprodutibilidade
    # Configurações de treinamento
    "test_size": 0.2,  # Proporção do conjunto de teste
    "validation_size": 0.2,  # Proporção do conjunto de validação
    "cv_folds": 5,  # Número de folds para validação cruzada
    # Features para o modelo
    "features_temporais": ["mes", "dia_semana", "dia_ano", "trimestre", "semana_ano"],
    "features_sazonais": ["eh_feriado", "eh_fim_semana", "eh_dezembro"],
    "features_lag": [1, 7, 30],  # Lags em dias
    "features_ma": [7, 30],  # Médias móveis em dias
    # Métricas de avaliação
    "metricas": ["rmse", "mae", "r2"],
    # Configurações de previsão
    "horizonte_previsao": 12,  # Meses para previsão futura
    "intervalos_confianca": [80, 95],  # Intervalos de confiança (%)
}

# ============================================================================
# CONFIGURAÇÕES DO DASHBOARD STREAMLIT
# ============================================================================

DASHBOARD_CONFIG = {
    # Configurações de layout
    "titulo": "POC Fábrica de Bolos - Dashboard ML",
    "icone_pagina": "🧁",
    "layout": "wide",
    # Configurações de cores e tema
    "cores": {
        "primaria": "#FF6B6B",  # Cor principal (vermelho suave)
        "secundaria": "#4ECDC4",  # Cor secundária (azul-verde)
        "sucesso": "#45B7D1",  # Cor para sucessos
        "aviso": "#FFA07A",  # Cor para avisos
        "erro": "#FF6B6B",  # Cor para erros
    },
    # Configurações de gráficos
    "altura_grafico": 400,  # Altura padrão dos gráficos
    "template_plotly": "plotly_white",  # Tema dos gráficos Plotly
    # Configurações de filtros
    "filtros_padrao": {
        "periodo_historico": 365,  # Dias de histórico padrão
        "tipos_bolo_padrao": "Todos",  # Filtro padrão de tipos
    },
    # Configurações de cache
    "cache_ttl": 300,  # TTL do cache em segundos (5 minutos)
    "cache_max_entries": 100,  # Máximo de entradas no cache
    # Seções do dashboard
    "secoes": [
        "Visão Geral",
        "Demanda Histórica",
        "Previsões",
        "Análise de Custos",
        "Impacto de Feriados",
    ],
}

# ============================================================================
# CAMINHOS DE ARQUIVOS E DIRETÓRIOS
# ============================================================================

# Diretório base do projeto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CAMINHOS = {
    # Diretórios principais
    "base": BASE_DIR,
    "dados": os.path.join(BASE_DIR, "dados"),
    "scripts": os.path.join(BASE_DIR, "scripts"),
    "modelos": os.path.join(BASE_DIR, "modelos"),
    "logs": os.path.join(BASE_DIR, "logs"),
    "app": os.path.join(BASE_DIR, "app"),
    "utils": os.path.join(BASE_DIR, "utils"),
    # Camadas de dados (arquitetura medallion)
    "dados_bronze": os.path.join(BASE_DIR, "dados", "bronze"),
    "dados_silver": os.path.join(BASE_DIR, "dados", "silver"),
    "dados_gold": os.path.join(BASE_DIR, "dados", "gold"),
    # Subdiretórios de modelos
    "modelos_versoes": os.path.join(BASE_DIR, "modelos", "versoes"),
    "modelos_metadados": os.path.join(BASE_DIR, "modelos", "metadados"),
    "modelos_checksums": os.path.join(BASE_DIR, "modelos", "checksums"),
    # Arquivos específicos
    "arquivo_vendas": os.path.join(BASE_DIR, "dados", "bronze", "vendas_diarias.csv"),
    "arquivo_custos": os.path.join(BASE_DIR, "dados", "bronze", "custos_producao.csv"),
    "arquivo_config": os.path.join(BASE_DIR, "config.py"),
}

# ============================================================================
# CONFIGURAÇÕES DE LOGGING
# ============================================================================

LOGGING_CONFIG = {
    # Configurações gerais
    "nivel_padrao": "INFO",  # Nível de log padrão
    "formato": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "formato_data": "%Y-%m-%d %H:%M:%S",
    # Configurações de arquivos de log
    "diretorio_logs": os.path.join(BASE_DIR, "logs"),
    "arquivo_principal": "fabrica_bolos.log",
    "arquivo_global": "global.log",
    # Configurações de rotação
    "max_bytes": 10 * 1024 * 1024,  # 10MB por arquivo
    "backup_count": 5,  # Manter 5 arquivos de backup
    # Logs específicos por módulo
    "logs_modulos": {
        "gerador_dados": "gerador_dados.log",
        "processamento": "processamento.log",
        "treinamento": "treinamento_modelo.log",
        "dashboard": "dashboard_streamlit.log",
        "calculo_custos": "calculo_custos.log",
    },
    # Configurações de console
    "mostrar_console": True,  # Mostrar logs no console
    "nivel_console": "INFO",  # Nível para console
}

# ============================================================================
# CONFIGURAÇÕES DE VALIDAÇÃO E QUALIDADE
# ============================================================================

VALIDACAO_CONFIG = {
    # Limites para validação de dados
    "limites_vendas": {
        "quantidade_min": 1,  # Mínimo de 1 bolo por registro
        "quantidade_max": 2000,  # Máximo de 2000 bolos por dia
        "preco_min": 5.0,  # Preço mínimo de R$ 5,00
        "preco_max": 50.0,  # Preço máximo de R$ 50,00
    },
    "limites_custos": {
        "custo_min": 0.0,  # Custos não podem ser negativos
        "custo_max_diario": 50000.0,  # Custo máximo por dia: R$ 50.000
    },
    # Configurações de detecção de outliers
    "outliers": {
        "metodo": "iqr",  # Método: 'iqr' ou 'zscore'
        "multiplicador_iqr": 1.5,  # Multiplicador para IQR
        "threshold_zscore": 3.0,  # Threshold para Z-score
    },
    # Configurações de qualidade de dados
    "qualidade": {
        "max_valores_ausentes": 0.05,  # Máximo 5% de valores ausentes
        "min_registros": 1000,  # Mínimo de registros para validação
    },
}

# ============================================================================
# CONFIGURAÇÕES DE PERFORMANCE
# ============================================================================

PERFORMANCE_CONFIG = {
    # Configurações de processamento
    "chunk_size": 10000,  # Tamanho do chunk para processamento
    "n_jobs": -1,  # Número de jobs paralelos (-1 = todos os cores)
    # Configurações de memória
    "max_memory_usage": "2GB",  # Uso máximo de memória
    "garbage_collection": True,  # Ativar coleta de lixo automática
    # Configurações de cache
    "cache_enabled": True,  # Ativar cache
    "cache_dir": os.path.join(BASE_DIR, ".cache"),
    # Timeouts
    "timeout_treinamento": 3600,  # Timeout para treinamento (1 hora)
    "timeout_previsao": 300,  # Timeout para previsões (5 minutos)
}

# ============================================================================
# VALIDAÇÃO DAS CONFIGURAÇÕES
# ============================================================================


def validar_configuracoes():
    """
    Valida se todas as configurações estão corretas e consistentes.

    Raises:
        ValueError: Se alguma configuração for inválida
        FileNotFoundError: Se algum diretório obrigatório não existir
    """
    # Validar período de dados
    if DADOS_CONFIG["data_fim"] <= DADOS_CONFIG["data_inicio"]:
        raise ValueError("Data de fim deve ser posterior à data de início")

    # Validar distribuição de tipos de bolo
    soma_distribuicao = sum(DADOS_CONFIG["distribuicao_tipos"].values())
    if abs(soma_distribuicao - 1.0) > 0.01:
        raise ValueError(
            f"Distribuição de tipos deve somar 1.0, atual: {soma_distribuicao}"
        )

    # Validar tipos de bolo consistentes
    tipos_config = set(DADOS_CONFIG["tipos_bolo"])
    tipos_precos = set(DADOS_CONFIG["precos_unitarios"].keys())
    tipos_distribuicao = set(DADOS_CONFIG["distribuicao_tipos"].keys())

    if tipos_config != tipos_precos or tipos_config != tipos_distribuicao:
        raise ValueError("Tipos de bolo inconsistentes entre configurações")

    # Criar diretórios necessários
    for nome, caminho in CAMINHOS.items():
        if "dados" in nome or nome in ["logs", "modelos"]:
            os.makedirs(caminho, exist_ok=True)


# Executar validação ao importar o módulo
if __name__ != "__main__":
    try:
        validar_configuracoes()
    except Exception as e:
        print(f"⚠️ Aviso: Erro na validação de configurações: {e}")

# ============================================================================
# FUNÇÕES UTILITÁRIAS DE CONFIGURAÇÃO
# ============================================================================


def obter_configuracao(categoria: str, chave: str = None):
    """
    Obtém uma configuração específica.

    Args:
        categoria: Categoria da configuração (ex: 'DADOS', 'MODELO')
        chave: Chave específica dentro da categoria (opcional)

    Returns:
        Valor da configuração ou dicionário completo da categoria

    Example:
        >>> obter_configuracao('DADOS', 'tipos_bolo')
        ['chocolate', 'baunilha', 'morango', 'cenoura', 'coco', 'limao']
    """
    configs = {
        "DADOS": DADOS_CONFIG,
        "CUSTOS": CUSTOS_CONFIG,
        "MODELO": MODELO_CONFIG,
        "DASHBOARD": DASHBOARD_CONFIG,
        "CAMINHOS": CAMINHOS,
        "LOGGING": LOGGING_CONFIG,
        "VALIDACAO": VALIDACAO_CONFIG,
        "PERFORMANCE": PERFORMANCE_CONFIG,
    }

    if categoria not in configs:
        raise ValueError(f"Categoria '{categoria}' não encontrada")

    config = configs[categoria]

    if chave is None:
        return config

    if chave not in config:
        raise ValueError(f"Chave '{chave}' não encontrada na categoria '{categoria}'")

    return config[chave]


def listar_configuracoes():
    """
    Lista todas as categorias de configuração disponíveis.

    Returns:
        Lista com nomes das categorias
    """
    return [
        "DADOS",
        "CUSTOS",
        "MODELO",
        "DASHBOARD",
        "CAMINHOS",
        "LOGGING",
        "VALIDACAO",
        "PERFORMANCE",
    ]


def imprimir_resumo_configuracoes():
    """
    Imprime um resumo das principais configurações do sistema.
    """
    print("=" * 60)
    print("RESUMO DAS CONFIGURAÇÕES - POC FÁBRICA DE BOLOS ML")
    print("=" * 60)

    print(f"\n📊 DADOS:")
    print(
        f"   Período: {DADOS_CONFIG['data_inicio'].date()} a {DADOS_CONFIG['data_fim'].date()}"
    )
    print(f"   Tipos de bolo: {len(DADOS_CONFIG['tipos_bolo'])}")
    print(
        f"   Quantidade diária: {DADOS_CONFIG['quantidade_min']} - {DADOS_CONFIG['quantidade_max']} unidades"
    )

    print(f"\n🤖 MODELO:")
    print(f"   Algoritmo: XGBoost")
    print(f"   N. estimadores: {MODELO_CONFIG['n_estimators']}")
    print(f"   Horizonte previsão: {MODELO_CONFIG['horizonte_previsao']} meses")

    print(f"\n📈 DASHBOARD:")
    print(f"   Seções: {len(DASHBOARD_CONFIG['secoes'])}")
    print(f"   Cache TTL: {DASHBOARD_CONFIG['cache_ttl']} segundos")

    print(f"\n📁 CAMINHOS:")
    print(f"   Diretório base: {CAMINHOS['base']}")
    print(f"   Dados: {CAMINHOS['dados']}")
    print(f"   Modelos: {CAMINHOS['modelos']}")

    print("=" * 60)


if __name__ == "__main__":
    # Executar validação e mostrar resumo se script for executado diretamente
    try:
        validar_configuracoes()
        print("✅ Todas as configurações são válidas!")
        imprimir_resumo_configuracoes()
    except Exception as e:
        print(f"❌ Erro na validação: {e}")
