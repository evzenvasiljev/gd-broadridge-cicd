import os
import pathlib
import requests

from gooddata_sdk import GoodDataSdk, CatalogWorkspace


def fetch_all_workspace_data_filters(url, headers):
    """Fetch all workspace data filters from the given URL."""
    results = []
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        raise Exception(f"GET failed: {response.status_code} - {response.text}")

    response_json = response.json()
    results.extend(response_json.get("data", []))
    return results


def create_workspace_data_filters(host_url, token, target_workspace_id, master_workspace_id):
    """Create workspace data filters for the newly created workspace."""
    api_url_post = f"{host_url}/api/v1/entities/workspaces/{target_workspace_id}/workspaceDataFilters"
    api_url_get = f"{host_url}/api/v1/entities/workspaces/{master_workspace_id}/workspaceDataFilters"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/vnd.gooddata.api+json"
    }

    # Getting workspace data filters
    print("Fetching workspace data filters...")
    all_filters = fetch_all_workspace_data_filters(api_url_get, headers)
    print(f"Fetched {len(all_filters)} filters.")

    # POST call for each WDF
    for item in all_filters:
        post_payload = {
            "data": {
                "id": item["id"],
                "type": item["type"],
                "attributes": {
                    "title": item["attributes"]["title"],
                    "columnName": item["attributes"]["columnName"]
                }
            }
        }

        post_response = requests.post(api_url_post, headers=headers, json=post_payload)

        if post_response.status_code in [200, 201]:
            print(f"Created: {item['id']}")
        else:
            print(f"Failed to create {item['id']}: {post_response.status_code} - {post_response.text}")

    print(f"All workspace data filters successfully created.")


def upload_models_to_workspace(sdk, target_workspace_id, directory):
    """Upload LDM and Analytics Model to the workspace."""
    # Get LDM (Logical Data Model) from disk
    declarative_ldm = sdk.catalog_workspace_content.load_ldm_from_disk(path=pathlib.Path(directory))

    # Get analytics model (metrics, dashboards, etc.) from disk
    declarative_analytics_model = sdk.catalog_workspace_content.load_analytics_model_from_disk(
        path=pathlib.Path(directory))

    # Put LDM (Logical Data Model) to workspace
    sdk.catalog_workspace_content.put_declarative_ldm(
        target_workspace_id,
        declarative_ldm
    )

    # Put analytics model (metrics, dashboards, etc.) to workspace
    sdk.catalog_workspace_content.put_declarative_analytics_model(
        target_workspace_id,
        declarative_analytics_model
    )


def main():
    """Main function to create a new workspace and set it up."""
    # Get environment variables
    token = os.environ.get("GOODDATA_TOKEN")
    host_url = os.environ.get("GOODDATA_URL")
    target_workspace_id = os.environ.get("BRANCH_NAME")
    target_workspace_name = os.environ.get("BRANCH_NAME")
    directory = pathlib.Path("gooddata_models")
    master_workspace_id = "master"

    # Validate environment variables
    if not token:
        raise RuntimeError("GOODDATA_TOKEN not found in environment.")
    if not host_url:
        raise RuntimeError("GOODDATA_URL not found in environment.")
    if not target_workspace_id:
        raise RuntimeError("BRANCH_NAME not found in environment.")

    # Create workspace
    sdk = GoodDataSdk.create(host_url, token)
    print('Creating ' + target_workspace_id)

    sdk.catalog_workspace.create_or_update(
        CatalogWorkspace(target_workspace_id, target_workspace_name)
    )

    # NOTE: It is not possible to create Workspace Data Filter for one single workspace using the GD Python SDK,
    # so we must create it directly via API call.
    # Create Workspace Data Filters for newly created workspace
    create_workspace_data_filters(host_url, token, target_workspace_id, master_workspace_id)

    # Upload LDM and Analytics Model
    upload_models_to_workspace(sdk, target_workspace_id, directory)


if __name__ == "__main__":
    main()
