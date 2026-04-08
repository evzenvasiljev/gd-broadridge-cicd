import os
import pathlib
import shutil
from gooddata_sdk import GoodDataSdk


def synchronize_files(target_dir, tmp_dir):
    """Synchronize files between temp folder and target directory, deleting files that no longer exist."""
    if target_dir.exists():
        for file in target_dir.glob("**/*"):
            if file.is_file():
                relative_path = file.relative_to(target_dir)
                corresponding_tmp_file = tmp_dir / relative_path
                if not corresponding_tmp_file.exists():
                    print(f"Deleting file: {file}")
                    file.unlink()


def download_models(sdk, workspace_id, tmp_dir):
    """Download LDM and Analytics Model from workspace to temporary directory."""
    # Getting LDM
    sdk.catalog_workspace_content.store_ldm_to_disk(workspace_id=workspace_id, path=tmp_dir)

    declarative_workspace = sdk.catalog_workspace.get_declarative_workspace(
        workspace_id=workspace_id, exclude=["ACTIVITY_INFO"]
    )

    # Getting Analytics Model 
    if declarative_workspace.analytics:
        declarative_workspace.analytics.store_to_disk(workspace_folder=tmp_dir)


def main():
    """Main function to update branch from GoodData workspace."""
    # Load environment variables
    token = os.environ.get("GOODDATA_TOKEN")
    host_url = os.environ.get("GOODDATA_URL")
    workspace_id = os.environ.get("BRANCH_NAME")

    # Validate environment variables
    if not token:
        raise RuntimeError("GOODDATA_TOKEN not found in environment.")
    if not host_url:
        raise RuntimeError("GOODDATA_URL not found in environment.")
    if not workspace_id:
        raise RuntimeError("BRANCH_NAME not found in environment.")

    # Create SDK instance
    sdk = GoodDataSdk.create(host_url, token)

    # Define folder paths
    target_dir = pathlib.Path("gooddata_models")
    tmp_dir = pathlib.Path("temp_download")

    # Download files to temporary folder
    # Using a temporary folder ensures that we can compare the downloaded files with the existing ones in the target directory.
    # This allows us to identify and delete files that are no longer present in the GoodData solution.
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True)

    # Download models
    download_models(sdk, workspace_id, tmp_dir)

    # Synchronize files between temp folder and target directory
    synchronize_files(target_dir, tmp_dir)

    # Move files from temp folder to target directory
    if target_dir.exists():
        shutil.rmtree(target_dir)
    shutil.move(tmp_dir, target_dir)

    print("Branch updated successfully.")


if __name__ == "__main__":
    main()
