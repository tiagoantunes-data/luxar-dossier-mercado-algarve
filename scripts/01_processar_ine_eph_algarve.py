"""
LUXAR — Pipeline de processamento INE EPH (Estatísticas de Preços da Habitação ao Nível Local)
Foco: Algarve (NUTS III — código 150) e municípios

Fontes: INE EPH Q1–Q4 2025 (Excel, dados trimestrais desde Q1 2019)
Output: Parquet + CSV em processed/ine_eph/

Uso:
    python scripts/01_processar_ine_eph_algarve.py

Alterações face ao script do Porto (01_processar_ine_eph_porto.py):
    - NUTS prefix: '11A' → '150'  (Algarve NUTS III, validado directamente no XLSX)
    - O Algarve tem estrutura NUTS diferente dos outros: sub-região cod='150' (len=3),
      municípios cod='1500801'–'1500816' (len=7) — a lógica len > 3 mantém-se
    - O código '15' (NUTS II Algarve) está no dataset mas é excluído pelo filtro '150'
    - Variável renomeada: PORTO_NUTS_PREFIX → ALGARVE_NUTS_PREFIX
    - Função renomeada: filtrar_porto() → filtrar_algarve()
    - Cod de sub-região nas queries DuckDB: '11A' → '150'
    - Nomes de ficheiro output: ine_eph_porto_* → ine_eph_algarve_*
    - Mensagens de log actualizadas para Algarve

Municípios validados na fonte (16 municípios, codes 1500801–1500816):
    1500801 Albufeira | 1500802 Alcoutim (conf.) | 1500803 Aljezur
    1500804 Castro Marim | 1500805 Faro | 1500806 Lagoa | 1500807 Lagos
    1500808 Loulé | 1500809 Monchique (conf.) | 1500810 Olhão
    1500811 Portimão | 1500812 São Brás de Alportel | 1500813 Silves
    1500814 Tavira | 1500815 Vila do Bispo | 1500816 Vila Real de Santo António

Dados confidenciais (//): Alcoutim e Monchique — convertidos para NaN pelo pipeline.
"""

import re
from pathlib import Path

import duckdb
import pandas as pd

# ─── Configuração ─────────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).parent.parent

RAW_INE = Path("/Users/tiagoantunes/EMPRESA/03_DADOS/raw/ine")
PROCESSED_DIR = BASE_DIR / "processed/ine_eph"

XLSX_FILE = RAW_INE / "INE_EPH_NL_Q4_2025_Quadros.xlsx"

if not XLSX_FILE.exists():
    raise FileNotFoundError(
        f"Ficheiro INE não encontrado: {XLSX_FILE}\n"
        f"Verifica o path: {RAW_INE}"
    )
if XLSX_FILE.stat().st_size < 500_000:
    raise ValueError(
        f"Ficheiro suspeito — tamanho abaixo de 500 KB: {XLSX_FILE.stat().st_size} bytes"
    )

# NUTS III Algarve — código '150' (validado directamente no XLSX)
# Nota: o código '15' (NUTS II Algarve) também existe no dataset mas fica excluído
# porque str.startswith('150') não captura '15'.
ALGARVE_NUTS_PREFIX = "150"


# ─── Utilitários ──────────────────────────────────────────────────────────────


def parse_trimestre(label: str) -> tuple[int, int]:
    """Converte '4ºT 2025' ou '3ºT2024' em (ano, trimestre)."""
    label = label.strip()
    m = re.search(r"(\d)º[Tt]\s*(\d{4})", label)
    if not m:
        raise ValueError(f"Formato de trimestre desconhecido: {label!r}")
    return int(m.group(2)), int(m.group(1))


def trimestre_para_data(ano: int, trimestre: int) -> str:
    """Converte (2025, 4) → '2025-10-01' (primeiro dia do trimestre)."""
    mes_inicio = {1: 1, 2: 4, 3: 7, 4: 10}
    return f"{ano}-{mes_inicio[trimestre]:02d}-01"


