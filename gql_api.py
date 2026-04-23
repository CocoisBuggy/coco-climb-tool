import os
from typing import Dict, List, Optional
from gql import gql, Client
from gql.transport.requests import RequestsHTTPTransport

# Configuration
GQL_URL = os.environ.get("GQL_URL", "http://localhost:4000/graphql")
JWT_TOKEN = os.environ.get("GQL_JWT_TOKEN")
SCHEMA_PATH = "schema.graphql"


def get_client() -> Client:
    headers = {}
    if JWT_TOKEN:
        headers["Authorization"] = f"Bearer {JWT_TOKEN}"

    transport = RequestsHTTPTransport(url=GQL_URL, headers=headers)

    schema_str = None
    if os.path.exists(SCHEMA_PATH):
        with open(SCHEMA_PATH, "r") as f:
            schema_str = f.read()

    return Client(
        transport=transport, schema=schema_str, fetch_schema_from_transport=False
    )


def fetch_area_details(client: Client, area_id: str) -> Optional[Dict]:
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
    result = client.execute(query, variable_values={"uuid": area_id})
    return result.get("area")


def add_area(client: Client, name: str, parent_uuid: str) -> Optional[str]:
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
    params = {"input": {"name": name, "parentUuid": parent_uuid, "isLeaf": True}}
    result = client.execute(mutation, variable_values=params)
    return result["addArea"]["uuid"]


def update_climbs(client: Client, parent_id: str, climbs_data: List[Dict]):
    mutation = gql(
        """
        mutation UpdateClimbs($input: UpdateClimbsInput!) {
            updateClimbs(input: $input)
        }
    """
    )
    changes = []
    for c in climbs_data:
        disciplines = {"sport": True}
        if c.get("is_boulder"):
            disciplines = {"bouldering": True}

        changes.append(
            {
                "name": c["name"],
                "description": c.get("description"),
                "grade": c.get("grade"),
                "disciplines": disciplines,
            }
        )

    params = {"input": {"parentId": parent_id, "changes": changes}}
    client.execute(mutation, variable_values=params)
    return True
