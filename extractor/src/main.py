from uuid import uuid4

from infra.entities import ENTITIES
from core.datetime import (
    get_date_path,
    get_timestamp,
)

from services.dataverse_service import get_records
from services.datalake_service import upload_json


def main():
    failures = []

    date_path = get_date_path()
    timestamp = get_timestamp()

    for entity_name, config in ENTITIES.items():
        try:
            records = get_records(
                entity_set=config["entity_set"],
                columns=config["columns"]
            )

            file_name = (
                f"{entity_name}_{timestamp}_{uuid4().hex[:8]}.json"
            )

            directory_path = (
                f"bronze/{entity_name}/history/{date_path}"
            )

            upload_json(
                directory_path=directory_path,
                file_name=file_name,
                json_content=records
            )

            print(
                f"{entity_name}: {len(records)} registros enviados."
            )

        except Exception as error:
            print(f"Erro ao processar {entity_name}: {error}")
            failures.append(entity_name)

    if failures:
        raise RuntimeError(
            f"Falha ao processar as entidades: {failures}"
        )

    print("Extração e upload concluídos com sucesso!")


if __name__ == "__main__":
    main()