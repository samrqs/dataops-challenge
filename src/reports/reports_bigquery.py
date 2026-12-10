import pandas as pd

from pathlib import Path
from google.cloud import bigquery


PROJECT_ID = "dataops-challenge-2026"
DATASET_ID = "dataops_challenge"

BASE_DIR = Path(__file__).resolve().parents[2]
SQL_DIR = BASE_DIR / "sql"


class BigQueryManager:

    def __init__(self):
        self.client = bigquery.Client(project=PROJECT_ID)
        self.dataset_ref = f"{PROJECT_ID}.{DATASET_ID}"

    def load_sql(self, filename: str) -> str:
        """Lê uma query SQL e substitui a referência do dataset."""

        sql_path = SQL_DIR / filename

        if not sql_path.exists():
            raise FileNotFoundError(
                f"Arquivo SQL não encontrado: {sql_path}"
            )

        query = sql_path.read_text(encoding="utf-8")

        return query.format(dataset_ref=self.dataset_ref)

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
        """Cria a view com a taxonomia das campanhas."""

        query = self.load_sql("01_split_taxonomia.sql")

        self.client.query(query).result()

        print("View vw_media_performance criada com sucesso.")

    def create_planned_daily_view(self):
        """Cria a view com o planejamento expandido por dia."""

        query = self.load_sql("02_planejado_diario.sql")

        self.client.query(query).result()

        print("View vw_planejado_diario criada com sucesso.")

    def create_consolidated_view(self):
        """Cria a view consolidada de planejado e realizado."""

        query = self.load_sql("03_planejado_realizado.sql")

        self.client.query(query).result()

        print("View vw_planejado_realizado criada com sucesso.")

    def export_consolidated_csv(self):
        """Exporta a view consolidada para CSV local."""

        query = self.load_sql("04_export_consolidado.sql")

        dataframe = self.client.query(query).to_dataframe()

        output_path = (
            BASE_DIR / "data" / "processed" / "planejado_realizado.csv"
        )

        output_path.parent.mkdir(parents=True, exist_ok=True)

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
        BASE_DIR / "data" / "raw" / "planejado.csv",
        "planejado",
    )

    manager.load_csv(
        BASE_DIR / "data" / "processed" / "media_performance.csv",
        "media_performance",
    )

    manager.create_campaign_view()
    manager.create_planned_daily_view()
    manager.create_consolidated_view()
    manager.export_consolidated_csv()


if __name__ == "__main__":
    main()
