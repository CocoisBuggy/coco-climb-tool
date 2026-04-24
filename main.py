import sys
from rich.progress import (
    Progress,
    SpinnerColumn,
    TextColumn,
    BarColumn,
    TaskProgressColumn,
)
from rich.console import Console
from rich.tree import Tree
from rich.prompt import Confirm
from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter, FuzzyCompleter

from args import args
from gql_api import (
    add_area,
    fetch_area_details,
    get_client,
    get_parent,
    update_area,
    update_climbs,
)
from database import get_local_areas, get_items_for_area

console = Console()


def display_area_tree(
    area_details: dict,
    area_to_create: str,
    local_items: list[dict],
):
    area_node: Tree | None = None
    tree = Tree(
        f"[bold blue]{area_details['areaName']}[/bold blue] ({area_details['uuid']})"
    )

    for child in area_details["children"]:
        if child["areaName"].lower().strip() == area_to_create.lower().strip():
            area_node = tree.add(
                f"[bold yellow]{child['areaName']} ({child['uuid']}[/bold yellow]"
            )
        else:
            tree.add(f"{child['areaName']} ({child['uuid']})")

    if area_node is None:
        area_node = tree.add(f"[bold green]+ {area_to_create}[/bold green]")

    for crag in local_items:
        crag_node = area_node.add(f"[green]{crag['name']}[/green]")

        for climb in crag["climbs"]:
            crag_node.add(f"[green]{climb['name']} ({climb['grade']})[/green]")

    console.print(tree)


def select_local_area() -> str:
    areas = get_local_areas()
    if not areas:
        console.print("[red]No areas found in local database.[/red]")
        sys.exit(1)

    completer = FuzzyCompleter(WordCompleter(areas, ignore_case=True))

    console.print(
        "[bold cyan]Select local Area by name (start typing for fuzzy search):[/bold cyan]"
    )

    while True:
        try:
            choice = prompt("Area Name: ", completer=completer).strip()
            if not choice:
                continue

            if choice in areas:
                return choice

            else:
                console.print(
                    f"[yellow]'{choice}' is not a valid area. Please select from the list.[/yellow]"
                )

        except KeyboardInterrupt:
            console.print("\n[red]Operation cancelled.[/red]")
            sys.exit(0)


def main():
    client = get_client()
    target_area = get_parent(client)

    # Local Data Selection
    local_area_id = select_local_area() if args.local_name is None else args.local_name
    local_items = get_items_for_area(local_area_id)

    console.print(
        f"\n[green]Found {len(local_items)} items in '{local_area_id}'.[/green]"
    )

    area_to_create = " ".join([x.capitalize() for x in local_area_id.split("-")])
    console.print("\n[bold]Target GQL Area Structure:[/bold]")
    display_area_tree(target_area, area_to_create, local_items)

    if not Confirm.ask("\nDo you want to sync the local items to this GQL area?"):
        console.print("[yellow]Operation cancelled by user.")
        sys.exit(0)

    # Process items
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        climb_task = progress.add_task("[magenta]Uploading Items...")
        progress.update(
            climb_task,
            description=f"[magenta]Uploading {len(local_items)} items...",
        )

        merging = (
            area_to_create in [x["areaName"] for x in target_area["children"]]
            or args.operational_parent
        )

        if args.operational_parent:
            operational_root_area = args.operational_parent
        else:
            operational_root_area = (
                add_area(
                    client,
                    args.parent,
                    name=area_to_create,
                )
                if not merging
                else [
                    x["uuid"]
                    for x in target_area["children"]
                    if x["areaName"] == area_to_create
                ][0]
            )

        print("Operational root area:", operational_root_area)

        operational_root_children: dict[str, dict] = {
            x["uuid"]: x
            for x in fetch_area_details(client, operational_root_area)["children"]
        }

        op_child_name_map = {
            x["areaName"]: x["uuid"] for x in operational_root_children.values()
        }

        for idx, area in enumerate(local_items):
            progress.print(f"{idx} - {area['name']}...")
            reified_uuid: str = (
                add_area(
                    client,
                    parent=operational_root_area,
                    name=area["name"],
                    isLeaf=True,
                )
                if area["name"] not in op_child_name_map
                else operational_root_children[op_child_name_map[area["name"]]]["uuid"]
            )

            update_area(client, reified_uuid, area)

            for climb in area["climbs"]:
                update_climbs(client, reified_uuid, area["climbs"])

            progress.update(climb_task, advance=(idx / len(local_items)) * 100)
        progress.stop()

    console.print("\n[bold green]Sync complete![/bold green]")


if __name__ == "__main__":
    main()
