import argparse
import uuid


def uuid_type(val):
    try:
        return str(uuid.UUID(val))
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid UUID: {val}")


parser = argparse.ArgumentParser(description="Process parent UUID and dry-run flag.")
parser.add_argument("--parent", type=uuid_type, required=True, help="Parent UUID")
parser.add_argument(
    "--operational-parent",
    type=uuid_type,
    help="Operational Parent UUID",
)
parser.add_argument("--local-name", type=str, help="Bypass the selection")
parser.add_argument(
    "--api",
    type=str,
    default="https://api.openbeta.io",
    help="API URL",
)
parser.add_argument("--dry-run", action="store_true", help="Enable dry-run mode")

args = parser.parse_args()
