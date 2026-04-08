import os
import pathlib
import sys
import shutil
from gooddata_sdk import GoodDataSdk


def create_backup(sdk, target_workspace_id, backup_dir):
    """Create a backup of the current LDM before updating."""
    if backup_dir.exists():
        shutil.rmtree(backup_dir)
    backup_dir.mkdir(parents=True)

    sdk.catalog_workspace_content.store_ldm_to_disk(workspace_id=target_workspace_id, path=backup_dir)


def upload_ldm(sdk, target_workspace_id, directory):
    """Upload LDM to workspace."""
    print(f"Uploading new LDM.")
    declarative_ldm = sdk.catalog_workspace_content.load_ldm_from_disk(path=pathlib.Path(directory))
    sdk.catalog_workspace_content.put_declarative_ldm(
        target_workspace_id,
        declarative_ldm
    )
    print(f"LDM updated.")


def upload_analytics_model(sdk, target_workspace_id, directory):
    """Upload Analytics Model to workspace."""
    print(f"Uploading new Analytics model.")
    declarative_analytics_model = sdk.catalog_workspace_content.load_analytics_model_from_disk(
        path=pathlib.Path(directory))
    sdk.catalog_workspace_content.put_declarative_analytics_model(
        target_workspace_id,
        declarative_analytics_model
    )
    print(f"Analytics model updated.")


def restore_backup(sdk, target_workspace_id, backup_dir):
    """Restore LDM from backup."""
    print(f"Restoring backup of LDM...")
    backup_ldm = sdk.catalog_workspace_content.load_ldm_from_disk(path=backup_dir)
    sdk.catalog_workspace_content.put_declarative_ldm(
        target_workspace_id,
        backup_ldm
    )
    print(f"Restore completed.")


def main():
    """Main function to update GoodData workspace from branch."""
    # Get environment variables
    token = os.environ.get("GOODDATA_TOKEN")
    host_url = os.environ.get("GOODDATA_URL")
    target_workspace_id = os.environ.get("BRANCH_NAME")
    directory = pathlib.Path("gooddata_models")
    backup_dir = pathlib.Path("temp_backup")

    # Validate environment variables
    if not token:
        raise RuntimeError("GOODDATA_TOKEN not found in environment.")
    if not host_url:
        raise RuntimeError("GOODDATA_URL not found in environment.")
    if not target_workspace_id:
        raise RuntimeError("BRANCH_NAME not found in environment.")

    # Create SDK instance
    sdk = GoodDataSdk.create(host_url, token)
    print('Updating ' + target_workspace_id)

    # Create backup of LDM
    create_backup(sdk, target_workspace_id, backup_dir)

    # Put LDM (Logical Data Model) to workspace
    try:
        upload_ldm(sdk, target_workspace_id, directory)
    except Exception as e:
        print(f"Error putting LDM: {e}. Stopping script.")
        sys.exit(1)

    # Put analytics model (metrics, dashboards, etc.) to workspace
    try:
        upload_analytics_model(sdk, target_workspace_id, directory)
    except Exception as e:
        print(f"Error uploading Analytics model: {e}. Restoring backup of LDM...")
        restore_backup(sdk, target_workspace_id, backup_dir)
        sys.exit(1)


if __name__ == "__main__":
    main()
