import os
from gooddata_sdk import GoodDataSdk


def main():
    """Main function to delete a workspace."""
    # Get environment variables
    token = os.environ.get("GOODDATA_TOKEN")
    host_url = os.environ.get("GOODDATA_URL")
    branch_id = os.environ.get("BRANCH_ID")
    target_workspace_id = os.environ.get("BRANCH_ID")

    # Validate environment variables
    if not token:
        raise RuntimeError("GOODDATA_TOKEN not found in environment.")
    if not host_url:
        raise RuntimeError("GOODDATA_URL not found in environment.")
    if not branch_id:
        raise RuntimeError("BRANCH_ID not found in environment.")

    print(f"Branch ID: {branch_id}")

    # Create SDK instance
    sdk = GoodDataSdk.create(host_url, token)

    # Delete workspace if exists
    workspaces = sdk.catalog_workspace.list_workspaces()
    for workspace in workspaces:
        if workspace.id == target_workspace_id:
            sdk.catalog_workspace.delete_workspace(workspace.id)
            print(f"Workspace was deleted: {workspace.id}")


if __name__ == "__main__":
    main()
