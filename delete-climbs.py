"""
Emergency climb deleter for when you fuck up your entry
"""

from rich.console import Console
from rich.prompt import Confirm
from args import args
from gql_api import delete_area, delete_climbs, fetch_area_details, get_client
import sys

console = Console()


if __name__ == "__main__":
    client = get_client()
    parent = fetch_area_details(client, args.parent)

    if parent["children"]:
        print("This is actually an area-containing area")
        for child_area in parent["children"]:
            area_deets = fetch_area_details(client, child_area["uuid"])
            if not area_deets["climbs"]:
                continue

            if not Confirm.ask(
                f"\nDo you want to delete all climbs from {area_deets['areaName']}"
            ):
                console.print("[yellow]skipping")
                continue

            delete_climbs(
                client,
                child_area["uuid"],
                [c["uuid"] for c in area_deets["climbs"]],
            )

            delete_area(client, child_area["uuid"])

    else:
        if not Confirm.ask(
            f"\nDo you want to delete all climbs from {parent['areaName']}"
        ):
            console.print("[yellow]Operation cancelled by user.")
            sys.exit(0)

        if parent["climbs"]:
            delete_climbs(
                client,
                args.parent,
                [c["uuid"] for c in parent["climbs"]],
            )

        delete_area(client, args.parent)
