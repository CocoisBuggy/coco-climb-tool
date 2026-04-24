import os
from typing import Dict, List, Optional
from gql import gql, Client
from gql.transport.requests import RequestsHTTPTransport
import sys
import time
from rich.console import Console
from args import args
from prompt_toolkit import prompt

console = Console()


def get_jwt_token(force: bool = False) -> Optional[str]:
    token = os.environ.get("GQL_JWT_TOKEN")
    if (not token or force) and sys.stdin.isatty():
        try:
            if force:
                console.print("[yellow]JWT Token expired or invalid.")
            token = prompt("Enter GQL JWT Token: ", is_password=True)
            if token:
                os.environ["GQL_JWT_TOKEN"] = token
        except (EOFError, KeyboardInterrupt):
            sys.exit(1)
    return token


# Configuration
JWT_TOKEN = get_jwt_token()
SCHEMA_PATH = "schema.graphql"


def execute_gql(client: Client, query, variable_values=None, max_retries=4):
    global JWT_TOKEN
    for attempt in range(max_retries):
        try:
            return client.execute(query, variable_values=variable_values)
        except Exception as e:
            err_str = str(e)
            # Check for authentication errors (401 Unauthorized)
            if "401" in err_str or "Unauthorized" in err_str or "Not Authorised":
                JWT_TOKEN = get_jwt_token(force=True)
                if JWT_TOKEN and hasattr(client.transport, "headers"):
                    client.transport.headers["Authorization"] = f"Bearer {JWT_TOKEN}"
                    # Retry immediately with the new token
                    try:
                        return client.execute(query, variable_values=variable_values)
                    except Exception as retry_e:
                        e = retry_e  # Update e to the new exception for further handling
                else:
                    raise e

            if attempt == max_retries - 1:
                raise e

            console.print(
                f"[yellow]API error (attempt {attempt + 1}/{max_retries}): {e}. Retrying in 2s..."
            )
            time.sleep(2)

    print(query, variable_values)
    raise ValueError("Failed to produce a result")


def get_client() -> Client:
    global JWT_TOKEN
    if not JWT_TOKEN:
        JWT_TOKEN = get_jwt_token()

    headers = {}
    if JWT_TOKEN:
        headers["Authorization"] = f"Bearer {JWT_TOKEN}"

    transport = RequestsHTTPTransport(url=args.api, headers=headers)

    schema_str = None
    if os.path.exists(SCHEMA_PATH):
        with open(SCHEMA_PATH, "r") as f:
            schema_str = f.read()

    return Client(
        transport=transport, schema=schema_str, fetch_schema_from_transport=False
    )


def get_parent(client):
    target_parent_id = args.parent
    console.print(f"[cyan]Fetching details for target GQL area {target_parent_id}...")
    try:
        target_area = fetch_area_details(client, target_parent_id)
    except Exception as e:
        console.print(f"[red]Could not retrieve GQL area details: {e}")
        sys.exit(1)

    if not target_area:
        console.print("[red]GQL area not found. Exiting.")
        sys.exit(1)

    return target_area


def fetch_area_details(client: Client, area_id: str) -> dict:
    query = gql(
        """
        query GetArea($uuid: ID!) {
            area(uuid: $uuid) {
                areaName
                uuid
                children {
                    areaName
                    uuid
                }
                climbs {
                    name
                    uuid
                }
            }
        }
    """
    )
    result = execute_gql(client, query, variable_values={"uuid": area_id})
    return result["area"]


def add_area(client: Client, parent: str, name: str, isLeaf=False) -> str:
    assert JWT_TOKEN

    mutation = gql(
        """
        mutation AddArea($input: AreaInput!) {
            addArea(input: $input) {
                areaName
                uuid
            }
        }
    """
    )

    params = {
        "input": {
            "name": name,
            "parentUuid": parent,
            "isLeaf": isLeaf,
        }
    }

    result = execute_gql(client, mutation, variable_values=params)
    id = result["addArea"]["uuid"]
    if id is None:
        raise ValueError(result)

    return id


def update_area(client: Client, uuid: str, details: dict):
    mutation = gql(
        """
        mutation UpdateArea($input: AreEditableFieldsInput!) {
            updateArea(input: $input) {
                uuid
            }
        }
        """
    )
    params = {
        "input": {
            "uuid": uuid,
            "lat": details["lat"],
            "lng": details["lng"],
        }
    }
    result = execute_gql(client, mutation, variable_values=params)
    id = result["updateArea"]["uuid"]
    if id is None:
        raise ValueError(result)

    return id


discipline_map = {"boulder": "bouldering", "traditional": "trad"}


def update_climbs(client: Client, parent_id: str, climbs_data: List[Dict]):
    mutation = gql(
        """
        mutation UpdateClimbs($input: UpdateClimbsInput!) {
            updateClimbs(input: $input)
        }
    """
    )
    changes = []

    for change in climbs_data:
        plain = change["genre"].lower()

        if plain in discipline_map:
            plain = discipline_map[plain]

        disciplines = {plain: True}

        changes.append(
            {
                "name": change["name"],
                "grade": change.get("grade"),
                "disciplines": disciplines,
            }
        )

    params = {"input": {"parentId": parent_id, "changes": changes}}
    execute_gql(client, mutation, variable_values=params)
    return True


def delete_climbs(client, parent: str, climbs: list[str]):
    mutation = gql(
        """
        mutation Mutation($input: DeleteManyClimbsInput!) {
          deleteClimbs(input: $input)
        }
        """
    )
    params = {
        "input": {
            "idList": climbs,
            "parentId": parent,
        }
    }

    execute_gql(client, mutation, variable_values=params)


def delete_area(client, parent: str):
    mutation = gql(
        """
        mutation Mutation($input: RemoveAreaInput!) {
          removeArea(input: $input) {
              uuid
          }
        }
        """
    )
    params = {
        "input": {
            "uuid": parent,
        }
    }

    execute_gql(client, mutation, variable_values=params)