def extrair_bloco_wide(ws, sheet_name: str) -> pd.DataFrame:
    """
    Extrai o primeiro bloco de dados (valores absolutos) de uma sheet wide do EPH.
    Devolve DataFrame com colunas: cod, designacao, <trimestre_label>...
    """
    rows = list(ws.iter_rows(values_only=True))

    quarter_labels = rows[2]  # 3ª linha (0-indexed: 2)

    data_cols = []
    for i, label in enumerate(quarter_labels):
        if i < 2:
            continue
        if label is None:
            break
        data_cols.append((i, str(label)))

    records = []
    for row in rows[3:]:
        if row[0] is None or str(row[0]).startswith("Fonte"):
            continue
        rec = {"cod": str(row[0]), "designacao": str(row[1]) if row[1] else ""}
        for col_idx, label in data_cols:
            rec[label] = row[col_idx]
        records.append(rec)

    df = pd.DataFrame(records)
    print(f"  [{sheet_name}] {len(df)} territórios × {len(data_cols)} trimestres")
    return df, data_cols


def wide_para_long(df_wide, data_cols, metric_name: str) -> pd.DataFrame:
    """Converte formato wide → long e cria coluna de data padronizada."""
    id_cols = ["cod", "designacao"]
    value_cols = [label for _, label in data_cols]

    df_long = df_wide.melt(
        id_vars=id_cols,
        value_vars=value_cols,
        var_name="trimestre_label",
        value_name=metric_name,
    )

    parsed = df_long["trimestre_label"].map(lambda x: parse_trimestre(x))
    df_long["ano"] = parsed.map(lambda x: x[0])
    df_long["trimestre"] = parsed.map(lambda x: x[1])
    df_long["data"] = df_long.apply(
        lambda r: trimestre_para_data(r["ano"], r["trimestre"]), axis=1
    )

    df_long[metric_name] = pd.to_numeric(df_long[metric_name], errors="coerce")

    return df_long[["cod", "designacao", "data", "ano", "trimestre", metric_name]]


# ─── Extracção e processamento ────────────────────────────────────────────────


def processar_eph(xlsx_path: Path) -> pd.DataFrame:
    print(f"\nA ler: {xlsx_path.name}")
    import openpyxl

    wb = openpyxl.load_workbook(xlsx_path, data_only=True)

    ws_preco = wb["Trimestral1_N2024"]
    df_preco_wide, cols_preco = extrair_bloco_wide(ws_preco, "Trimestral1_N2024")
    df_preco = wide_para_long(df_preco_wide, cols_preco, "preco_mediano_m2")

    ws_transacoes = wb["Nº transações alojamentos_N2024"]
    df_trans_wide, cols_trans = extrair_bloco_wide(
        ws_transacoes, "Nº transações alojamentos_N2024"
    )
    df_trans = wide_para_long(df_trans_wide, cols_trans, "n_transacoes")

    df = pd.merge(
        df_preco,
        df_trans[["cod", "data", "n_transacoes"]],
        on=["cod", "data"],
        how="left",
    )

    return df


def filtrar_algarve(df: pd.DataFrame) -> pd.DataFrame:
    """Filtra territórios do Algarve NUTS III (código 150) e seus municípios.

    Nota: o código NUTS II '15' (Algarve) existe no dataset mas fica excluído
    porque startswith('150') não o captura — intencional para evitar dupla contagem.
    A sub-região NUTS III '150' é o agregado correcto para esta análise.
    """
    mask = df["cod"].str.startswith(ALGARVE_NUTS_PREFIX)
    df_algarve = df[mask].copy()

    # Municípios têm len=7; sub-região Algarve NUTS III tem len=3
    df_algarve["tipo_territorio"] = df_algarve["cod"].apply(
        lambda c: "município" if len(c) > 3 else "sub-região"
    )

    df_algarve = df_algarve.sort_values(["cod", "data"], ascending=[True, False])

    print(f"\nTerritórios encontrados no Algarve:")
    for cod, nome in (
        df_algarve[["cod", "designacao"]].drop_duplicates().values
    ):
        print(f"  {cod}: {nome}")

    return df_algarve


def enriquecer(df: pd.DataFrame) -> pd.DataFrame:
    """Adiciona colunas de período e variação YoY calculada."""
    df = df.copy()

    df["periodo"] = df["ano"].astype(str) + " Q" + df["trimestre"].astype(str)

    df = df.sort_values(["cod", "data"])

    df["preco_yoy_pct"] = df.groupby("cod")["preco_mediano_m2"].transform(
        lambda s: s.pct_change(4) * 100
    )

    df["preco_qoq_pct"] = df.groupby("cod")["preco_mediano_m2"].transform(
        lambda s: s.pct_change(1) * 100
    )

    df["transacoes_yoy_pct"] = df.groupby("cod")["n_transacoes"].transform(
        lambda s: s.pct_change(4) * 100
    )

    df["tipologia"] = "Total"

    for col in ["preco_mediano_m2", "preco_yoy_pct", "preco_qoq_pct", "transacoes_yoy_pct"]:
        df[col] = df[col].round(2)

    return df


