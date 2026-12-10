import pandas as pd
from google.cloud import bigquery


PROJECT_ID = "dataops-challenge-2026"
DATASET_ID = "dataops_challenge"


class BigQueryManager:
    def __init__(self):
        self.client = bigquery.Client(project=PROJECT_ID)
        self.dataset_ref = f"{PROJECT_ID}.{DATASET_ID}"

    def load_csv(self, file_path, table_name):
        """Carrega um CSV local para uma tabela do BigQuery."""

        dataframe = pd.read_csv(file_path)

        table_id = f"{self.dataset_ref}.{table_name}"

        job_config = bigquery.LoadJobConfig(
            autodetect=True,
            write_disposition="WRITE_TRUNCATE",
        )

        job = self.client.load_table_from_dataframe(
            dataframe,
            table_id,
            job_config=job_config,
        )

        job.result()

        print(
            f"Tabela {table_name} carregada com "
            f"{job.output_rows} registros."
        )

        return table_id

    
    def create_campaign_view(self):
        """Separa campaign_name em suas dimensões."""

        query = f"""
            CREATE OR REPLACE VIEW
            `{self.dataset_ref}.vw_media_performance` AS

            SELECT
                PARSE_DATE('%Y-%m-%d', CAST(date AS STRING)) AS data,
                campaign_name,

                SPLIT(campaign_name, '_')[SAFE_OFFSET(0)] AS origem,
                SPLIT(campaign_name, '_')[SAFE_OFFSET(1)] AS formato,
                SPLIT(campaign_name, '_')[SAFE_OFFSET(2)] AS objetivo,
                SPLIT(campaign_name, '_')[SAFE_OFFSET(3)] AS audiencia,
                SPLIT(campaign_name, '_')[SAFE_OFFSET(4)] AS regiao,

                clicks,
                impressions,
                cost

            FROM `{self.dataset_ref}.media_performance`
        """

        self.client.query(query).result()

        print("View vw_media_performance criada com sucesso.")
    
    
    def create_planned_daily_view(self):
        """Expande o planejamento em uma linha por dia."""

        query = f"""
            CREATE OR REPLACE VIEW
            `{self.dataset_ref}.vw_planejado_diario` AS

            WITH planejamento AS (
                SELECT
                    origem,
                    formato,
                    objetivo,

                    PARSE_DATE(
                        '%Y-%m-%d',
                        periodo_inicio
                    ) AS periodo_inicio,

                    PARSE_DATE(
                        '%Y-%m-%d',
                        periodo_fim
                    ) AS periodo_fim,

                    clicks_planejado,
                    receita_planejado

                FROM `{self.dataset_ref}.planejado`
            ),

            planejamento_com_dias AS (
                SELECT
                    *,
                    DATE_DIFF(
                        periodo_fim,
                        periodo_inicio,
                        DAY
                    ) + 1 AS dias_periodo

                FROM planejamento
            )

            SELECT
                origem,
                formato,
                objetivo,
                data,

                SAFE_DIVIDE(
                    clicks_planejado,
                    dias_periodo
                ) AS clicks_planejado,

                SAFE_DIVIDE(
                    receita_planejado,
                    dias_periodo
                ) AS receita_planejado

            FROM planejamento_com_dias

            CROSS JOIN UNNEST(
                GENERATE_DATE_ARRAY(
                    periodo_inicio,
                    periodo_fim
                )
            ) AS data
        """

        self.client.query(query).result()

        print("View vw_planejado_diario criada com sucesso.")


    def create_consolidated_view(self):
        """Consolida planejado e realizado por dimensão e data."""

        query = f"""
            CREATE OR REPLACE VIEW
            `{self.dataset_ref}.vw_planejado_realizado` AS

            WITH realizado AS (
                SELECT
                    origem,
                    formato,
                    objetivo,
                    data,

                    SUM(clicks) AS clicks_realizado,
                    SUM(impressions) AS impressions_realizadas,
                    SUM(cost) AS custo_realizado

                FROM `{self.dataset_ref}.vw_media_performance`

                GROUP BY
                    origem,
                    formato,
                    objetivo,
                    data
            )

            SELECT
                COALESCE(p.origem, r.origem) AS origem,
                COALESCE(p.formato, r.formato) AS formato,
                COALESCE(p.objetivo, r.objetivo) AS objetivo,
                COALESCE(p.data, r.data) AS data,

                p.clicks_planejado,
                p.receita_planejado,

                r.clicks_realizado,
                r.impressions_realizadas,
                r.custo_realizado

            FROM `{self.dataset_ref}.vw_planejado_diario` p

            FULL OUTER JOIN realizado r
                ON p.origem = r.origem
                AND p.formato = r.formato
                AND p.objetivo = r.objetivo
                AND p.data = r.data
        """

        self.client.query(query).result()

        print("View vw_planejado_realizado criada com sucesso.")


    def export_consolidated_csv(self):
        """Exporta a visão consolidada para CSV local."""

        query = f"""
            SELECT *
            FROM `{self.dataset_ref}.vw_planejado_realizado`
            ORDER BY data, origem, formato, objetivo
        """

        dataframe = self.client.query(query).to_dataframe()

        output_path = "data/processed/planejado_realizado.csv"

        dataframe.to_csv(
            output_path,
            index=False,
            encoding="utf-8"
        )

        print(f"Arquivo exportado: {output_path}")
        print(f"Total de registros: {len(dataframe)}")

def main():
    manager = BigQueryManager()

    manager.load_csv(
        "data/raw/planejado.csv",
        "planejado",
    )

    manager.load_csv(
        "data/processed/media_performance.csv",
        "media_performance",
    )

    manager.create_campaign_view()
    manager.create_planned_daily_view()
    manager.create_consolidated_view()
    manager.export_consolidated_csv()

if __name__ == "__main__":
    main()