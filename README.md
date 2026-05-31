# LUXAR — Dossier de Mercado Imobiliário | Algarve

**Análise trimestral do mercado residencial do Algarve — Q1 2019 a Q4 2025**

Dados do INE (Estatísticas de Preços da Habitação ao Nível Local — EPH). Pipeline open-source, auditado da fonte ao PDF.

---

## Destaques — Q4 2025

| Indicador | Valor |
|-----------|-------|
| Preço mediano sub-região | **3.295 €/m²** |
| Variação homóloga (YoY) | **+15,6%** |
| Crescimento acumulado 2019–2025 | **+98,7%** |
| Município mais caro | **Lagos — 3.969 €/m²** |
| Município mais acessível | **São Brás de Alportel — 2.584 €/m²** |
| Spread inter-municipal | **1.385 €/m²** |
| Notas | Alcoutim e Monchique: dado confidencial em Q4 2025 · São Brás de Alportel: +89,9% YoY (efeito de amostra provável — 68 transações) |

---

## Municípios analisados

Albufeira · Alcoutim · Aljezur · Castro Marim · Faro · Lagoa · Lagos · Loulé · Monchique · Olhão · Portimão · São Brás de Alportel · Silves · Tavira · Vila do Bispo · Vila Real de Santo António

**NUTS III:** Algarve (código 150 — NUTS 2024)
**Período:** Q1 2019 – Q4 2025 (28 trimestres)

---

## Estrutura do repositório

```
├── scripts/
│   ├── 01_processar_ine_eph_algarve.py    # Extracção e processamento INE EPH
│   ├── 02_graficos_algarve.py             # Geração de 6 gráficos PNG
│   └── 03_dossier_pdf_algarve.py          # Geração do PDF final
├── processed/ine_eph/
│   ├── ine_eph_algarve_trimestral.csv
│   ├── ine_eph_algarve_trimestral.parquet
│   ├── ine_eph_algarve_municipios_trimestral.csv
│   └── ine_eph_algarve_municipios_trimestral.parquet
└── outputs/
    ├── graficos_algarve/                   # 6 gráficos PNG
    └── LUXAR_Dossier_Mercado_Algarve_v1.pdf
```

---

## Como reproduzir

```bash
# 1. Processar dados INE
python scripts/01_processar_ine_eph_algarve.py

# 2. Gerar gráficos
python scripts/02_graficos_algarve.py

# 3. Gerar PDF
python scripts/03_dossier_pdf_algarve.py
```

**Dependências:** `pandas`, `openpyxl`, `duckdb`, `matplotlib`, `reportlab`

**Fonte de dados:** O ficheiro `INE_EPH_NL_Q4_2025_Quadros.xlsx` não está incluído no repositório. Disponível em [ine.pt](https://www.ine.pt) → Estatísticas de Preços da Habitação ao Nível Local.

---

## Nota metodológica — NUTS do Algarve

O dataset INE EPH contém dois códigos para o Algarve: `15` (NUTS II) e `150` (NUTS III). Este dossier utiliza o agregado **NUTS III `150`**, que corresponde à mesma designação e valores que `15`. O código `15` foi excluído do processamento para evitar dupla contagem. Os municípios têm códigos `1500801`–`1500816`.

---

## Fonte de dados

**INE — Instituto Nacional de Estatística**
Estatísticas de Preços da Habitação ao Nível Local (EPH), Q1 2019 – Q4 2025.
Dados de acesso público. Análise, tratamento e visualizações: © LUXAR 2026.

---

## Série LUXAR Market Intelligence

| Região | NUTS | Repositório |
|--------|------|-------------|
| Península de Setúbal | 1B | [luxar-dossier-mercado-setubal](https://github.com/tiagoantunes-data/luxar-dossier-mercado-setubal) |
| Grande Lisboa | 1A | [luxar-dossier-mercado-lisboa](https://github.com/tiagoantunes-data/luxar-dossier-mercado-lisboa) |
| Área Metropolitana do Porto | 11A | [luxar-dossier-mercado-porto](https://github.com/tiagoantunes-data/luxar-dossier-mercado-porto) |
| Algarve | 150 | [luxar-dossier-mercado-algarve](https://github.com/tiagoantunes-data/luxar-dossier-mercado-algarve) |

---

*Produzido por [LUXAR](https://luxar.pt) · tiago@luxar.pt*