# ─── Gravação ─────────────────────────────────────────────────────────────────


def guardar(df: pd.DataFrame, nome_base: str) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    parquet_path = PROCESSED_DIR / f"{nome_base}.parquet"
    csv_path = PROCESSED_DIR / f"{nome_base}.csv"

    df.to_parquet(parquet_path, index=False)
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")

    print(f"\nGuardado:")
    print(f"  Parquet: {parquet_path}")
    print(f"  CSV:     {csv_path}")
    print(f"  Linhas:  {len(df)}")
    print(f"  Colunas: {list(df.columns)}")


# ─── Análises DuckDB ──────────────────────────────────────────────────────────


def analises_duckdb(df: pd.DataFrame) -> None:
    con = duckdb.connect()
    con.register("eph", df)

    print("\n" + "=" * 60)
    print("ANÁLISES BASE — Algarve (NUTS III 150)")
    print("=" * 60)

    print("\n📊 PREÇO MEDIANO/m² por MUNICÍPIO — Último trimestre (Q4 2025)")
    print("-" * 55)
    q = """
    SELECT designacao AS concelho, preco_mediano_m2,
           preco_yoy_pct AS var_yoy_pct,
           n_transacoes
    FROM eph
    WHERE tipo_territorio = 'município'
      AND data = (SELECT MAX(data) FROM eph WHERE tipo_territorio = 'município')
    ORDER BY preco_mediano_m2 DESC NULLS LAST
    """
    print(con.execute(q).df().to_string(index=False))

    print("\n📈 EVOLUÇÃO — Algarve (NUTS 150) — 2022→2025")
    print("-" * 55)
    q = """
    SELECT periodo, preco_mediano_m2, preco_yoy_pct, n_transacoes
    FROM eph
    WHERE cod = '150' AND ano >= 2022
    ORDER BY data
    """
    print(con.execute(q).df().to_string(index=False))

    print("\n🏆 RANKING MÉDIO de PREÇO/m² (média 2023–2025, municípios)")
    print("-" * 55)
    q = """
    SELECT designacao AS concelho,
           ROUND(AVG(preco_mediano_m2), 0) AS preco_medio,
           ROUND(AVG(preco_yoy_pct), 1)   AS var_yoy_media,
           SUM(n_transacoes)               AS total_transacoes
    FROM eph
    WHERE tipo_territorio = 'município' AND ano >= 2023
    GROUP BY designacao
    ORDER BY preco_medio DESC NULLS LAST
    """
    print(con.execute(q).df().to_string(index=False))

    print("\n📅 SÉRIE COMPLETA — Algarve (NUTS 150) — todos os trimestres")
    print("-" * 55)
    q = """
    SELECT periodo, data, preco_mediano_m2, preco_yoy_pct, n_transacoes
    FROM eph
    WHERE cod = '150'
    ORDER BY data
    """
    print(con.execute(q).df().to_string(index=False))

    print("\n📅 TRANSAÇÕES ANUAIS — Algarve")
    print("-" * 55)
    q = """
    SELECT ano, SUM(n_transacoes) AS total_transacoes
    FROM eph
    WHERE cod = '150'
    GROUP BY ano
    ORDER BY ano
    """
    print(con.execute(q).df().to_string(index=False))

    con.close()


# ─── Main ─────────────────────────────────────────────────────────────────────


def main() -> None:
    df_raw = processar_eph(XLSX_FILE)
    df_algarve = filtrar_algarve(df_raw)
    df_final = enriquecer(df_algarve)

    guardar(df_final, "ine_eph_algarve_trimestral")

    df_municipios = df_final[df_final["tipo_territorio"] == "município"].copy()
    guardar(df_municipios, "ine_eph_algarve_municipios_trimestral")

    analises_duckdb(df_final)

    print("\n✅ Pipeline concluído.")


if __name__ == "__main__":
    main()
