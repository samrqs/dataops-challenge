from src.clients.auth_client import get_access_token
from src.reports.reports_generate import generate_report
from src.reports.reports_check import check_report
from src.reports.reports_get_data import get_report_data
from src.reports.reports_storage import save_media_performance, save_transactions_products
from src.reports.reports_transform import merge_transactions_products
from src.reports.reports_bigquery import main as run_bigquery_pipeline

from src.config import DATA_PROCESSED_DIR

def main():

    # Auth
    token_data = get_access_token()
    access_token = token_data["access_token"]

    # Generate report
    process_id = generate_report(
        access_token=access_token
    )

    print(f"Process ID: {process_id}")

    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    process_id_path = DATA_PROCESSED_DIR / "process_id.txt"

    process_id_path.write_text(str(process_id), encoding="utf-8")

    # Check report
    status = check_report(
        access_token=access_token,
        process_id=process_id
    )

    if not status["ready"]:
        raise RuntimeError("Relatório ainda não está disponível.")

    # Get media_performance
    media_data = get_report_data(
        access_token=access_token,
        process_id=process_id,
        report_type="media_performance"
    )

    save_media_performance(media_data)

    # Get transactions and products 
    transactions_data = get_report_data(
        access_token,
        process_id,
        "transactions"
    )

    products_data = get_report_data(
        access_token,
        process_id,
        "products"
    )

    # Cross the data 
    merged_data = merge_transactions_products(
        transactions_data,
        products_data
    )

    file_path = save_transactions_products(merged_data)

    print(f"Dados consolidados salvos em: {file_path}")

    print("\nIniciando processamento no BigQuery...")
    run_bigquery_pipeline()
    print("\nPipeline completo!")


if __name__ == "__main__":
    main()