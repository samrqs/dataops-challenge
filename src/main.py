
from src.clients.auth_client import get_access_token
from src.reports.reports_generate import generate_report
from src.reports.reports_check import check_report



def main():

    # Auth
    token_data = get_access_token()
    access_token = token_data["access_token"]

    # Generate report
    process_id = generate_report(
        access_token=access_token,
        data_inicial="2026-11-10",
        data_final="2026-12-10"
    )

    print(f"Process ID: {process_id}")

    # Check report
    result = check_report(
        access_token=access_token,
        process_id=process_id
    )

    print(f"Relatório pronto: {result['ready']}")
    print(f"Criado em: {result['created_at']}")

if __name__ == "__main__":
    main()