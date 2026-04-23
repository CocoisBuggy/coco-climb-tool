import os
import sys
from typing import Dict, List
from rich.progress import (
    Progress,
    SpinnerColumn,
    TextColumn,
    BarColumn,
    TaskProgressColumn,
)
from rich.console import Console
from rich.tree import Tree
from rich.prompt import Confirm, Prompt
from rich.table import Table

from gql_api import get_client, fetch_area_details, add_area, update_climbs
from database import init_db, get_local_areas, get_items_for_area

console = Console()


def display_area_tree(area_details: Dict):
    tree = Tree(
        f"[bold blue]{area_details['areaName']}[/bold blue] ({area_details['uuid']})"
    )

    if area_details.get("children"):
        child_node = tree.add("[bold cyan]Child Areas[/bold cyan]")
        for child in area_details["children"]:
            child_node.add(f"{child['areaName']} ({child['uuid']})")

    if area_details.get("climbs"):
        climb_node = tree.add("[bold green]Climbs[/bold green]")
        for climb in area_details["climbs"]:
            climb_node.add(f"{climb['name']} ({climb['uuid']})")

    console.print(tree)


def select_local_area() -> int:
    areas = get_local_areas()
    if not areas:
        console.print("[red]No areas found in local database.[/red]")
        sys.exit(1)

    table = Table(title="Local Areas")
    table.add_column("ID", justify="right", style="cyan", no_wrap=True)
    table.add_column("Name", style="magenta")

    for area_id, name in areas:
        table.add_row(str(area_id), name)

    console.print(table)

    choice = Prompt.ask("Select local Area ID", choices=[str(a[0]) for a in areas])
    return int(choice)


def main():
    # Initialize DB (creates dummy data if empty)
    init_db()

    # Phase 1: Local Data Selection
    local_area_id = select_local_area()
    items = get_items_for_area(local_area_id)

    console.print(f"\n[green]Found {len(items)} items in local area.[/green]")
    for item in items:
        item_type = "Boulder" if item.get("is_boulder") else "Climb"
        console.print(f" - {item['name']} ({item_type}, {item['grade']})")

    # Phase 2: GQL Target Selection
    root_area_id = Prompt.ask("\nEnter target GQL Area UUID")

    client = get_client()

    console.print(f"[cyan]Fetching details for GQL area {root_area_id}...")
    try:
        root_area = fetch_area_details(client, root_area_id)
    except Exception as e:
        console.print(f"[red]Could not retrieve GQL area details: {e}")
        sys.exit(1)

    if not root_area:
        console.print("[red]GQL area not found. Exiting.")
        sys.exit(1)

    console.print("\n[bold]Target GQL Area Structure:[/bold]")
    display_area_tree(root_area)

    if not Confirm.ask("\nDo you want to sync the local items to this GQL area?"):
        console.print("[yellow]Operation cancelled by user.")
        sys.exit(0)

    # Process items
    climbs_to_upload = []
    for item in items:
        # Map local fields to GQL input structure
        climbs_to_upload.append(
            {
                "name": item["name"],
                "description": item.get("description"),
                "grade": item.get("grade"),
                "is_boulder": item.get("is_boulder", False),
            }
        )

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        climb_task = progress.add_task("[magenta]Uploading Items...", total=1)

        progress.update(
            climb_task,
            description=f"[magenta]Uploading {len(climbs_to_upload)} items to [bold]{root_area['areaName']}[/bold]...",
        )
        try:
            # We treat both climbs and boulders as climbs in the updateClimbs mutation
            # but we could potentially adjust disciplines if needed
            update_climbs(client, root_area_id, climbs_to_upload)
        except Exception as e:
            progress.console.print(f"[red]Error updating items: {e}")

        progress.update(climb_task, advance=1)

    console.print("\n[bold green]Sync complete![/bold green]")


if __name__ == "__main__":
    main()
